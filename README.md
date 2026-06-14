# Smart Library Management System

A comprehensive web-based Library Management System built with Flask that streamlines book borrowing, returns, and digital resource management for administrators and members.

## 🚀 Features

### 👤 Member Features

* Search and browse books by title, author, or category.
* Borrow physical books with inventory tracking.
* Read or download e-books from the digital library.
* View borrowing history and due dates.
* Automatic overdue fine calculation ($1/day).
* Secure password reset via email.

### 👨‍💼 Administrator Features

* Centralized admin dashboard.
* Manage users and administrative roles.
* Add physical books and upload e-books.
* Monitor all transactions, returns, and fines.

## 🛠️ Tech Stack

* **Backend:** Python, Flask
* **Database:** SQLAlchemy (MySQL/SQLite)
* **Authentication:** Flask-Login, Flask-Bcrypt
* **Forms:** Flask-WTF
* **Email Service:** Flask-Mail
* **Frontend:** HTML5, CSS3, Jinja2

## 📂 Project Structure

```text
smart_library_system/
│
├── app/
│   ├── __init__.py
│   ├── routes.py           # Application routes and business logic
│   ├── models.py           # Database models
│   ├── forms.py            # Form validation
│   ├── templates/          # HTML templates
│   └── static/             # CSS, JavaScript, images, and uploads
│
├── instance/
│   └── site.db             # SQLite database (auto-generated)
│
├── create_mysql_schema.sql # MySQL database schema
├── requirements.txt        # Project dependencies
├── run.py                  # Application entry point
├── config.py               # Application configuration
├── README.md               # Project documentation
└── .env                    # Environment variables
```

## ⚙️ Installation

```bash
git clone <repository-url>
cd smart_library_system

python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows

pip install -r requirements.txt
python run.py
```

## 📸 Key Functionalities

* Book and user management
* Borrowing and return system
* Digital e-book library
* Fine calculation system
* Email-based password recovery
* Role-based authentication and authorization
