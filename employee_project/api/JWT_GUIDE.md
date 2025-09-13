# 🔐 JWT Authentication Guide

## What is JWT Authentication?

JWT (JSON Web Token) authentication provides:
1. **Access Token** - Short-lived token for API requests (60 minutes)
2. **Refresh Token** - Long-lived token to get new access tokens (7 days)
3. **Token Expiry** - Automatic token expiration for security
4. **Token Rotation** - Refresh tokens are rotated on each use

## 🚀 JWT API Endpoints

### 1. Login (Get Tokens)
**POST** `/api/auth/jwt/login/`

**Request Body:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@gmail.com",
    "first_name": "Admin",
    "last_name": "User",
    "is_staff": true,
    "is_superuser": true
  }
}
```

### 2. Refresh Access Token
**POST** `/api/auth/jwt/refresh/`

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 3. Verify Token
**POST** `/api/auth/jwt/verify/`

**Request Body:**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response:**
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 4. Get User Profile
**GET** `/api/auth/jwt/profile/`

**Headers:**
```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

**Response:**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@gmail.com",
    "first_name": "Admin",
    "last_name": "User",
    "is_staff": true,
    "is_superuser": true
  }
}
```

### 5. Logout
**POST** `/api/auth/jwt/logout/`

**Headers:**
```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

**Response:**
```json
{
  "success": true,
  "message": "Logout successful. Please discard your tokens on the client side."
}
```

## 🛠️ How to Use in Thunder Client

### Step 1: Login and Get Tokens
1. **Method**: POST
2. **URL**: `http://localhost:8000/api/auth/jwt/login/`
3. **Body** (JSON):
   ```json
   {
     "username": "admin",
     "password": "admin123"
   }
   ```
4. **Save the tokens** from the response

### Step 2: Use Access Token for API Requests
1. **Authorization Header**: `Bearer {access_token}`
2. **Example**:
   ```
   Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
   ```

### Step 3: Refresh Token When Expired
1. **Method**: POST
2. **URL**: `http://localhost:8000/api/auth/jwt/refresh/`
3. **Body** (JSON):
   ```json
   {
     "refresh": "your_refresh_token_here"
   }
   ```

## 🔄 Token Lifecycle

1. **Login** → Get access + refresh tokens
2. **API Requests** → Use access token
3. **Token Expires** → Use refresh token to get new access token
4. **Logout** → Discard both tokens (client-side)

## ⚙️ JWT Configuration

- **Access Token Lifetime**: 60 minutes
- **Refresh Token Lifetime**: 7 days
- **Token Rotation**: Enabled (refresh tokens are rotated)
- **Algorithm**: HS256
- **Header Type**: Bearer

## 📝 Important Notes

1. **Store tokens securely** on the client side
2. **Access tokens expire** after 60 minutes
3. **Refresh tokens expire** after 7 days
4. **Refresh tokens rotate** - old ones become invalid
5. **JWT logout** is client-side - just discard the tokens
6. **All API endpoints** now support JWT authentication

## 🆚 JWT vs Legacy Token

| Feature | JWT | Legacy Token |
|---------|-----|--------------|
| **Expiry** | ✅ 60 minutes | ❌ No expiry |
| **Refresh** | ✅ Yes | ❌ No |
| **Rotation** | ✅ Yes | ❌ No |
| **User Info** | ✅ In token | ❌ Separate call |
| **Security** | ✅ Higher | ⚠️ Basic |

## 🎯 Quick Start

1. **Import** `jwt_postman_collection.json` into Thunder Client
2. **Login** using JWT Login endpoint
3. **Use access token** for all other requests
4. **Refresh token** when access token expires
