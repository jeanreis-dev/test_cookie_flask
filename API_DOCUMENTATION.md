# Flask Cookie Authentication API Documentation

## Overview

This API provides a simple cookie-based authentication system for a Flask web application. It demonstrates user login, session management via HTTP cookies, and logout functionality.

**Base URL:** `http://localhost:5000` (default Flask development server)

**Authentication Method:** Cookie-based authentication using the `user_email` cookie

---

## Table of Contents

1. [Authentication Flow](#authentication-flow)
2. [API Endpoints](#api-endpoints)
3. [Data Models](#data-models)
4. [Security Considerations](#security-considerations)
5. [Error Handling](#error-handling)
6. [Examples](#examples)

---

## Authentication Flow

This application uses a cookie-based authentication mechanism:

1. **Login:** User submits credentials via POST to `/login`
2. **Cookie Creation:** On successful authentication, a `user_email` cookie is set in the response
3. **Session Persistence:** The cookie is sent with subsequent requests to authenticate the user
4. **Protected Routes:** Routes check for the `user_email` cookie to verify authentication
5. **Logout:** The `user_email` cookie is deleted, ending the session

```
┌─────────┐                    ┌─────────┐
│ Client  │                    │  Server │
└────┬────┘                    └────┬────┘
     │                              │
     │  POST /login                 │
     │  (email, password)           │
     ├─────────────────────────────>│
     │                              │
     │  Set-Cookie: user_email=...  │
     │<─────────────────────────────┤
     │                              │
     │  GET /dashboard              │
     │  Cookie: user_email=...      │
     ├─────────────────────────────>│
     │                              │
     │  200 OK (Dashboard page)     │
     │<─────────────────────────────┤
     │                              │
```

---

## API Endpoints

### 1. `GET /`

**Description:** Landing page that displays either the login form (if not authenticated) or a welcome message (if authenticated).

**Authentication Required:** No

**Request Parameters:** None

**Cookies:**
- `user_email` (optional): If present, displays personalized welcome message

**Response:**
- **Status Code:** `200 OK`
- **Content-Type:** `text/html`
- **Body:** HTML page with login form or welcome message

**Example:**
```bash
curl http://localhost:5000/
```

---

### 2. `GET /login`

**Description:** Displays the login form.

**Authentication Required:** No

**Request Parameters:** None

**Cookies:**
- `user_email` (optional): If present and valid, displays welcome message instead of login form

**Response:**
- **Status Code:** `200 OK`
- **Content-Type:** `text/html`
- **Body:** HTML login form

**Example:**
```bash
curl http://localhost:5000/login
```

---

### 3. `POST /login`

**Description:** Authenticates a user and creates a session cookie.

**Authentication Required:** No

**Request Parameters (Form Data):**
| Parameter | Type   | Required | Description           |
|-----------|--------|----------|-----------------------|
| email     | string | Yes      | User's email address  |
| password  | string | Yes      | User's password       |

**Response (Success):**
- **Status Code:** `200 OK`
- **Content-Type:** `text/html`
- **Set-Cookie:** `user_email=<email>`
- **Flash Message:** "Login bem-sucedido!" (category: success)
- **Body:** Dashboard/welcome page

**Response (Failure):**
- **Status Code:** `200 OK`
- **Content-Type:** `text/html`
- **Flash Message:** "Credenciais inválidas. Tente novamente." (category: danger)
- **Body:** Login form with error message

**Example:**
```bash
curl -X POST http://localhost:5000/login \
  -d "email=teste@teste.com" \
  -d "password=senha123" \
  -c cookies.txt
```

**Validation:**
- Email must match a registered user
- Password must match the user's stored password
- Both fields are required

---

### 4. `GET /dashboard`

**Description:** Protected route that displays the user dashboard. Requires authentication.

**Authentication Required:** Yes (via `user_email` cookie)

**Request Parameters:** None

**Cookies:**
- `user_email` (required): Must contain a valid registered user email

**Response (Authenticated):**
- **Status Code:** `200 OK`
- **Content-Type:** `text/html`
- **Body:** Dashboard page with welcome message

**Response (Not Authenticated):**
- **Status Code:** `302 Found`
- **Location:** `/login`
- **Body:** Redirect to login page

**Example:**
```bash
curl http://localhost:5000/dashboard \
  -b "user_email=teste@teste.com"
```

**Authorization:**
- Checks if `user_email` cookie exists
- Validates that the email exists in the users database
- Redirects to login if validation fails

---

### 5. `GET /logout`

**Description:** Logs out the current user by deleting their session cookie.

**Authentication Required:** No (but meaningless without an active session)

**Request Parameters:** None

**Cookies:**
- `user_email` (if present, will be deleted)

**Response:**
- **Status Code:** `302 Found`
- **Location:** `/login`
- **Set-Cookie:** `user_email=; expires=Thu, 01 Jan 1970 00:00:00 GMT`
- **Flash Message:** "Logout realizado com sucesso." (category: success)
- **Body:** Redirect to login page

**Example:**
```bash
curl http://localhost:5000/logout \
  -b cookies.txt \
  -c cookies.txt \
  -L
```

**Side Effects:**
- Removes the `user_email` cookie
- Ends the user's session
- Redirects to login page

---

## Data Models

### User Database

The application uses an in-memory dictionary to store user credentials:

```python
users = {
    'teste@teste.com': 'senha123'
}
```

**Structure:**
- **Key:** User email address (string)
- **Value:** User password (string, plaintext)

**Note:** This is a demonstration implementation. Production applications should:
- Use a proper database (PostgreSQL, MySQL, MongoDB, etc.)
- Hash passwords using bcrypt, argon2, or similar
- Implement proper user models with additional fields
- Never store passwords in plaintext

---

## Security Considerations

### Current Implementation Issues

This application is designed for **demonstration purposes only** and has several security vulnerabilities:

1. **Plaintext Passwords:**
   - Passwords are stored in plaintext
   - **Mitigation:** Use `werkzeug.security.generate_password_hash()` and `check_password_hash()`

2. **Unsecured Cookies:**
   - Cookies lack `HttpOnly`, `Secure`, and `SameSite` flags
   - Vulnerable to XSS and CSRF attacks
   - **Mitigation:** Set cookies with:
     ```python
     resp.set_cookie('user_email', email,
                     httponly=True,
                     secure=True,
                     samesite='Lax')
     ```

3. **No Session Expiration:**
   - Cookies persist indefinitely
   - **Mitigation:** Set `max_age` parameter on cookies

4. **Email in Cookie:**
   - User identification stored in client-side cookie can be tampered with
   - **Mitigation:** Use Flask sessions or JWT tokens with signatures

5. **No CSRF Protection:**
   - Forms lack CSRF tokens
   - **Mitigation:** Use Flask-WTF for form handling

6. **Debug Mode:**
   - Application runs with `debug=True`
   - **Mitigation:** Set `debug=False` in production

7. **Secret Key:**
   - Hardcoded secret key
   - **Mitigation:** Use environment variables and generate strong random keys

### Recommended Security Improvements

For production use, consider:
- Implementing Flask-Login for session management
- Using HTTPS only (enforce with `Secure` cookie flag)
- Adding rate limiting to prevent brute force attacks
- Implementing CSRF protection
- Adding input validation and sanitization
- Using prepared statements if migrating to a database
- Implementing password complexity requirements
- Adding account lockout after failed login attempts
- Logging authentication events for audit trails

---

## Error Handling

### Flash Messages

The application uses Flask's flash messaging system to communicate with users:

**Success Messages (category: 'success'):**
- "Login bem-sucedido!" - Successful login
- "Logout realizado com sucesso." - Successful logout

**Error Messages (category: 'danger'):**
- "Credenciais inválidas. Tente novamente." - Invalid login credentials

### HTTP Status Codes

| Status Code | Description                                      |
|-------------|--------------------------------------------------|
| 200 OK      | Successful request                               |
| 302 Found   | Redirect (used for logout and unauthorized access)|

---

## Examples

### Complete Authentication Flow

#### 1. Access the application
```bash
curl http://localhost:5000/
```

**Response:** Login form (HTML)

#### 2. Submit login credentials
```bash
curl -X POST http://localhost:5000/login \
  -d "email=teste@teste.com" \
  -d "password=senha123" \
  -c cookies.txt \
  -L
```

**Response:** Welcome page with success message

#### 3. Access protected dashboard
```bash
curl http://localhost:5000/dashboard \
  -b cookies.txt
```

**Response:** Dashboard page

#### 4. Logout
```bash
curl http://localhost:5000/logout \
  -b cookies.txt \
  -c cookies.txt \
  -L
```

**Response:** Redirected to login page

#### 5. Try to access dashboard after logout
```bash
curl http://localhost:5000/dashboard \
  -b cookies.txt \
  -L
```

**Response:** Redirected to login page (cookie was deleted)

### Failed Authentication

```bash
curl -X POST http://localhost:5000/login \
  -d "email=invalid@email.com" \
  -d "password=wrongpassword" \
  -c cookies.txt
```

**Response:** Login form with error message "Credenciais inválidas"

---

## Integration with Frontend

### JavaScript Fetch API Example

```javascript
// Login
async function login(email, password) {
  const response = await fetch('/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: `email=${encodeURIComponent(email)}&password=${encodeURIComponent(password)}`,
    credentials: 'include' // Important: include cookies
  });

  return response.text(); // Returns HTML
}

// Check authentication status
async function checkAuth() {
  const response = await fetch('/dashboard', {
    credentials: 'include'
  });

  return response.ok; // true if authenticated
}

// Logout
async function logout() {
  const response = await fetch('/logout', {
    credentials: 'include',
    redirect: 'follow'
  });

  return response.ok;
}
```

### AJAX Form Submission Example

```javascript
document.querySelector('form').addEventListener('submit', async (e) => {
  e.preventDefault();

  const formData = new FormData(e.target);
  const response = await fetch('/login', {
    method: 'POST',
    body: formData,
    credentials: 'include'
  });

  if (response.ok) {
    window.location.href = '/dashboard';
  }
});
```

---

## Testing

### Manual Testing Checklist

- [ ] Can access homepage at `/`
- [ ] Can view login form at `/login`
- [ ] Can login with valid credentials
- [ ] Cannot login with invalid credentials
- [ ] Error message displays for invalid credentials
- [ ] Cookie is set after successful login
- [ ] Can access `/dashboard` when authenticated
- [ ] Cannot access `/dashboard` when not authenticated
- [ ] Can logout successfully
- [ ] Cookie is removed after logout
- [ ] Cannot access `/dashboard` after logout

### Unit Testing Example

```python
import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_login_success(client):
    response = client.post('/login', data={
        'email': 'teste@teste.com',
        'password': 'senha123'
    })
    assert response.status_code == 200
    assert b'user_email' in response.headers.get('Set-Cookie', '')

def test_login_failure(client):
    response = client.post('/login', data={
        'email': 'wrong@email.com',
        'password': 'wrongpass'
    })
    assert b'Credenciais inv' in response.data

def test_dashboard_requires_auth(client):
    response = client.get('/dashboard', follow_redirects=False)
    assert response.status_code == 302
```

---

## Changelog

### Version 1.0 (Current)
- Initial implementation with cookie-based authentication
- Basic login/logout functionality
- Simple in-memory user storage
- Flash message integration

---

## Support & Contributing

For issues, questions, or contributions, please refer to the project repository.

---

## License

[Specify your license here]

---

**Last Updated:** December 12, 2025
