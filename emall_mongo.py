"""
eMall Property Management System
==================================
Roles    : Admin | Owner | Customer
Database : MongoDB (pymongo)
GUI      : Python Tkinter (built-in)

DEFAULT LOGINS:
  Admin    -> admin     / admin123
  Owner    -> owner1    / owner123
  Customer -> customer1 / cust123
"""

import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
from datetime import datetime, date
from bson import ObjectId

# ── MongoDB ───────────────────────────────────────────────────────────────────
try:
    from pymongo import MongoClient
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
    client.server_info()
    mdb          = client["emall_db"]
    users_col    = mdb["users"]
    props_col    = mdb["properties"]
    bookings_col = mdb["bookings"]
    txns_col     = mdb["transactions"]
    audit_col    = mdb["audit_log"]
except Exception as e:
    root = tk.Tk(); root.withdraw()
    messagebox.showerror("MongoDB Error",
        f"Cannot connect to MongoDB!\n\n{e}\n\n"
        "1. Install MongoDB\n2. Start MongoDB service\n3. pip install pymongo")
    raise SystemExit

# ── Helpers ───────────────────────────────────────────────────────────────────
def hash_pw(p):  return hashlib.sha256(p.encode()).hexdigest()
def now():       return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def today():     return date.today().isoformat()
def oid(v):
    try:    return ObjectId(v)
    except: return v

def audit_booking(bid, old, new):
    audit_col.insert_one({"booking_id": str(bid),
                          "old_status": old, "new_status": new, "changed_at": now()})

def seed_data():
    if users_col.count_documents({}) > 0:
        return
    users_col.insert_many([
        {"username":"admin",    "password":hash_pw("admin123"),"role":"admin",
         "full_name":"Admin User",  "email":"admin@emall.com", "phone":"9000000001","joined":today()},
        {"username":"owner1",   "password":hash_pw("owner123"),"role":"owner",
         "full_name":"Rajesh Kumar","email":"rajesh@mail.com", "phone":"9111111111","joined":today()},
        {"username":"owner2",   "password":hash_pw("owner123"),"role":"owner",
         "full_name":"Priya Sharma","email":"priya@mail.com",  "phone":"9222222222","joined":today()},
        {"username":"customer1","password":hash_pw("cust123"), "role":"customer",
         "full_name":"Ananya Singh","email":"ananya@mail.com", "phone":"9333333333","joined":today()},
        {"username":"customer2","password":hash_pw("cust123"), "role":"customer",
         "full_name":"Vikram Patel","email":"vikram@mail.com", "phone":"9444444444","joined":today()},
    ])
    o1 = str(users_col.find_one({"username":"owner1"})["_id"])
    o2 = str(users_col.find_one({"username":"owner2"})["_id"])
    props_col.insert_many([
        {"owner_id":o1,"owner_name":"Rajesh Kumar","title":"Sunshine Retail Shop",
         "location":"Anna Nagar, Chennai","category":"Retail","area_sqft":450,
         "rent_price":18000,"description":"Prime ground floor shop","status":"AVAILABLE","listed_on":today()},
        {"owner_id":o1,"owner_name":"Rajesh Kumar","title":"Food Court Unit A",
         "location":"T Nagar, Chennai","category":"Food Court","area_sqft":320,
         "rent_price":22000,"description":"High footfall food court","status":"AVAILABLE","listed_on":today()},
        {"owner_id":o2,"owner_name":"Priya Sharma","title":"Corporate Office Space",
         "location":"OMR, Chennai","category":"Office","area_sqft":1200,
         "rent_price":55000,"description":"Modern office with parking","status":"AVAILABLE","listed_on":today()},
        {"owner_id":o2,"owner_name":"Priya Sharma","title":"Studio Apartment",
         "location":"Velachery, Chennai","category":"Residential","area_sqft":650,
         "rent_price":14000,"description":"Fully furnished studio","status":"AVAILABLE","listed_on":today()},
        {"owner_id":o1,"owner_name":"Rajesh Kumar","title":"Anchor Store - GF",
         "location":"Adyar, Chennai","category":"Anchor","area_sqft":2500,
         "rent_price":90000,"description":"Large anchor store","status":"AVAILABLE","listed_on":today()},
        {"owner_id":o2,"owner_name":"Priya Sharma","title":"Kiosk Space K-01",
         "location":"Porur, Chennai","category":"Kiosk","area_sqft":80,
         "rent_price":5000,"description":"Small kiosk for accessories","status":"AVAILABLE","listed_on":today()},
    ])
    print("Seed data inserted.")

# ── Colors ────────────────────────────────────────────────────────────────────
BG     = '#F0F4F8'
WHITE  = '#FFFFFF'
SIDE   = '#1A1A2E'
ACCENT = '#4F46E5'
GREEN  = '#059669'
ORANGE = '#D97706'
RED    = '#DC2626'
TEXT   = '#111827'
MUTED  = '#6B7280'
BORDER = '#E5E7EB'

# ── Shared widget builders ────────────────────────────────────────────────────
def make_tree(parent, cols, widths):
    s = ttk.Style(); s.theme_use('clam')
    s.configure('E.Treeview', background=WHITE, fieldbackground=WHITE,
                foreground=TEXT, rowheight=28, font=('Segoe UI', 10))
    s.configure('E.Treeview.Heading', background=ACCENT, foreground=WHITE,
                font=('Segoe UI', 10, 'bold'), relief='flat')
    s.map('E.Treeview',
          background=[('selected', ACCENT)], foreground=[('selected', WHITE)])
    fr = tk.Frame(parent, bg=BG)
    fr.pack(fill='both', expand=True, padx=20, pady=6)
    vsb = ttk.Scrollbar(fr, orient='vertical')
    hsb = ttk.Scrollbar(fr, orient='horizontal')
    t = ttk.Treeview(fr, columns=cols, show='headings', style='E.Treeview',
                     yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    vsb.config(command=t.yview); hsb.config(command=t.xview)
    vsb.pack(side='right', fill='y'); hsb.pack(side='bottom', fill='x')
    t.pack(fill='both', expand=True)
    for i, c in enumerate(cols):
        t.heading(c, text=c); t.column(c, width=widths[i], minwidth=50)
    t.tag_configure('odd',  background='#F9FAFB')
    t.tag_configure('even', background=WHITE)
    return t

def fill_tree(t, rows):
    t.delete(*t.get_children())
    for i, r in enumerate(rows):
        t.insert('', 'end', values=[str(v) for v in r],
                 tags=('odd' if i%2 else 'even',))

def mkbtn(parent, text, cmd, bg=ACCENT, fg=WHITE):
    return tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg,
                     font=('Segoe UI', 10), relief='flat', padx=14, pady=6,
                     cursor='hand2', activebackground=SIDE, activeforeground=WHITE)

def mkent(parent, var, w=30, show=None):
    kw = dict(textvariable=var, font=('Segoe UI', 11),
              relief='solid', bd=1, width=w, bg=WHITE)
    if show: kw['show'] = show
    return tk.Entry(parent, **kw)

def mkcmb(parent, values, var, w=26):
    cb = ttk.Combobox(parent, values=values, textvariable=var,
                      font=('Segoe UI', 11), width=w, state='readonly')
    if values: cb.current(0)
    return cb

def sec(parent, text):
    f = tk.Frame(parent, bg=BG)
    f.pack(fill='x', padx=20, pady=(12,2))
    tk.Label(f, text=text, font=('Segoe UI', 12,'bold'),
             fg=TEXT, bg=BG).pack(anchor='w')
    tk.Frame(parent, bg=BORDER, height=1).pack(fill='x', padx=20)


# ══════════════════════════════════════════════
# LOGIN
# ══════════════════════════════════════════════
class LoginWin(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('eMall - Login')
        self.geometry('420x520')
        self.configure(bg=BG)
        self.resizable(False, False)
        self._build()

    def _build(self):
        ban = tk.Frame(self, bg=SIDE, height=140)
        ban.pack(fill='x'); ban.pack_propagate(False)
        tk.Label(ban, text='eMall Property System', bg=SIDE, fg=WHITE,
                 font=('Segoe UI', 16,'bold')).pack(pady=(30,4))
        tk.Label(ban, text='Powered by MongoDB', bg=SIDE, fg='#94A3B8',
                 font=('Segoe UI', 10)).pack()

        card = tk.Frame(self, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill='both', expand=True, padx=36, pady=20)

        tk.Label(card, text='Username', bg=WHITE, fg=MUTED,
                 font=('Segoe UI', 10)).pack(anchor='w', padx=22, pady=(20,2))
        self.uv = tk.StringVar(value='admin')
        mkent(card, self.uv, w=34).pack(padx=22, fill='x', ipady=5)

        tk.Label(card, text='Password', bg=WHITE, fg=MUTED,
                 font=('Segoe UI', 10)).pack(anchor='w', padx=22, pady=(12,2))
        self.pv = tk.StringVar(value='admin123')
        pw = mkent(card, self.pv, w=34, show='*')
        pw.pack(padx=22, fill='x', ipady=5)
        pw.bind('<Return>', lambda e: self._login())

        hf = tk.Frame(card, bg='#EEF2FF')
        hf.pack(fill='x', padx=22, pady=12)
        tk.Label(hf, text='  Demo logins:', bg='#EEF2FF', fg='#4338CA',
                 font=('Segoe UI', 9,'bold')).pack(anchor='w', pady=(6,2))
        for r, u, p in [('Admin','admin','admin123'),
                         ('Owner','owner1','owner123'),
                         ('Customer','customer1','cust123')]:
            tk.Label(hf, text=f'  {r}: {u} / {p}', bg='#EEF2FF', fg='#4338CA',
                     font=('Segoe UI', 9)).pack(anchor='w')
        tk.Frame(hf, height=4, bg='#EEF2FF').pack()
        mkbtn(card, '  Sign In  ', self._login).pack(pady=8)

    def _login(self):
        u = self.uv.get().strip(); p = self.pv.get().strip()
        if not u or not p:
            messagebox.showwarning('Login','Enter username and password.'); return
        user = users_col.find_one({"username":u, "password":hash_pw(p)})
        if not user:
            messagebox.showerror('Login','Invalid credentials.'); return
        self.destroy()
        MainApp(str(user["_id"]), user["role"], user["full_name"]).mainloop()


# ══════════════════════════════════════════════
# MAIN APP
# ══════════════════════════════════════════════
class MainApp(tk.Tk):
    def __init__(self, uid, role, name):
        super().__init__()
        self.uid = uid; self.role = role; self.name = name
        self.title(f'eMall - {role.title()} Panel [MongoDB]')
        self.geometry('1280x720')
        self.configure(bg=BG)
        self._cur = ''
        self._build()

    def _build(self):
        sb = tk.Frame(self, bg=SIDE, width=210)
        sb.pack(side='left', fill='y'); sb.pack_propagate(False)

        tk.Label(sb, text='eMall', bg=SIDE, fg=WHITE,
                 font=('Segoe UI', 16,'bold'), pady=14).pack(fill='x')
        tk.Frame(sb, bg='#2D2D4E', height=1).pack(fill='x', padx=14)

        bc = {'admin':ACCENT,'owner':GREEN,'customer':ORANGE}.get(self.role, ACCENT)
        tk.Label(sb, text=f'  {self.role.upper()}', bg=bc, fg=WHITE,
                 font=('Segoe UI', 9,'bold'), pady=3).pack(fill='x', padx=14, pady=8)
        tk.Label(sb, text=self.name, bg=SIDE, fg='#CBD5E1',
                 font=('Segoe UI', 10), wraplength=180).pack()
        tk.Label(sb, text='  MongoDB', bg='#13AA52', fg=WHITE,
                 font=('Segoe UI', 8,'bold'), pady=2).pack(fill='x', padx=14, pady=(8,0))
        tk.Frame(sb, bg='#2D2D4E', height=1).pack(fill='x', padx=14, pady=10)

        self.nav_btns = {}
        for key, lbl in self._nav():
            b = tk.Button(sb, text=lbl, anchor='w', bg=SIDE, fg='#CBD5E1',
                          font=('Segoe UI', 10), bd=0, padx=18, pady=9,
                          cursor='hand2', relief='flat',
                          activebackground=ACCENT, activeforeground=WHITE,
                          command=lambda k=key: self._show(k))
            b.pack(fill='x')
            b.bind('<Enter>', lambda e, b=b: b.config(bg='#2D2D4E'))
            b.bind('<Leave>', lambda e, b=b, k=key:
                   b.config(bg=ACCENT if self._cur==k else SIDE))
            self.nav_btns[key] = b

        tk.Frame(sb, bg='#2D2D4E', height=1).pack(fill='x', padx=14, pady=8)
        mkbtn(sb, '  Logout', self._logout, bg='#7F1D1D').pack(fill='x', padx=14, pady=4)

        cont = tk.Frame(self, bg=BG)
        cont.pack(side='left', fill='both', expand=True)
        self.canvas = tk.Canvas(cont, bg=BG, highlightthickness=0)
        vsb = ttk.Scrollbar(cont, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        self.canvas.pack(side='left', fill='both', expand=True)
        self.main = tk.Frame(self.canvas, bg=BG)
        self._win = self.canvas.create_window((0,0), window=self.main, anchor='nw')
        self.main.bind('<Configure>',
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.bind('<Configure>',
            lambda e: self.canvas.itemconfig(self._win, width=e.width))
        self.canvas.bind_all('<MouseWheel>',
            lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), 'units'))

        self._show(self._nav()[0][0])

    def _nav(self):
        if self.role == 'admin':
            return [('dash','  Dashboard'),('aprops','  All Properties'),
                    ('abooks','  All Bookings'),('ausers','  Users'),
                    ('atxns','  Transactions'),('aaudit','  Audit Log')]
        elif self.role == 'owner':
            return [('dash','  Dashboard'),('oprops','  My Properties'),
                    ('oadd','  Add Property'),('obooks','  Booking Requests')]
        else:
            return [('dash','  Dashboard'),('cbrowse','  Browse Properties'),
                    ('cmybook','  My Bookings')]

    def _show(self, key):
        self._cur = key
        for k, b in self.nav_btns.items():
            b.config(bg=ACCENT if k==key else SIDE)
        for w in self.main.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)
        {
            'dash':   self._dash,
            'aprops': self._admin_props,
            'abooks': self._admin_books,
            'ausers': self._admin_users,
            'atxns':  self._admin_txns,
            'aaudit': self._admin_audit,
            'oprops': self._owner_props,
            'oadd':   self._owner_add,
            'obooks': self._owner_books,
            'cbrowse':self._cust_browse,
            'cmybook':self._cust_mybooks,
        }.get(key, lambda: None)()

    def _logout(self):
        self.destroy(); LoginWin().mainloop()

    # ── UI helpers ────────────────────────────

    def _header(self, title, sub=''):
        f = tk.Frame(self.main, bg=WHITE,
                     highlightbackground=BORDER, highlightthickness=1)
        f.pack(fill='x')
        tk.Label(f, text=title, bg=WHITE, fg=TEXT,
                 font=('Segoe UI', 16,'bold'), padx=24, pady=12).pack(anchor='w')
        if sub:
            tk.Label(f, text=sub, bg=WHITE, fg=MUTED,
                     font=('Segoe UI', 10), padx=24).pack(anchor='w', pady=(0,8))

    def _stats(self, items):
        f = tk.Frame(self.main, bg=BG)
        f.pack(fill='x', padx=20, pady=10)
        for i, (lbl, val, col) in enumerate(items):
            c = tk.Frame(f, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            c.grid(row=0, column=i, padx=6, sticky='nsew')
            f.grid_columnconfigure(i, weight=1)
            tk.Label(c, text=lbl, bg=WHITE, fg=MUTED,
                     font=('Segoe UI', 9), pady=4).pack(anchor='w', padx=12)
            tk.Label(c, text=str(val), bg=WHITE, fg=col,
                     font=('Segoe UI', 20,'bold')).pack(anchor='w', padx=12, pady=(0,8))

    # ══════════════════════════════════════════
    # THE FIX: _form returns a tk.LabelFrame
    # LabelFrame handles its own title and uses
    # grid internally without any pack/grid clash
    # ══════════════════════════════════════════
    def _form(self, title=''):
        lf = tk.LabelFrame(self.main, text=title, bg=WHITE,
                           fg=TEXT, font=('Segoe UI', 11,'bold'),
                           relief='groove', bd=2,
                           padx=12, pady=10)
        lf.pack(fill='x', padx=20, pady=10)
        lf.grid_columnconfigure(1, weight=1)
        return lf

    def _frow(self, parent, lbl, wfn, row):
        tk.Label(parent, text=lbl, bg=WHITE, fg=MUTED,
                 font=('Segoe UI', 10), anchor='e', width=16).grid(
            row=row, column=0, padx=(8,6), pady=8, sticky='e')
        w = wfn(parent)
        w.grid(row=row, column=1, padx=(0,8), pady=8, sticky='ew')
        return w

    # ══════════════════════════════════════════
    # DASHBOARD
    # ══════════════════════════════════════════
    def _dash(self):
        self._header(f'Welcome, {self.name}!',
                     f'{self.role.title()} Dashboard  |  MongoDB  |  {today()}')
        if self.role == 'admin':
            tp = props_col.count_documents({})
            av = props_col.count_documents({"status":"AVAILABLE"})
            bk = props_col.count_documents({"status":"BOOKED"})
            pd = bookings_col.count_documents({"status":"PENDING"})
            us = users_col.count_documents({})
            rv = sum(t.get("amount",0) for t in txns_col.find())
            self._stats([('Total Properties',tp,ACCENT),('Available',av,GREEN),
                         ('Booked',bk,ORANGE),('Pending Bookings',pd,RED),
                         ('Users',us,ACCENT),('Revenue Rs.',f'{rv:,.0f}',GREEN)])
            sec(self.main, 'Recent Bookings')
            t = make_tree(self.main,
                ('Booking ID','Property','Customer','Amount','Status','Date'),
                (80,200,150,100,100,110))
            rows = [[str(b["_id"]),b.get("prop_title",""),b.get("customer_name",""),
                     b.get("total_amt",""),b.get("status",""),b.get("booked_on","")]
                    for b in bookings_col.find().sort("booked_on",-1).limit(10)]
            fill_tree(t, rows)

        elif self.role == 'owner':
            tp = props_col.count_documents({"owner_id":self.uid})
            av = props_col.count_documents({"owner_id":self.uid,"status":"AVAILABLE"})
            bk = props_col.count_documents({"owner_id":self.uid,"status":"BOOKED"})
            ids = [str(p["_id"]) for p in props_col.find({"owner_id":self.uid})]
            pd = bookings_col.count_documents({"prop_id":{"$in":ids},"status":"PENDING"})
            self._stats([('My Properties',tp,ACCENT),('Available',av,GREEN),
                         ('Booked',bk,ORANGE),('Pending Req.',pd,RED)])
            sec(self.main, 'My Properties')
            t = make_tree(self.main,
                ('Title','Location','Category','Rent/mo','Status','Listed'),
                (200,170,110,90,100,110))
            rows = [[p["title"],p["location"],p["category"],
                     p["rent_price"],p["status"],p["listed_on"]]
                    for p in props_col.find({"owner_id":self.uid}).sort("listed_on",-1)]
            fill_tree(t, rows)

        else:
            tb = bookings_col.count_documents({"customer_id":self.uid})
            ab = bookings_col.count_documents({"customer_id":self.uid,"status":"APPROVED"})
            pb = bookings_col.count_documents({"customer_id":self.uid,"status":"PENDING"})
            av = props_col.count_documents({"status":"AVAILABLE"})
            self._stats([('My Bookings',tb,ACCENT),('Approved',ab,GREEN),
                         ('Pending',pb,ORANGE),('Available Props',av,ACCENT)])
            sec(self.main, 'My Recent Bookings')
            t = make_tree(self.main,
                ('ID','Property','Location','Start','End','Amount','Status'),
                (80,200,160,100,100,100,100))
            rows = [[str(b["_id"]),b.get("prop_title",""),b.get("prop_location",""),
                     b.get("start_date",""),b.get("end_date",""),
                     b.get("total_amt",""),b.get("status","")]
                    for b in bookings_col.find({"customer_id":self.uid}).sort("booked_on",-1).limit(10)]
            fill_tree(t, rows)

    # ══════════════════════════════════════════
    # ADMIN — ALL PROPERTIES
    # ══════════════════════════════════════════
    def _admin_props(self):
        self._header('All Properties', 'collection: properties')
        bf = tk.Frame(self.main, bg=BG)
        bf.pack(fill='x', padx=20, pady=8)
        tree = make_tree(self.main,
            ('ID','Title','Location','Category','Rent','Status','Owner','Listed'),
            (80,190,160,110,90,100,130,100))

        def load(status='ALL'):
            q = {} if status=='ALL' else {"status":status}
            rows = [[str(p["_id"]),p["title"],p["location"],p["category"],
                     p["rent_price"],p["status"],p.get("owner_name",""),p["listed_on"]]
                    for p in props_col.find(q).sort("listed_on",-1)]
            fill_tree(tree, rows)

        for opt, col in [('ALL',ACCENT),('AVAILABLE',GREEN),
                         ('BOOKED',ORANGE),('MAINTENANCE',RED)]:
            mkbtn(bf, opt, lambda o=opt: load(o), bg=col).pack(side='left', padx=4)

        sv = tk.StringVar(value='MAINTENANCE')
        mkcmb(bf, ['AVAILABLE','BOOKED','MAINTENANCE'], sv, w=14).pack(side='left', padx=(20,4))

        def chg():
            sel = tree.selection()
            if not sel: messagebox.showinfo('Select','Select a property.'); return
            pid = tree.item(sel[0])['values'][0]
            props_col.update_one({"_id":oid(pid)}, {"$set":{"status":sv.get()}})
            messagebox.showinfo('Done', f'Status updated to {sv.get()}')
            load()

        mkbtn(bf,'Change Status',chg,  bg=ORANGE).pack(side='left',padx=4)
        mkbtn(bf,'Refresh',      load, bg=MUTED).pack(side='left',padx=4)
        load()

    # ══════════════════════════════════════════
    # ADMIN — ALL BOOKINGS
    # ══════════════════════════════════════════
    def _admin_books(self):
        self._header('All Bookings', 'collection: bookings')
        tree = make_tree(self.main,
            ('ID','Property','Customer','Start','End','Amount','Status','Booked On'),
            (80,190,140,100,100,100,100,110))

        def load():
            rows = [[str(b["_id"]),b.get("prop_title",""),b.get("customer_name",""),
                     b.get("start_date",""),b.get("end_date",""),
                     b.get("total_amt",""),b.get("status",""),b.get("booked_on","")]
                    for b in bookings_col.find().sort("booked_on",-1)]
            fill_tree(tree, rows)

        bf = tk.Frame(self.main, bg=BG)
        bf.pack(fill='x', padx=20, pady=6)

        def approve():
            sel = tree.selection()
            if not sel: messagebox.showinfo('Select','Select a booking.'); return
            vals = tree.item(sel[0])['values']
            bid, status = vals[0], vals[6]
            if status != 'PENDING':
                messagebox.showinfo('Info','Only PENDING bookings can be approved.'); return
            booking = bookings_col.find_one({"_id":oid(bid)})
            bookings_col.update_one({"_id":oid(bid)}, {"$set":{"status":"APPROVED"}})
            props_col.update_one({"_id":oid(booking["prop_id"])}, {"$set":{"status":"BOOKED"}})
            txns_col.insert_one({
                "booking_id":bid, "prop_title":booking.get("prop_title",""),
                "customer_name":booking.get("customer_name",""),
                "amount":booking.get("total_amt",0),
                "mode":"UPI","txn_date":today(),"status":"SUCCESS"})
            audit_booking(bid,"PENDING","APPROVED")
            messagebox.showinfo('Approved',
                'Booking approved!\nTransaction recorded.\nProperty marked BOOKED.')
            load()

        def reject():
            sel = tree.selection()
            if not sel: messagebox.showinfo('Select','Select a booking.'); return
            vals = tree.item(sel[0])['values']
            bid = vals[0]
            booking = bookings_col.find_one({"_id":oid(bid)})
            bookings_col.update_one({"_id":oid(bid)}, {"$set":{"status":"REJECTED"}})
            props_col.update_one({"_id":oid(booking["prop_id"])}, {"$set":{"status":"AVAILABLE"}})
            audit_booking(bid, vals[6], "REJECTED")
            messagebox.showinfo('Rejected','Booking rejected. Property marked AVAILABLE.')
            load()

        mkbtn(bf,'Approve',approve,bg=GREEN).pack(side='left',padx=4)
        mkbtn(bf,'Reject', reject, bg=RED).pack(side='left',padx=4)
        mkbtn(bf,'Refresh',load,   bg=MUTED).pack(side='left',padx=4)
        load()

    # ══════════════════════════════════════════
    # ADMIN — USERS
    # ══════════════════════════════════════════
    def _admin_users(self):
        self._header('Users', 'Add and manage user accounts  |  collection: users')

        card = self._form('Add New User')

        uv  = tk.StringVar()
        pv  = tk.StringVar()
        rv  = tk.StringVar(value='customer')
        nv  = tk.StringVar()
        ev  = tk.StringVar()
        phv = tk.StringVar()

        self._frow(card, 'Username *', lambda p: mkent(p, uv),           0)
        self._frow(card, 'Password *', lambda p: mkent(p, pv, show='*'), 1)
        self._frow(card, 'Role *',     lambda p: mkcmb(p, ['admin','owner','customer'], rv), 2)
        self._frow(card, 'Full Name',  lambda p: mkent(p, nv),           3)
        self._frow(card, 'Email',      lambda p: mkent(p, ev),           4)
        self._frow(card, 'Phone',      lambda p: mkent(p, phv),          5)

        msg = tk.Label(card, text='', bg=WHITE, fg=GREEN, font=('Segoe UI', 10))
        msg.grid(row=7, column=1, padx=(0,8), pady=2, sticky='w')

        tree = make_tree(self.main,
            ('ID','Username','Role','Full Name','Email','Phone','Joined'),
            (80,100,80,160,180,110,100))

        def load():
            rows = [[str(u["_id"]),u["username"],u["role"],
                     u.get("full_name",""),u.get("email",""),
                     u.get("phone",""),u.get("joined","")]
                    for u in users_col.find().sort("joined",1)]
            fill_tree(tree, rows)

        def save():
            u = uv.get().strip(); p = pv.get().strip()
            if not u or not p:
                messagebox.showwarning('Validation','Username and password required.'); return
            if users_col.find_one({"username":u}):
                messagebox.showerror('Error',f'Username "{u}" already exists.'); return
            users_col.insert_one({
                "username":u,"password":hash_pw(p),"role":rv.get(),
                "full_name":nv.get().strip(),"email":ev.get().strip(),
                "phone":phv.get().strip(),"joined":today()})
            msg.config(text=f'User "{u}" added successfully!')
            for v in [uv,pv,nv,ev,phv]: v.set('')
            load()

        mkbtn(card,'Save User',save,bg=GREEN).grid(
            row=6, column=1, padx=(0,8), pady=10, sticky='w')

        bf = tk.Frame(self.main, bg=BG)
        bf.pack(fill='x', padx=20, pady=4)

        def delete_user():
            sel = tree.selection()
            if not sel: messagebox.showinfo('Select','Select a user.'); return
            uid   = tree.item(sel[0])['values'][0]
            uname = tree.item(sel[0])['values'][1]
            if uname == 'admin':
                messagebox.showerror('Error','Cannot delete the admin user.'); return
            if not messagebox.askyesno('Delete',f'Delete user "{uname}"?'): return
            users_col.delete_one({"_id":oid(uid)})
            messagebox.showinfo('Deleted',f'User "{uname}" removed.')
            load()

        mkbtn(bf,'Delete User',delete_user,bg=RED).pack(side='left',padx=4)
        mkbtn(bf,'Refresh',    load,       bg=MUTED).pack(side='left',padx=4)
        load()

    # ══════════════════════════════════════════
    # ADMIN — TRANSACTIONS
    # ══════════════════════════════════════════
    def _admin_txns(self):
        self._header('Transactions','All payments  |  collection: transactions')
        tree = make_tree(self.main,
            ('Txn ID','Booking ID','Property','Customer','Amount','Mode','Date','Status'),
            (80,80,190,140,100,80,110,80))

        def load():
            rows = [[str(t["_id"]),t.get("booking_id",""),t.get("prop_title",""),
                     t.get("customer_name",""),t.get("amount",""),
                     t.get("mode",""),t.get("txn_date",""),t.get("status","")]
                    for t in txns_col.find().sort("txn_date",-1)]
            fill_tree(tree, rows)

        bf = tk.Frame(self.main, bg=BG)
        bf.pack(fill='x', padx=20, pady=4)
        mkbtn(bf,'Refresh',load,bg=MUTED).pack(side='left',padx=4)
        load()

    # ══════════════════════════════════════════
    # ADMIN — AUDIT LOG
    # ══════════════════════════════════════════
    def _admin_audit(self):
        self._header('Audit Log',
                     'Auto-logged on every booking change  |  collection: audit_log')
        tree = make_tree(self.main,
            ('Audit ID','Booking ID','Old Status','New Status','Changed At'),
            (80,80,110,110,180))

        def load():
            rows = [[str(a["_id"]),a.get("booking_id",""),a.get("old_status",""),
                     a.get("new_status",""),a.get("changed_at","")]
                    for a in audit_col.find().sort("changed_at",-1)]
            fill_tree(tree, rows)

        bf = tk.Frame(self.main, bg=BG)
        bf.pack(fill='x', padx=20, pady=4)
        mkbtn(bf,'Refresh',load,bg=MUTED).pack(side='left',padx=4)
        load()

    # ══════════════════════════════════════════
    # OWNER — MY PROPERTIES
    # ══════════════════════════════════════════
    def _owner_props(self):
        self._header('My Properties','Your listings in MongoDB')
        tree = make_tree(self.main,
            ('ID','Title','Location','Category','Area','Rent/mo','Status','Listed'),
            (80,190,160,110,70,90,100,110))

        def load():
            rows = [[str(p["_id"]),p["title"],p["location"],p["category"],
                     p.get("area_sqft",""),p["rent_price"],p["status"],p["listed_on"]]
                    for p in props_col.find({"owner_id":self.uid}).sort("listed_on",-1)]
            fill_tree(tree, rows)

        bf = tk.Frame(self.main, bg=BG)
        bf.pack(fill='x', padx=20, pady=6)
        sv = tk.StringVar(value='AVAILABLE')
        mkcmb(bf,['AVAILABLE','MAINTENANCE'],sv,w=14).pack(side='left',padx=4)

        def chg():
            sel = tree.selection()
            if not sel: messagebox.showinfo('Select','Select a property.'); return
            pid = tree.item(sel[0])['values'][0]
            props_col.update_one({"_id":oid(pid),"owner_id":self.uid},
                                 {"$set":{"status":sv.get()}})
            messagebox.showinfo('Done',f'Status updated to {sv.get()}')
            load()

        def delete():
            sel = tree.selection()
            if not sel: messagebox.showinfo('Select','Select a property.'); return
            pid = tree.item(sel[0])['values'][0]
            if not messagebox.askyesno('Delete','Delete this property?'): return
            props_col.delete_one({"_id":oid(pid),"owner_id":self.uid})
            messagebox.showinfo('Deleted','Property removed.')
            load()

        mkbtn(bf,'Update Status',chg,   bg=ORANGE).pack(side='left',padx=4)
        mkbtn(bf,'Delete',       delete,bg=RED).pack(side='left',padx=4)
        mkbtn(bf,'Refresh',      load,  bg=MUTED).pack(side='left',padx=4)
        load()

    # ══════════════════════════════════════════
    # OWNER — ADD PROPERTY
    # ══════════════════════════════════════════
    def _owner_add(self):
        self._header('Add Property','Insert into MongoDB: properties')

        card = self._form('Property Details')
        tv = tk.StringVar(); lv = tk.StringVar()
        cv = tk.StringVar(value='Retail')
        av = tk.StringVar(); rv = tk.StringVar(); dv = tk.StringVar()

        self._frow(card,'Title *',      lambda p: mkent(p,tv), 0)
        self._frow(card,'Location *',   lambda p: mkent(p,lv), 1)
        self._frow(card,'Category *',
                   lambda p: mkcmb(p,['Retail','Food Court','Office',
                                      'Residential','Anchor','Kiosk',
                                      'Warehouse','Other'],cv), 2)
        self._frow(card,'Area (sqft)',  lambda p: mkent(p,av), 3)
        self._frow(card,'Rent/Month *', lambda p: mkent(p,rv), 4)
        self._frow(card,'Description',  lambda p: mkent(p,dv,w=36), 5)

        msg = tk.Label(card,text='',bg=WHITE,fg=GREEN,font=('Segoe UI',10),wraplength=500)
        msg.grid(row=7,column=1,padx=(0,8),pady=4,sticky='w')

        def save():
            if not tv.get().strip() or not lv.get().strip() or not rv.get().strip():
                messagebox.showwarning('Validation','Title, Location and Rent are required.'); return
            try:    rent = float(rv.get())
            except: messagebox.showerror('Error','Rent must be a number.'); return
            me = users_col.find_one({"_id":oid(self.uid)})
            props_col.insert_one({
                "owner_id":   self.uid,
                "owner_name": me.get("full_name","") if me else "",
                "title":      tv.get().strip(), "location": lv.get().strip(),
                "category":   cv.get(),
                "area_sqft":  float(av.get()) if av.get().strip() else None,
                "rent_price": rent, "description": dv.get().strip(),
                "status":     "AVAILABLE", "listed_on": today()})
            msg.config(text=f'"{tv.get()}" listed successfully!')
            for v in [tv,lv,av,rv,dv]: v.set('')

        mkbtn(card,'List Property',save,bg=GREEN).grid(
            row=6,column=1,padx=(0,8),pady=12,sticky='w')

        sec(self.main,'My Current Listings')
        tree = make_tree(self.main,
            ('Title','Location','Category','Rent/mo','Status'),
            (200,170,120,100,100))
        rows = [[p["title"],p["location"],p["category"],p["rent_price"],p["status"]]
                for p in props_col.find({"owner_id":self.uid}).sort("listed_on",-1)]
        fill_tree(tree,rows)

    # ══════════════════════════════════════════
    # OWNER — BOOKING REQUESTS
    # ══════════════════════════════════════════
    def _owner_books(self):
        self._header('Booking Requests','Requests for your properties')
        ids = [str(p["_id"]) for p in props_col.find({"owner_id":self.uid})]
        tree = make_tree(self.main,
            ('ID','Property','Customer','Phone','Start','End','Amount','Status','Date'),
            (80,180,130,110,100,100,90,90,110))

        def load():
            rows = [[str(b["_id"]),b.get("prop_title",""),b.get("customer_name",""),
                     b.get("customer_phone",""),b.get("start_date",""),b.get("end_date",""),
                     b.get("total_amt",""),b.get("status",""),b.get("booked_on","")]
                    for b in bookings_col.find({"prop_id":{"$in":ids}}).sort("booked_on",-1)]
            fill_tree(tree,rows)

        bf = tk.Frame(self.main,bg=BG)
        bf.pack(fill='x',padx=20,pady=6)

        def approve():
            sel = tree.selection()
            if not sel: return
            vals = tree.item(sel[0])['values']
            bid = vals[0]
            if vals[7]!='PENDING':
                messagebox.showinfo('Info','Only PENDING bookings can be approved.'); return
            booking = bookings_col.find_one({"_id":oid(bid)})
            bookings_col.update_one({"_id":oid(bid)},{"$set":{"status":"APPROVED"}})
            props_col.update_one({"_id":oid(booking["prop_id"])},{"$set":{"status":"BOOKED"}})
            txns_col.insert_one({
                "booking_id":bid,"prop_title":booking.get("prop_title",""),
                "customer_name":booking.get("customer_name",""),
                "amount":booking.get("total_amt",0),
                "mode":"UPI","txn_date":today(),"status":"SUCCESS"})
            audit_booking(bid,"PENDING","APPROVED")
            messagebox.showinfo('Approved','Booking approved! Transaction created.')
            load()

        def reject():
            sel = tree.selection()
            if not sel: return
            vals = tree.item(sel[0])['values']
            bid = vals[0]
            booking = bookings_col.find_one({"_id":oid(bid)})
            bookings_col.update_one({"_id":oid(bid)},{"$set":{"status":"REJECTED"}})
            props_col.update_one({"_id":oid(booking["prop_id"])},{"$set":{"status":"AVAILABLE"}})
            audit_booking(bid,vals[7],"REJECTED")
            messagebox.showinfo('Rejected','Booking rejected.')
            load()

        mkbtn(bf,'Approve',approve,bg=GREEN).pack(side='left',padx=4)
        mkbtn(bf,'Reject', reject, bg=RED).pack(side='left',padx=4)
        mkbtn(bf,'Refresh',load,   bg=MUTED).pack(side='left',padx=4)
        load()

    # ══════════════════════════════════════════
    # CUSTOMER — BROWSE
    # ══════════════════════════════════════════
    def _cust_browse(self):
        self._header('Browse Properties','Available properties from MongoDB')
        sf = tk.Frame(self.main,bg=BG)
        sf.pack(fill='x',padx=20,pady=8)
        tk.Label(sf,text='Search:',bg=BG,fg=MUTED,
                 font=('Segoe UI',10)).pack(side='left')
        sv   = tk.StringVar()
        catv = tk.StringVar(value='ALL')
        mkent(sf,sv,w=22).pack(side='left',padx=8)
        mkcmb(sf,['ALL','Retail','Food Court','Office',
                  'Residential','Anchor','Kiosk'],catv,w=14).pack(side='left',padx=4)

        tree = make_tree(self.main,
            ('ID','Title','Location','Category','Area','Rent/mo','Description','Owner'),
            (80,190,160,110,70,100,200,130))

        all_props = []
        def load(*_):
            nonlocal all_props
            q = {"status":"AVAILABLE"}
            if catv.get()!='ALL': q["category"]=catv.get()
            all_props = list(props_col.find(q))
            kw = sv.get().strip().lower()
            filtered = [p for p in all_props
                        if not kw or kw in p["title"].lower()
                        or kw in p["location"].lower()
                        or kw in p["category"].lower()]
            fill_tree(tree,[[str(p["_id"]),p["title"],p["location"],p["category"],
                              p.get("area_sqft",""),p["rent_price"],
                              p.get("description",""),p.get("owner_name","")]
                             for p in filtered])

        sv.trace('w',load); catv.trace('w',load)
        mkbtn(sf,'Search',load,bg=ACCENT).pack(side='left',padx=4)

        sec(self.main,'Book Selected Property')

        card = self._form('Booking Details')
        sd = tk.StringVar(value=str(date.today()))
        ed = tk.StringVar()
        nv = tk.StringVar()

        self._frow(card,'Start Date *',lambda p: mkent(p,sd), 0)
        self._frow(card,'End Date *',  lambda p: mkent(p,ed), 1)
        tk.Label(card,text='Format: YYYY-MM-DD  (example: 2026-04-01)',
                 bg=WHITE,fg=MUTED,font=('Segoe UI',8)).grid(
            row=2,column=1,padx=(0,8),sticky='w')
        self._frow(card,'Notes',lambda p: mkent(p,nv,w=36), 3)

        msg = tk.Label(card,text='',bg=WHITE,fg=GREEN,
                       font=('Segoe UI',10),wraplength=500,justify='left')
        msg.grid(row=5,column=1,padx=(0,8),pady=4,sticky='w')

        def book():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo('Select','Select a property first.'); return
            vals = tree.item(sel[0])['values']
            pid  = vals[0]
            rent = float(str(vals[5]).replace(',',''))
            if not sd.get() or not ed.get():
                messagebox.showwarning('Dates','Enter start and end dates.'); return
            try:
                s = date.fromisoformat(sd.get())
                e = date.fromisoformat(ed.get())
                if e<=s: raise ValueError
            except:
                messagebox.showerror('Error','Invalid dates. Use YYYY-MM-DD, end > start.'); return
            months = max(1,round((e-s).days/30))
            total  = rent*months
            me = users_col.find_one({"_id":oid(self.uid)})
            bookings_col.insert_one({
                "prop_id":pid,"prop_title":vals[1],"prop_location":vals[2],
                "customer_id":self.uid,
                "customer_name":me.get("full_name","") if me else "",
                "customer_phone":me.get("phone","") if me else "",
                "start_date":sd.get(),"end_date":ed.get(),
                "total_amt":total,"notes":nv.get(),
                "status":"PENDING","booked_on":today()})
            msg.config(text=f'Booking sent for "{vals[1]}"!\n'
                            f'{months} month(s) | Total: Rs.{total:,.0f}\n'
                            f'Status: PENDING - awaiting approval.')
            load()

        mkbtn(card,'Send Booking Request',book,bg=ACCENT).grid(
            row=4,column=1,padx=(0,8),pady=10,sticky='w')
        load()

    # ══════════════════════════════════════════
    # CUSTOMER — MY BOOKINGS
    # ══════════════════════════════════════════
    def _cust_mybooks(self):
        self._header('My Bookings','Your bookings from MongoDB')
        tree = make_tree(self.main,
            ('ID','Property','Location','Start','End','Amount','Status','Booked On'),
            (80,200,160,100,100,100,100,110))

        def load():
            rows = [[str(b["_id"]),b.get("prop_title",""),b.get("prop_location",""),
                     b.get("start_date",""),b.get("end_date",""),
                     b.get("total_amt",""),b.get("status",""),b.get("booked_on","")]
                    for b in bookings_col.find({"customer_id":self.uid}).sort("booked_on",-1)]
            fill_tree(tree,rows)

        bf = tk.Frame(self.main,bg=BG)
        bf.pack(fill='x',padx=20,pady=6)

        def cancel():
            sel = tree.selection()
            if not sel: return
            vals = tree.item(sel[0])['values']
            bid,status = vals[0],vals[6]
            if status not in ('PENDING','APPROVED'):
                messagebox.showinfo('Info',f'Cannot cancel a {status} booking.'); return
            if not messagebox.askyesno('Cancel','Cancel this booking?'): return
            booking = bookings_col.find_one({"_id":oid(bid)})
            bookings_col.update_one({"_id":oid(bid)},{"$set":{"status":"CANCELLED"}})
            if booking:
                props_col.update_one({"_id":oid(booking["prop_id"])},
                                     {"$set":{"status":"AVAILABLE"}})
            audit_booking(bid,status,"CANCELLED")
            messagebox.showinfo('Cancelled','Booking cancelled.')
            load()

        mkbtn(bf,'Cancel Booking',cancel,bg=RED).pack(side='left',padx=4)
        mkbtn(bf,'Refresh',       load,  bg=MUTED).pack(side='left',padx=4)

        lf = tk.Frame(self.main,bg=BG)
        lf.pack(fill='x',padx=20,pady=4)
        for txt,col in [('PENDING',ORANGE),('APPROVED',GREEN),
                         ('REJECTED',RED),('CANCELLED',MUTED)]:
            tk.Label(lf,text=f'  {txt}',bg=BG,fg=col,
                     font=('Segoe UI',9)).pack(side='left',padx=10)
        load()


# ══════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════
if __name__ == '__main__':
    print("Connecting to MongoDB...")
    seed_data()
    print("Launching eMall GUI...")
    LoginWin().mainloop()
