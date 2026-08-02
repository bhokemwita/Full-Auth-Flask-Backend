# 📝 Productivity App Backend API

A secure Flask API backend for a productivity application with full authentication and user-owned notes.

## 🎯 Features

- **Full Authentication**: Signup, Login, Logout with session-based auth
- **User Ownership**: Each user can only access their own notes
- **CRUD Operations**: Create, Read, Update, Delete notes
- **Pagination**: Index routes support pagination (page, per_page)
- **Security**: Passwords hashed with bcrypt, session management
- **Validation**: Multiple levels of validation (database, model, schema)

## 🛠️ Technologies

- **Python 3.9+**
- **Flask 2.2.2** - Web framework
- **Flask-SQLAlchemy 3.0.3** - ORM
- **Flask-Migrate 3.1.0** - Database migrations
- **Flask-Bcrypt 1.0.1** - Password hashing
- **Marshmallow 3.20.1** - Serialization/Validation
- **SQLite** - Database

## 📦 Installation

### Prerequisites
- Python 3.9 or higher
- Pipenv

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/productivity-app-backend.git
   cd productivity-app-backend