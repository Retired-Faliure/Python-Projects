# Railway Reservation System

A desktop railway reservation prototype built with Python, Tkinter, ttkbootstrap and MySQL. It demonstrates account registration and login, train browsing, passenger booking, booking cancellation, and administrative train/model management.

## Features
- Tkinter GUI with ttkbootstrap theme
- User registration and login with salted PBKDF2-HMAC-SHA256 password hashes
- MySQL-backed users, train/model inventory and bookings
- Booking totals calculated with `Decimal`
- Inventory availability checks protected by a database transaction
- User-scoped booking history and cancellation
- Admin model add, edit and delete workflows

## Requirements
- Python 3.10+
- MySQL Server 8.0+ (or a compatible MySQL server)
- Dependencies in `requirements.txt`

## 1. Install Python dependencies (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 2. Configure MySQL

Create a MySQL account with permission to create/use the project database, or create the database and grant permissions manually. Set the connection variables in the PowerShell session before launching:

```powershell
$env:RRS_DB_HOST = "localhost"
$env:RRS_DB_USER = "your_mysql_user"
$env:RRS_DB_PASS = "your_mysql_password"
$env:RRS_DB_NAME = "railways_full"
$env:RRS_ADMIN_SECRET = "choose_a_long_unique_admin_secret"
```

The application creates its tables on startup. It also inserts three demonstration train records when the model table is empty.

**Never commit real database passwords or the admin secret.** These values are read from environment variables and are not stored in the source code.

## 3. Run

```powershell
python ishan.py
```

## Database tables
- `user_account` — registered user accounts and password hashes
- `model` — train/model name, availability, health/status, fare and optional image path
- `booking` — passenger count, booking amount, timestamp and references to user/train

## Notes
- This is an educational reservation-system prototype, not a live railway ticketing service.
- Admin access requires `RRS_ADMIN_SECRET` to be configured.
- Configure a dedicated least-privilege MySQL account rather than using the MySQL root account.
- Train images are optional. The app stores image paths; it does not bundle the user's local image files.
