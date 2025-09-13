# Employee Management System

A modern Django-based Employee Management System with JWT authentication and dynamic form creation.

## 🚀 Features

- **JWT Authentication** - Secure login with access and refresh tokens
- **Dynamic Form Creation** - Create custom forms with various field types
- **Employee CRUD** - Complete employee management operations
- **REST API** - Full API with JWT authentication
- **Modern UI** - Clean and responsive design
- **SQLite Database** - No external database dependencies

## 🔧 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Migrations
```bash
python manage.py migrate
```

### 3. Start Server
```bash
python manage.py runserver
```

### 4. Access Application
- **Website**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/
- **API**: http://localhost:8000/api/

## 🔑 Login Credentials

- **Username**: `admin`
- **Password**: `admin`

## 📱 API Testing

### JWT Login
```bash
POST /api/auth/jwt/login/
{
  "username": "admin",
  "password": "admin"
}
```

### Use Access Token
```bash
Authorization: Bearer {access_token}
```

### Import Postman Collection
Import `api/jwt_postman_collection.json` into Thunder Client or Postman.

## 🎯 API Endpoints

### Authentication
- `POST /api/auth/jwt/login/` - Login and get JWT tokens
- `POST /api/auth/jwt/refresh/` - Refresh access token
- `POST /api/auth/jwt/verify/` - Verify token
- `GET /api/auth/jwt/profile/` - Get user profile

### Forms
- `GET /api/forms/` - List all forms
- `POST /api/forms/` - Create new form
- `GET /api/forms/{id}/` - Get form details
- `PUT /api/forms/{id}/` - Update form
- `DELETE /api/forms/{id}/` - Delete form

### Employees
- `GET /api/employees/` - List all employees
- `POST /api/employees/` - Create new employee
- `GET /api/employees/{id}/` - Get employee details
- `PUT /api/employees/{id}/` - Update employee
- `DELETE /api/employees/{id}/` - Delete employee

### Dashboard
- `GET /api/dashboard/stats/` - Get system statistics

## 🛠️ Technology Stack

- **Backend**: Django 4.2, Django REST Framework
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: SQLite3
- **Frontend**: Bootstrap 5, Font Awesome
- **API Testing**: Thunder Client, Postman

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

## 🎓 Exam Notes

- Clean, modern login page with demo credentials
- JWT authentication fully implemented
- All CRUD operations working
- Postman collection included
- No unwanted navigation paths
- SQLite3 database (no external dependencies)
