"""
Railway Reservation System — ttkbootstrap + MySQL + PBKDF2
Single-file app (modern look)
(Updated: quantity -> passengers, removed days, rent -> fare)
"""

import os
import sys
import binascii
import hashlib
import secrets
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime

# Tkinter + ttk
import tkinter as tk
from tkinter import messagebox, filedialog, simpledialog
import tkinter.ttk as ttk

# ttkbootstrap for theme & modern widgets
import ttkbootstrap as tb
from ttkbootstrap.constants import *

# PIL for image handling (optional for admin)
from PIL import Image, ImageTk

# MySQL connector
import mysql.connector
from mysql.connector import errorcode

# --- Configuration (can override via environment variables) ---
DB_CONFIG = {
    'host': os.environ.get('RRS_DB_HOST', 'localhost'),
    'user': os.environ.get('RRS_DB_USER', 'root'),
    'password': os.environ.get('RRS_DB_PASS'),
    'database': os.environ.get('RRS_DB_NAME', 'railways_full'),
}
IMAGES_DIR = os.environ.get('RRS_IMAGES_DIR', 'images')
ADMIN_SECRET = os.environ.get('RRS_ADMIN_SECRET')

os.makedirs(IMAGES_DIR, exist_ok=True)

# --- PBKDF2 helpers ---
PBKDF2_ITERATIONS = 200_000
SALT_BYTES = 16
DKLEN = 32

def make_salt_hex():
    return binascii.hexlify(secrets.token_bytes(SALT_BYTES)).decode('ascii')

def hash_password_pbkdf2(password: str, salt_hex: str) -> str:
    salt = binascii.unhexlify(salt_hex.encode('ascii'))
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, PBKDF2_ITERATIONS, dklen=DKLEN)
    return binascii.hexlify(dk).decode('ascii')

# --- DB helpers ---
def connect_server():
    return mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        autocommit=True,
    )

def connect_db():
    return mysql.connector.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database=DB_CONFIG['database'],
        autocommit=False,
    )

def initialize_database():
    cnx = None
    try:
        cnx = connect_server()
        cursor = cnx.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` DEFAULT CHARACTER SET 'utf8mb4'")
        cnx.database = DB_CONFIG['database']

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS model (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(200) UNIQUE,
            image_path VARCHAR(500),
            availability INT DEFAULT 0,
            health VARCHAR(100),
            fare DECIMAL(10,2)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_account (
            uid INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) UNIQUE,
            password_hash VARCHAR(128),
            salt VARCHAR(64),
            phone VARCHAR(20)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS booking (
            booking_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            model_id INT,
            passengers INT,
            amount DECIMAL(12,2),
            booking_date DATETIME,
            FOREIGN KEY (user_id) REFERENCES user_account(uid) ON DELETE CASCADE,
            FOREIGN KEY (model_id) REFERENCES model(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)

        cursor.close()
        cnx.close()
        print("Database initialized or already present.")
    except mysql.connector.Error as err:
        print("DB init error:", err)
        if cnx:
            cnx.close()
        sys.exit(1)

# --- Seed demo data ---
def seed_demo_models():
    cnx = None; cursor = None
    try:
        cnx = connect_db()
        cursor = cnx.cursor()
        cursor.execute('SELECT COUNT(*) FROM model')
        if cursor.fetchone()[0] == 0:
            demo = [
                ('Express 101', os.path.join(IMAGES_DIR, 'train1.png'), 10, 'Excellent', Decimal('500.00')),
                ('Intercity 202', os.path.join(IMAGES_DIR, 'train2.png'), 6, 'Very Good', Decimal('350.00')),
                ('Local 303', os.path.join(IMAGES_DIR, 'train3.png'), 20, 'Good', Decimal('100.00')),
            ]
            cursor.executemany('INSERT INTO model (name,image_path,availability,health,fare) VALUES (%s,%s,%s,%s,%s)',
                               [(m[0], m[1], m[2], m[3], str(m[4])) for m in demo])
            cnx.commit()
    except Exception as e:
        print("Seed demo error (non-fatal):", e)
    finally:
        if cursor: cursor.close()
        if cnx: cnx.close()

# money helper (fare * passengers)
def money_fare(fare_decimal: Decimal, passengers: int) -> Decimal:
    return (fare_decimal * Decimal(passengers)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

def parse_model_fields(name_text: str, availability_text: str, health_text: str, fare_text: str):
    name = name_text.strip()
    health = health_text.strip()
    if not name:
        raise ValueError("Train/model name is required.")
    if len(name) > 200:
        raise ValueError("Name must be 200 characters or fewer.")
    try:
        availability = int(availability_text.strip())
    except ValueError:
        raise ValueError("Availability must be a whole number.")
    if availability < 0:
        raise ValueError("Availability cannot be negative.")
    if len(health) > 100:
        raise ValueError("Health/status must be 100 characters or fewer.")
    try:
        fare = Decimal(fare_text.strip()).quantize(Decimal("0.01"))
    except Exception:
        raise ValueError("Fare must be a valid amount, such as 250 or 250.50.")
    if not fare.is_finite() or fare < 0:
        raise ValueError("Fare must be a finite, non-negative amount.")
    return name, availability, health, fare


# --- README & REPORT generator ---
def write_readme_and_report():
    readme = f"""
Railway Reservation System — Full Project
======================================
This project implements a GUI-based railway reservation system using Python (ttkbootstrap) and MySQL.

How to run:
- Install dependencies: pip install mysql-connector-python pillow ttkbootstrap
- Update DB credentials via environment variables or modify DB_CONFIG in the script
- Run: python railway_system_tb.py
"""
    try:
        with open('README.txt', 'w', encoding='utf-8') as f:
            f.write(readme)
        report = {
            'title': 'Railway Reservation System - Project Report',
            'features': ['User registration and login', 'PBKDF2 hashed passwords', 'Browse trains', 'Book tickets', 'Admin model management', 'Booking cancellation'],
            'database': DB_CONFIG['database'],
            'author': 'Generated by assistant',
        }
        import json
        with open('PROJECT_REPORT.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
    except Exception as e:
        print("Failed to write README/REPORT:", e)

# --- UI App (ttkbootstrap) ---
class App(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Railway Reservation System (Project Full)")
        self.minsize(900, 600)
        self.geometry("1100x700")
        self.current_user = None

        # container for pages
        container = tb.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for Page in (LoginPage, SignUpPage, HomePage, BrowsePage, BookingsPage, AdminPage):
            page = Page(parent=container, controller=self)
            self.frames[Page.__name__] = page
            page.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginPage")

    def show_frame(self, name):
        frame = self.frames[name]
        frame.tkraise()

# --- Pages ---
class LoginPage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tb.Label(self, text="RAILWAY RESERVATION", font=("Helvetica", 28)).pack(pady=16)
        frm = tb.Frame(self); frm.pack(pady=10)

        tb.Label(frm, text="Username:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.username = tb.Entry(frm, width=30); self.username.grid(row=0, column=1, pady=6)

        tb.Label(frm, text="Password:").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        self.password = tb.Entry(frm, show="*", width=30); self.password.grid(row=1, column=1, pady=6)

        btnf = tb.Frame(self); btnf.pack(pady=8)
        tb.Button(btnf, text="Login", bootstyle="primary", command=self.login).grid(row=0, column=0, padx=6)
        tb.Button(btnf, text="Sign Up", bootstyle="secondary", command=lambda: controller.show_frame("SignUpPage")).grid(row=0, column=1, padx=6)
        tb.Button(btnf, text="Admin", bootstyle="info", command=self.admin_login).grid(row=0, column=2, padx=6)

    def login(self):
        user = self.username.get().strip()
        pwd = self.password.get().strip()
        if not user or not pwd:
            messagebox.showerror("Error", "Enter credentials")
            return
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('SELECT uid, password_hash, salt FROM user_account WHERE username=%s', (user,))
            row = cursor.fetchone()
            if row:
                uid, stored_hash, stored_salt = row
                if hash_password_pbkdf2(pwd, stored_salt) == stored_hash:
                    self.controller.current_user = uid
                    messagebox.showinfo("Success", f"Welcome {user}")
                    self.controller.show_frame("HomePage")
                    return
            messagebox.showerror("Error", "Invalid credentials")
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

    def admin_login(self):
        secret = simpledialog.askstring("Admin", "Enter admin secret:")
        if not ADMIN_SECRET:
            messagebox.showerror(
                "Admin login unavailable",
                "Set the RRS_ADMIN_SECRET environment variable before starting the app."
            )
            return
        if secret and secrets.compare_digest(secret, ADMIN_SECRET):
            self.controller.show_frame("AdminPage")
        else:
            messagebox.showerror("Error", "Wrong admin secret")

class SignUpPage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tb.Label(self, text="CREATE ACCOUNT", font=("Helvetica", 20)).pack(pady=8)
        frm = tb.Frame(self); frm.pack(pady=6)

        tb.Label(frm, text="Username:").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.username = tb.Entry(frm, width=30); self.username.grid(row=0, column=1)

        tb.Label(frm, text="Password:").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        self.password = tb.Entry(frm, show="*", width=30); self.password.grid(row=1, column=1)

        tb.Label(frm, text="Phone:").grid(row=2, column=0, sticky="e", padx=6, pady=6)
        self.phone = tb.Entry(frm, width=30); self.phone.grid(row=2, column=1)

        btnf = tb.Frame(self); btnf.pack(pady=8)
        tb.Button(btnf, text="Create", bootstyle="success", command=self.create).grid(row=0, column=0, padx=6)
        tb.Button(btnf, text="Back", bootstyle="secondary", command=lambda: controller.show_frame("LoginPage")).grid(row=0, column=1, padx=6)

    def create(self):
        u = self.username.get().strip(); p = self.password.get(); ph = self.phone.get().strip()
        if not u or not p.strip():
            messagebox.showerror("Error", "Username/password required"); return
        if len(u) > 100 or len(p) > 256 or len(ph) > 20:
            messagebox.showerror('Error', 'Username, password, or phone exceeds the allowed length')
            return
        salt_hex = make_salt_hex()
        p_hash = hash_password_pbkdf2(p, salt_hex)
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('INSERT INTO user_account (username,password_hash,salt,phone) VALUES (%s,%s,%s,%s)', (u, p_hash, salt_hex, ph))
            cnx.commit()
            messagebox.showinfo("Success", "Account created")
            self.controller.show_frame("LoginPage")
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Username already exists")
        except mysql.connector.Error as e:
            messagebox.showerror("DB Error", str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

class HomePage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        tb.Label(self, text="HOME", font=("Helvetica", 22)).pack(pady=8)
        btnf = tb.Frame(self); btnf.pack(pady=10)
        tb.Button(btnf, text="Browse Trains", bootstyle="primary", width=18, command=lambda: controller.show_frame("BrowsePage")).grid(row=0,column=0,padx=6)
        tb.Button(btnf, text="My Bookings", bootstyle="info", width=18, command=lambda: controller.show_frame("BookingsPage")).grid(row=0,column=1,padx=6)
        tb.Button(btnf, text="Logout", bootstyle="danger", width=18, command=self.logout).grid(row=0,column=2,padx=6)

    def logout(self):
        self.controller.current_user = None
        self.controller.show_frame("LoginPage")

class BrowsePage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tb.Label(self, text="BROWSE TRAINS", font=("Helvetica",18)).pack(pady=6)

        content = tb.Frame(self)
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        left = tb.Frame(content)
        left.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        right = tb.Frame(content)
        right.grid(row=0, column=1, sticky="n", padx=8, pady=8)

        cols = ('name','avail','health','fare')
        self.tree = ttk.Treeview(left, columns=cols, show='headings')
        self.tree.heading('name', text='NAME')
        self.tree.heading('avail', text='AVAIL')
        self.tree.heading('health', text='HEALTH')
        self.tree.heading('fare', text='FARE')

        self.tree.column('name', width=320, anchor='w')
        self.tree.column('avail', width=80, anchor='center')
        self.tree.column('health', width=200, anchor='w')
        self.tree.column('fare', width=100, anchor='center')

        vsb = ttk.Scrollbar(left, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        self.tree.pack(fill='both', expand=True)

        controls = tb.Frame(right)
        controls.pack(anchor='n')

        tb.Label(controls, text='Passengers:').grid(row=0,column=0, sticky='e', padx=4, pady=4)
        self.passengers = tb.Entry(controls, width=6); self.passengers.grid(row=0,column=1, pady=4)

        tb.Button(controls, text='Book Selected', bootstyle='success', command=self.book_selected).grid(row=1, column=0, columnspan=2, pady=8)
        tb.Button(controls, text='Refresh', bootstyle='secondary', command=self.load_models).grid(row=2, column=0, columnspan=2, pady=4)
        tb.Button(controls, text='Back', bootstyle='warning', command=lambda: controller.show_frame('HomePage')).grid(row=3, column=0, columnspan=2, pady=4)

        self.load_models()

    def load_models(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('SELECT id, name, availability, health, fare FROM model')
            for row in cursor.fetchall():
                mid, name, avail, health, fare = row
                # show fare as float for readability
                fare_display = float(fare) if fare is not None else 0.0
                self.tree.insert('', 'end', iid=mid, values=(name, avail, health, fare_display))
        except mysql.connector.Error as e:
            messagebox.showerror('DB Error', str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

    def book_selected(self):
        if not self.controller.current_user:
            messagebox.showerror('Error', 'Login required')
            return
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror('Error', 'Select a train')
            return
        mid = int(sel[0])
        try:
            passengers = int(self.passengers.get())
            if passengers <= 0:
                raise ValueError
        except Exception:
            messagebox.showerror('Error', 'Invalid passengers'); return

        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('SELECT availability, fare FROM model WHERE id=%s FOR UPDATE', (mid,))
            row = cursor.fetchone()
            if not row:
                messagebox.showerror('Error', 'Model not found'); return
            availability, fare_value = row
            if availability < passengers:
                messagebox.showerror('Error', 'Not enough availability'); return
            fare_dec = Decimal(str(fare_value))
            amount = money_fare(fare_dec, passengers)
            cursor.execute('INSERT INTO booking (user_id,model_id,passengers,amount,booking_date) VALUES (%s,%s,%s,%s,%s)',
                           (self.controller.current_user, mid, passengers, str(amount), datetime.now()))
            cursor.execute('UPDATE model SET availability = availability - %s WHERE id=%s AND availability >= %s', (passengers, mid, passengers))
            if cursor.rowcount != 1:
                raise mysql.connector.Error(msg='Availability changed during booking. Please refresh and try again.')
            cnx.commit()
            messagebox.showinfo('Booked', f'Booking created — Amount: {amount}')
            self.load_models()
            # refresh bookings if page exists
            if 'BookingsPage' in self.controller.frames:
                try: self.controller.frames['BookingsPage'].load_bookings()
                except Exception: pass
        except mysql.connector.Error as e:
            if cnx: cnx.rollback()
            messagebox.showerror('DB Error', str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

class BookingsPage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tb.Label(self, text="MY BOOKINGS", font=("Helvetica", 18)).pack(pady=6)

        cols = ('booking_id','model','passengers','amount','date')
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, anchor='center')
        self.tree.pack(pady=8, fill='both', expand=True)

        btnf = tb.Frame(self); btnf.pack(pady=4)
        tb.Button(btnf, text="Refresh", bootstyle='secondary', command=self.load_bookings).grid(row=0,column=0,padx=6)
        tb.Button(btnf, text="Cancel Selected", bootstyle='danger', command=self.cancel_selected).grid(row=0,column=1,padx=6)
        tb.Button(btnf, text="Back", bootstyle='warning', command=lambda: controller.show_frame('HomePage')).grid(row=0,column=2,padx=6)

    def load_bookings(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        if not self.controller.current_user:
            return
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('''SELECT b.booking_id, m.name, b.passengers, b.amount, b.booking_date
                              FROM booking b JOIN model m ON b.model_id=m.id WHERE b.user_id=%s''', (self.controller.current_user,))
            for row in cursor.fetchall():
                bid, name, passengers, amount, bdate = row
                date_str = bdate.strftime('%Y-%m-%d %H:%M:%S') if isinstance(bdate, datetime) else str(bdate)
                self.tree.insert('', 'end', iid=bid, values=(bid, name, passengers, float(amount), date_str))
        except mysql.connector.Error as e:
            messagebox.showerror('DB Error', str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

    def cancel_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror('Error', 'Select booking'); return
        bid = int(sel[0])
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('SELECT model_id, passengers FROM booking WHERE booking_id=%s AND user_id=%s', (bid, self.controller.current_user))
            row = cursor.fetchone()
            if not row:
                messagebox.showerror('Error','Booking not found'); return
            mid, passengers = row
            cursor.execute('UPDATE model SET availability = availability + %s WHERE id=%s', (passengers, mid))
            cursor.execute('DELETE FROM booking WHERE booking_id=%s', (bid,))
            cnx.commit()
            messagebox.showinfo('Cancelled','Booking cancelled')
            self.load_bookings()
            if 'BrowsePage' in self.controller.frames:
                try: self.controller.frames['BrowsePage'].load_models()
                except Exception: pass
        except mysql.connector.Error as e:
            if cnx: cnx.rollback()
            messagebox.showerror('DB Error', str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

class AdminPage(tb.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        tb.Label(self, text="ADMIN PANEL", font=("Helvetica", 18)).pack(pady=6)
        top = tb.Frame(self); top.pack(pady=6)
        tb.Button(top, text="Add Model", bootstyle='success', command=self.add_model_dialog).grid(row=0,column=0,padx=6)
        tb.Button(top, text="Refresh", bootstyle='secondary', command=self.load_models).grid(row=0,column=1,padx=6)
        tb.Button(top, text="Back", bootstyle='warning', command=lambda: controller.show_frame('LoginPage')).grid(row=0,column=2,padx=6)

        cols = ('id','name','avail','health','fare','path')
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, anchor='center')
        self.tree.pack(pady=8, fill='both', expand=True)

        btnf = tb.Frame(self); btnf.pack(pady=4)
        tb.Button(btnf, text="Edit Selected", bootstyle='info', command=self.edit_selected).grid(row=0,column=0,padx=6)
        tb.Button(btnf, text="Delete Selected", bootstyle='danger', command=self.delete_selected).grid(row=0,column=1,padx=6)

        self.load_models()

    def load_models(self):
        for r in self.tree.get_children(): self.tree.delete(r)
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('SELECT id,name,availability,health,fare,image_path FROM model')
            for row in cursor.fetchall():
                self.tree.insert('', 'end', iid=row[0], values=row)
        except mysql.connector.Error as e:
            messagebox.showerror('DB Error', str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

    def add_model_dialog(self):
        dlg = tb.Toplevel(self); dlg.title("Add Model")
        tb.Label(dlg, text="Name").grid(row=0,column=0); name_e = tb.Entry(dlg); name_e.grid(row=0,column=1)
        tb.Label(dlg, text="Availability").grid(row=1,column=0); avail_e = tb.Entry(dlg); avail_e.grid(row=1,column=1)
        tb.Label(dlg, text="Health").grid(row=2,column=0); health_e = tb.Entry(dlg); health_e.grid(row=2,column=1)
        tb.Label(dlg, text="Fare").grid(row=3,column=0); fare_e = tb.Entry(dlg); fare_e.grid(row=3,column=1)
        img_path = tb.StringVar()
        tb.Label(dlg, text="Image").grid(row=4,column=0); tb.Entry(dlg,textvariable=img_path).grid(row=4,column=1)
        def browse():
            p = filedialog.askopenfilename(filetypes=[('PNG','*.png'),('JPG','*.jpg'),('All','*.*')])
            if p: img_path.set(p)
        tb.Button(dlg, text="Browse", command=browse).grid(row=4,column=2)
        def add():
            try:
                name, avail, health, fare = parse_model_fields(
                    name_e.get(), avail_e.get() or "0", health_e.get(), fare_e.get() or "0"
                )
            except ValueError as exc:
                messagebox.showerror("Invalid model details", str(exc))
                return
            p = img_path.get().strip()
            img_target = ''
            if p:
                try:
                    base = os.path.basename(p)
                    img_target = os.path.join(IMAGES_DIR, f"{secrets.token_hex(6)}_{base}")
                    with open(p,'rb') as rf, open(img_target,'wb') as wf:
                        wf.write(rf.read())
                except Exception as ex:
                    messagebox.showerror('Error','Image copy failed: '+str(ex)); return
            cnx = None; cursor = None
            try:
                cnx = connect_db(); cursor = cnx.cursor()
                cursor.execute('INSERT INTO model (name,image_path,availability,health,fare) VALUES (%s,%s,%s,%s,%s)', (name,img_target,avail,health,str(fare)))
                cnx.commit(); messagebox.showinfo('Added','Model added'); dlg.destroy(); self.load_models()
            except mysql.connector.IntegrityError:
                messagebox.showerror('Error','Name must be unique')
            except mysql.connector.Error as e:
                messagebox.showerror('DB Error', str(e))
            finally:
                if cursor: cursor.close()
                if cnx: cnx.close()
        tb.Button(dlg, text="Add", command=add).grid(row=5,column=0,columnspan=2,pady=6)

    def edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror('Error','Select a model'); return
        mid = int(sel[0])
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            cursor.execute('SELECT name,availability,health,fare,image_path FROM model WHERE id=%s',(mid,))
            row = cursor.fetchone()
        except mysql.connector.Error as e:
            messagebox.showerror('DB Error', str(e)); return
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()
        if not row:
            messagebox.showerror('Error','Not found'); return

        dlg = tb.Toplevel(self); dlg.title("Edit Model")
        tb.Label(dlg, text='Name').grid(row=0,column=0); name_e = tb.Entry(dlg); name_e.grid(row=0,column=1); name_e.insert(0,row[0])
        tb.Label(dlg, text='Availability').grid(row=1,column=0); avail_e = tb.Entry(dlg); avail_e.grid(row=1,column=1); avail_e.insert(0,row[1])
        tb.Label(dlg, text='Health').grid(row=2,column=0); health_e = tb.Entry(dlg); health_e.grid(row=2,column=1); health_e.insert(0,row[2])
        tb.Label(dlg, text='Fare').grid(row=3,column=0); fare_e = tb.Entry(dlg); fare_e.grid(row=3,column=1); fare_e.insert(0,str(row[3]))
        img_path = tb.StringVar(value=row[4] or '')
        tb.Label(dlg, text='Image').grid(row=4,column=0); tb.Entry(dlg,textvariable=img_path).grid(row=4,column=1)
        def browse():
            p = filedialog.askopenfilename(filetypes=[('PNG','*.png'),('JPG','*.jpg'),('All','*.*')])
            if p: img_path.set(p)
        tb.Button(dlg, text='Browse', command=browse).grid(row=4,column=2)

        def save():
            try:
                name, avail, health, fare = parse_model_fields(
                    name_e.get(), avail_e.get() or "0", health_e.get(), fare_e.get() or "0"
                )
            except ValueError as exc:
                messagebox.showerror("Invalid model details", str(exc))
                return
            p = img_path.get().strip()
            img_target = row[4]
            if p and os.path.exists(p):
                try:
                    base = os.path.basename(p)
                    img_target = os.path.join(IMAGES_DIR, f"{secrets.token_hex(6)}_{base}")
                    with open(p,'rb') as rf, open(img_target,'wb') as wf: wf.write(rf.read())
                except Exception as ex:
                    messagebox.showerror('Error','Image copy failed'); return
            cnx = None; cursor = None
            try:
                cnx = connect_db(); cursor = cnx.cursor()
                cursor.execute('UPDATE model SET name=%s, image_path=%s, availability=%s, health=%s, fare=%s WHERE id=%s',
                               (name,img_target,avail,health,str(fare),mid))
                cnx.commit(); messagebox.showinfo('Saved','Model updated'); dlg.destroy(); self.load_models()
            except mysql.connector.IntegrityError:
                messagebox.showerror('Error','Name must be unique')
            except mysql.connector.Error as e:
                messagebox.showerror('DB Error', str(e))
            finally:
                if cursor: cursor.close()
                if cnx: cnx.close()

        tb.Button(dlg, text='Save', command=save).grid(row=5,column=0,columnspan=2,pady=6)

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror('Error','Select a model'); return
        mid = int(sel[0])
        if not messagebox.askyesno('Confirm','Delete selected model?'):
            return
        cnx = None; cursor = None
        try:
            cnx = connect_db(); cursor = cnx.cursor()
            # best effort: remove image file
            cursor.execute('SELECT image_path FROM model WHERE id=%s', (mid,))
            r = cursor.fetchone()
            if r and r[0]:
                try:
                    os.remove(r[0])
                except Exception:
                    pass
            cursor.execute('DELETE FROM model WHERE id=%s', (mid,))
            cnx.commit()
            messagebox.showinfo('Deleted','Model deleted')
            self.load_models()
        except mysql.connector.Error as e:
            messagebox.showerror('DB Error', str(e))
        finally:
            if cursor: cursor.close()
            if cnx: cnx.close()

# --- Main ---
if __name__ == '__main__':
    if not DB_CONFIG['password']:
        print("Configuration error: set RRS_DB_PASS before launching the application.")
        sys.exit(1)
    initialize_database()
    seed_demo_models()
    write_readme_and_report()
    app = App()
    app.mainloop()

