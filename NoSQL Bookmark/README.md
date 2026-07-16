# 🔖 Bookmark Manager

## Setup (run these commands once)

1. Open this folder in VS Code
2. Open terminal (Ctrl + `)
3. Run these commands one by one:

```
python -m venv venv
venv\Scripts\activate
pip install django==4.2.7 pymongo==4.6.1 dnspython==2.4.2
python manage.py migrate
```

## Run Every Day

```
venv\Scripts\activate
python manage.py runserver
```

Then open: http://127.0.0.1:8000/

## Requirements
- MongoDB must be running (check Services)
- Python 3.x installed
