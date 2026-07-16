# Online University Course Registration & Payment System
### Django + MySQL + REST API

---

## 🚀 Setup Guide (Windows with VS Code)

### Step 1: Install Required Software

1. **Python 3.11+** → https://www.python.org/downloads/
   - During install: ✅ Check "Add Python to PATH"

2. **MySQL Community Server** → https://dev.mysql.com/downloads/mysql/
   - Remember your root password

3. **VS Code** → https://code.visualstudio.com/

---

### Step 2: Create MySQL Database

Open **MySQL Command Line Client** or **MySQL Workbench** and run:

```sql
CREATE DATABASE university_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

### Step 3: Configure Database Password

Open `university_system/settings.py` and update:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'university_db',
        'USER': 'root',
        'PASSWORD': 'YOUR_MYSQL_PASSWORD_HERE',   # <-- Change this
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

---

### Step 4: Create Virtual Environment & Install Dependencies

Open the project folder in VS Code, then open the Terminal (`Ctrl + ~`):

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

> **Note for Windows:** If `mysqlclient` fails to install, download the
> pre-built wheel from https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient
> Then run: `pip install mysqlclient‑2.2.4‑cp311‑cp311‑win_amd64.whl`

---

### Step 5: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

---

### Step 6: Create Sample Data (Optional but Recommended)

```bash
python manage.py create_sample_data
```

This creates:
| Role    | Username  | Password   |
|---------|-----------|------------|
| Admin   | admin     | admin123   |
| Faculty | faculty1  | faculty123 |
| Student | student1  | student123 |

---

### Step 7: Collect Static Files & Run Server

```bash
python manage.py collectstatic --noinput
python manage.py runserver
```

Open your browser: **http://127.0.0.1:8000**

---

## 📁 Project Structure

```
university_reg/
├── university_system/          # Django project config
│   ├── settings.py             # ← Edit database password here
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── accounts/               # Auth: login, register, profiles
│   ├── courses/                # Course management + enrollment
│   ├── payments/               # Fee payment & receipts
│   └── api/                    # REST API endpoints
├── templates/                  # HTML templates
├── static/                     # CSS & JS files
├── manage.py
└── requirements.txt
```

---

## 🔌 REST API Endpoints

Base URL: `http://127.0.0.1:8000/api/`

| Method | Endpoint                          | Description           |
|--------|-----------------------------------|-----------------------|
| POST   | `auth/login/`                     | Get auth token        |
| POST   | `auth/logout/`                    | Revoke token          |
| GET    | `auth/me/`                        | Current user info     |
| GET    | `courses/`                        | List all courses      |
| GET    | `courses/{id}/`                   | Course detail         |
| GET    | `enrollments/`                    | My enrollments        |
| POST   | `enrollments/enroll/{course_id}/` | Register for course   |
| POST   | `enrollments/drop/{id}/`          | Drop a course         |
| GET    | `payments/`                       | Payment history       |
| POST   | `payments/pay/`                   | Submit payment        |
| GET    | `payments/summary/`               | Fee summary           |

### API Usage Example (Python):
```python
import requests

# Login and get token
r = requests.post('http://127.0.0.1:8000/api/auth/login/', json={
    'username': 'student1',
    'password': 'student123'
})
token = r.json()['token']

# Get courses
headers = {'Authorization': f'Token {token}'}
courses = requests.get('http://127.0.0.1:8000/api/courses/', headers=headers)
print(courses.json())
```

---

## 👥 User Roles

| Role    | Access                                                    |
|---------|-----------------------------------------------------------|
| Student | Register courses, drop courses, make payments, receipts   |
| Faculty | View their courses, approve/reject student enrollments    |
| Admin   | Full access: manage students, courses, payments           |

---

## 🛠️ Django Admin Panel

Go to: **http://127.0.0.1:8000/admin/**  
Login with: `admin` / `admin123`

Use it to:
- Create/edit/delete users, courses, enrollments
- Set credit limits and fee structures
- View payment records
