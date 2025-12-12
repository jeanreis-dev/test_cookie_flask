# Flask Cookie Authentication Demo

A demonstration Flask web application showcasing cookie-based user authentication. This project illustrates the fundamentals of session management using HTTP cookies, login/logout functionality, and route protection.

⚠️ **SECURITY WARNING**: This is a demonstration project for educational purposes. Do NOT use in production without implementing proper security measures.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Security Considerations](#security-considerations)
- [Available Applications](#available-applications)
- [Contributing](#contributing)
- [License](#license)

## Features

- 🔐 Cookie-based authentication
- 🔒 Protected routes with authentication checks
- 💬 Flash messaging for user feedback
- 🎨 Embedded HTML templates
- 🔄 Login/logout functionality
- 📱 Responsive HTML interface

## Project Structure

```
test_cookie_flask/
├── app.py                    # Main cookie-based authentication app (fully documented)
├── app2.py                   # Flask-Login implementation example
├── app3.py                   # Alternative cookie-based implementation
├── templates/
│   └── login.html           # Login template for app2.py
├── API_DOCUMENTATION.md      # Comprehensive API documentation
├── README.md                 # This file
└── .gitignore
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd test_cookie_flask
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**

   On Linux/macOS:
   ```bash
   source venv/bin/activate
   ```

   On Windows:
   ```bash
   venv\Scripts\activate
   ```

4. **Install required packages**
   ```bash
   pip install Flask Flask-Login
   ```

   Or using requirements file (if available):
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Application

1. **Start the Flask development server**
   ```bash
   python app.py
   ```

2. **Access the application**

   Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

3. **Login credentials**
   ```
   Email: teste@teste.com
   Password: senha123
   ```

### Available Routes

| Route        | Method    | Description                          | Authentication |
|-------------|-----------|--------------------------------------|----------------|
| `/`         | GET       | Landing page                         | No             |
| `/login`    | GET, POST | Login form and authentication        | No             |
| `/dashboard`| GET       | Protected user dashboard             | Yes            |
| `/logout`   | GET       | Logout and session termination       | No             |

### Using Different Implementations

- **app.py**: Cookie-based authentication (default, fully documented)
  ```bash
  python app.py
  ```

- **app2.py**: Flask-Login implementation
  ```bash
  python app2.py
  ```

- **app3.py**: Alternative cookie-based approach
  ```bash
  python app3.py
  ```

## API Documentation

For comprehensive API documentation including:
- Detailed endpoint specifications
- Request/response formats
- Authentication flow diagrams
- Code examples
- Security considerations
- Testing guidelines

Please refer to **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)**

### Quick Example: cURL

```bash
# Login
curl -X POST http://localhost:5000/login \
  -d "email=teste@teste.com" \
  -d "password=senha123" \
  -c cookies.txt

# Access protected dashboard
curl http://localhost:5000/dashboard -b cookies.txt

# Logout
curl http://localhost:5000/logout -b cookies.txt -L
```

## Security Considerations

This application contains several **intentional security vulnerabilities** for educational purposes:

### Current Issues

1. ❌ **Plaintext Passwords**: Passwords stored without hashing
2. ❌ **Insecure Cookies**: Missing HttpOnly, Secure, and SameSite flags
3. ❌ **No CSRF Protection**: Vulnerable to cross-site request forgery
4. ❌ **Cookie Tampering**: User email stored in unencrypted, unsigned cookie
5. ❌ **No Session Expiration**: Cookies persist indefinitely
6. ❌ **Hardcoded Secrets**: Secret key embedded in source code
7. ❌ **Debug Mode**: Running with debug=True exposes sensitive information
8. ❌ **No Rate Limiting**: Vulnerable to brute force attacks

### For Production Use

To make this production-ready, implement:

✅ **Password Hashing**
```python
from werkzeug.security import generate_password_hash, check_password_hash

# Store hashed passwords
users = {
    'teste@teste.com': generate_password_hash('senha123')
}

# Verify during login
if check_password_hash(users[email], password):
    # Login success
```

✅ **Secure Cookies**
```python
resp.set_cookie('user_email', email,
                httponly=True,
                secure=True,
                samesite='Lax',
                max_age=3600)
```

✅ **Use Flask-Login** (see app2.py for example)

✅ **Environment Variables**
```python
import os
app.secret_key = os.environ.get('SECRET_KEY')
```

✅ **HTTPS Only** in production

✅ **CSRF Protection** using Flask-WTF

✅ **Rate Limiting** using Flask-Limiter

## Available Applications

### app.py (Primary - Fully Documented)
- Cookie-based authentication
- Comprehensive docstrings
- Inline comments
- Security warnings
- Best for learning

### app2.py (Flask-Login Example)
- Uses Flask-Login extension
- Proper session management
- UserMixin implementation
- More production-ready approach

### app3.py (Alternative Implementation)
- Similar to app.py
- Slight variations in implementation
- Good for comparison

## Code Documentation

The `app.py` file includes comprehensive documentation:

- **Module-level docstring**: Overview of the application
- **Function docstrings**: Detailed documentation for each route
- **Security warnings**: Highlighted throughout the code
- **Usage examples**: Embedded in docstrings
- **Type hints**: Clear parameter and return types

To view documentation:
```python
python -c "import app; help(app.login)"
```

## Testing

### Manual Testing

1. Visit http://localhost:5000
2. Try logging in with incorrect credentials
3. Log in with valid credentials (teste@teste.com / senha123)
4. Access the dashboard
5. Log out
6. Try accessing the dashboard after logout (should redirect)

### Automated Testing

Example test script:
```python
import pytest
from app import app

def test_login_page():
    client = app.test_client()
    response = client.get('/login')
    assert response.status_code == 200

def test_authentication():
    client = app.test_client()
    response = client.post('/login', data={
        'email': 'teste@teste.com',
        'password': 'senha123'
    })
    assert b'user_email' in response.headers.get('Set-Cookie', b'')
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Areas for Improvement

- Add password hashing
- Implement CSRF protection
- Add database integration
- Improve error handling
- Add input validation
- Implement rate limiting
- Add comprehensive test suite
- Support for user registration
- Password reset functionality

## License

[Specify your license here]

## Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Flask-Login Documentation](https://flask-login.readthedocs.io/)
- [OWASP Security Guidelines](https://owasp.org/)
- [HTTP Cookie Security](https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies)

## Support

For issues or questions, please open an issue in the GitHub repository.

---

**Last Updated**: December 12, 2025
