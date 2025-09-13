# Employee Management System API

This API provides RESTful endpoints for the Employee Management System, including authentication, dynamic form creation, and employee management.

## Base URL
```
http://localhost:8000/api/
```

## Authentication

The API uses Token Authentication. Include the token in the Authorization header:
```
Authorization: Token your_token_here
```

## API Endpoints

### Authentication

#### Login
- **POST** `/api/auth/login/`
- **Body:**
  ```json
  {
    "username": "your_username",
    "password": "your_password"
  }
  ```
- **Response:**
  ```json
  {
    "success": true,
    "message": "Login successful",
    "token": "your_token_here",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@example.com",
      "first_name": "Admin",
      "last_name": "User"
    }
  }
  ```

#### Register
- **POST** `/api/auth/register/`
- **Body:**
  ```json
  {
    "username": "new_user",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "password": "secure_password",
    "password_confirm": "secure_password"
  }
  ```

#### Logout
- **POST** `/api/auth/logout/`
- **Headers:** `Authorization: Token your_token_here`

### Dynamic Forms

#### List/Create Forms
- **GET** `/api/forms/` - List all forms
- **POST** `/api/forms/` - Create a new form
- **Query Parameters:**
  - `search` - Search forms by name or description
  - `is_active` - Filter by active status (true/false)

**Create Form Body:**
```json
{
  "name": "Employee Registration Form",
  "description": "Form for new employee registration",
  "is_active": true,
  "fields": [
    {
      "label": "Full Name",
      "field_type": "text",
      "is_required": true,
      "placeholder": "Enter your full name",
      "order": 1
    },
    {
      "label": "Email",
      "field_type": "email",
      "is_required": true,
      "placeholder": "Enter your email",
      "order": 2
    },
    {
      "label": "Department",
      "field_type": "select",
      "is_required": true,
      "options": ["IT", "HR", "Finance", "Marketing"],
      "order": 3
    }
  ]
}
```

#### Form Detail
- **GET** `/api/forms/{id}/` - Get form details
- **PUT** `/api/forms/{id}/` - Update form
- **DELETE** `/api/forms/{id}/` - Delete form

#### Form Fields
- **GET** `/api/forms/{form_id}/fields/` - List fields for a form
- **POST** `/api/forms/{form_id}/fields/` - Add field to form
- **GET** `/api/forms/{form_id}/fields/{field_id}/` - Get field details
- **PUT** `/api/forms/{form_id}/fields/{field_id}/` - Update field
- **DELETE** `/api/forms/{form_id}/fields/{field_id}/` - Delete field

### Employees

#### List/Create Employees
- **GET** `/api/employees/` - List all employees
- **POST** `/api/employees/` - Create new employee
- **Query Parameters:**
  - `form_id` - Filter by form ID
  - `search` - Search employees

**Create Employee Body:**
```json
{
  "form_id": 1,
  "data": {
    "Full Name": "John Doe",
    "Email": "john.doe@example.com",
    "Department": "IT"
  },
  "is_active": true
}
```

#### Employee Detail
- **GET** `/api/employees/{id}/` - Get employee details
- **PUT** `/api/employees/{id}/` - Update employee
- **DELETE** `/api/employees/{id}/` - Delete employee

### Custom Endpoints

#### Form Fields List
- **GET** `/api/forms/{form_id}/fields-list/` - Get all fields for a form with form details

#### Form Employees
- **GET** `/api/forms/{form_id}/employees/` - Get all employees for a specific form

#### Bulk Create Fields
- **POST** `/api/forms/{form_id}/bulk-fields/`
- **Body:**
```json
{
  "fields": [
    {
      "label": "Field 1",
      "field_type": "text",
      "is_required": true,
      "order": 1
    },
    {
      "label": "Field 2",
      "field_type": "email",
      "is_required": false,
      "order": 2
    }
  ]
}
```

#### Dashboard Stats
- **GET** `/api/dashboard/stats/` - Get system statistics
- **Response:**
```json
{
  "success": true,
  "stats": {
    "total_forms": 5,
    "active_forms": 3,
    "total_employees": 25,
    "total_fields": 15
  }
}
```

## Field Types

Supported field types:
- `text` - Text input
- `number` - Number input
- `email` - Email input
- `date` - Date input
- `password` - Password input
- `textarea` - Text area
- `select` - Dropdown select
- `radio` - Radio buttons
- `checkbox` - Checkboxes

## Error Responses

All error responses follow this format:
```json
{
  "success": false,
  "message": "Error description",
  "errors": {
    "field_name": ["Error message"]
  }
}
```

## Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Internal Server Error

## Example Usage with JavaScript

```javascript
// Login
const loginResponse = await fetch('/api/auth/login/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: 'admin',
    password: 'password'
  })
});

const loginData = await loginResponse.json();
const token = loginData.token;

// Create a form
const formResponse = await fetch('/api/forms/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Token ${token}`
  },
  body: JSON.stringify({
    name: 'Test Form',
    description: 'A test form',
    is_active: true,
    fields: [
      {
        label: 'Name',
        field_type: 'text',
        is_required: true,
        order: 1
      }
    ]
  })
});

// Create an employee
const employeeResponse = await fetch('/api/employees/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Token ${token}`
  },
  body: JSON.stringify({
    form_id: 1,
    data: {
      'Name': 'John Doe'
    },
    is_active: true
  })
});
```

## Testing the API

You can test the API using:
1. **Django REST Framework Browsable API** - Visit `http://localhost:8000/api/` in your browser
2. **Postman** - Import the API endpoints
3. **curl** - Command line testing
4. **JavaScript fetch** - Frontend integration

## Postman Collection

A Postman collection is available for testing all API endpoints. Import the collection to quickly test the API functionality.
