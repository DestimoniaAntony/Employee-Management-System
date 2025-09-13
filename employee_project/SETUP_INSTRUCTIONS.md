# Employee Management System - Setup Instructions

## 🚀 Quick Setup for Exam

### Prerequisites
- Python 3.8+ installed
- Virtual environment (recommended)

### 1. Create Virtual Environment
```bash
python -m venv employee_env
```

### 2. Activate Virtual Environment
**Windows:**
```bash
employee_env\Scripts\activate
```

**Linux/Mac:**
```bash
source employee_env/bin/activate
```

### 3. Install Requirements
```bash
pip install -r requirements.txt
```

### 4. Run Migrations
```bash
python manage.py migrate
```

### 5. Create Admin User (Optional - already created)
```bash
python manage.py createsuperuser
```
- Username: `admin`
- Password: `admin`

### 6. Start Development Server
```bash
python manage.py runserver
```

### 7. Access the Application
- **Website**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/
- **API**: http://localhost:8000/api/

## 🔑 API Testing

### JWT Authentication
1. **Login**: `POST /api/auth/jwt/login/`
   ```json
   {
     "username": "admin",
     "password": "admin"
   }
   ```

2. **Use Access Token**: `Authorization: Bearer {access_token}`

### Import Postman Collection
- Import `api/jwt_postman_collection.json` into Thunder Client or Postman

## 📁 Project Structure
```
employee_project/
├── adminapp/          # Admin functionality
├── api/              # REST API endpoints
├── employee_app/     # Employee views
├── templates/        # HTML templates
├── static/          # Static files
├── requirements.txt # Dependencies
└── manage.py        # Django management
```

## 🎯 Key Features
- ✅ JWT Authentication
- ✅ Dynamic Form Creation
- ✅ Employee CRUD Operations
- ✅ REST API with JWT
- ✅ SQLite3 Database
- ✅ Admin Panel

## 📝 Exam Notes
- Database: SQLite3 (db.sqlite3)
- Admin: username=`admin`, password=`admin`
- All APIs tested and working
- Postman collection included
