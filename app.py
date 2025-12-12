"""
Flask Cookie-Based Authentication Application

This module implements a simple web application with cookie-based user authentication.
It demonstrates basic login/logout functionality using HTTP cookies to maintain user sessions.

SECURITY WARNING: This implementation is for demonstration purposes only and should NOT
be used in production without significant security improvements:
    - Passwords are stored in plaintext (use password hashing instead)
    - Cookies lack security flags (HttpOnly, Secure, SameSite)
    - No CSRF protection
    - User email stored in cookie can be tampered with
    - No session expiration
    - Hardcoded secret key

For production use, consider using Flask-Login or Flask-Security extensions.

Attributes:
    app (Flask): The Flask application instance
    users (dict): In-memory user database mapping email addresses to passwords
    HTML_TEMPLATE (str): Jinja2 template string for rendering pages

Routes:
    / (GET): Landing page
    /login (GET, POST): User authentication
    /dashboard (GET): Protected user dashboard
    /logout (GET): Session termination

Example:
    Run the application:
        $ python app.py

    Access in browser:
        http://localhost:5000

    Login credentials:
        Email: teste@teste.com
        Password: senha123
"""

from flask import Flask, request, redirect, url_for, make_response, flash, render_template_string

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # WARNING: Use environment variable in production

# In-memory user database (use proper database in production)
users = {
    'teste@teste.com': 'senha123'  # WARNING: Never store plaintext passwords
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% if user %}Dashboard{% else %}Login{% endif %}</title>
</head>
<body>
    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        <ul>
        {% for category, message in messages %}
          <li class="{{ category }}">{{ message }}</li>
        {% endfor %}
        </ul>
      {% endif %}
    {% endwith %}

    {% if user %}
        <h1>Bem-vindo, {{ user }}!</h1>
        <a href="/logout">Logout</a>
    {% else %}
        <h1>Login</h1>
        <form method="POST" action="/login">
            <label for="email">Email:</label>
            <input type="email" name="email" required>
            <br>
            <label for="password">Senha:</label>
            <input type="password" name="password" required>
            <br>
            <button type="submit">Entrar</button>
        </form>
    {% endif %}
</body>
</html>
'''

# Rota para login
@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handle user authentication via login form.

    This route serves the login page on GET requests and processes login
    credentials on POST requests. On successful authentication, it sets a
    cookie with the user's email address to maintain the session.

    Methods:
        GET: Display the login form (or welcome message if already logged in)
        POST: Process login credentials and authenticate user

    Form Parameters (POST):
        email (str): User's email address (required)
        password (str): User's password (required)

    Returns:
        For GET requests:
            Flask Response: Rendered HTML template with login form or welcome message

        For POST requests (success):
            Flask Response: Rendered HTML with welcome message and Set-Cookie header
            Cookies: user_email=<email_address>
            Flash message: "Login bem-sucedido!" (success)

        For POST requests (failure):
            Flask Response: Rendered HTML with login form and error message
            Flash message: "Credenciais inválidas. Tente novamente." (danger)

    Cookie Details:
        Name: user_email
        Value: Authenticated user's email address
        Security: WARNING - Missing HttpOnly, Secure, and SameSite flags

    Security Considerations:
        - Email is stored in cookie without encryption or signing
        - Vulnerable to cookie tampering
        - No rate limiting (vulnerable to brute force attacks)
        - No CSRF protection
        - Passwords compared in plaintext

    Example:
        GET request:
            >>> response = client.get('/login')
            >>> response.status_code
            200

        POST request (valid credentials):
            >>> response = client.post('/login', data={
            ...     'email': 'teste@teste.com',
            ...     'password': 'senha123'
            ... })
            >>> 'user_email' in response.headers.get('Set-Cookie', '')
            True

    See Also:
        - dashboard(): Protected route requiring authentication
        - logout(): Cookie removal and session termination
    """
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Verificar se o usuário existe e a senha está correta
        if email in users and users[email] == password:
            # Criar um cookie com o email do usuário
            resp = make_response(render_template_string(HTML_TEMPLATE, user=email))
            resp.set_cookie('user_email', email)  # Armazena o email no cookie
            flash('Login bem-sucedido!', 'success')
            return resp
        else:
            flash('Credenciais inválidas. Tente novamente.', 'danger')

    user_email = request.cookies.get('user_email')
    return render_template_string(HTML_TEMPLATE, user=user_email)

# Rota protegida (dashboard)
@app.route('/dashboard')
def dashboard():
    """
    Display protected user dashboard (authentication required).

    This is a protected route that requires a valid authentication cookie.
    It checks for the presence of the 'user_email' cookie and validates
    that the email exists in the users database. Unauthenticated users
    are redirected to the login page.

    Methods:
        GET: Display dashboard if authenticated, otherwise redirect to login

    Cookie Requirements:
        user_email (str): Must contain a valid registered user's email address

    Returns:
        For authenticated users:
            Flask Response: Rendered HTML template with personalized dashboard

        For unauthenticated users:
            Flask Response: HTTP 302 redirect to /login

    Authentication Logic:
        1. Retrieve 'user_email' cookie from request
        2. Check if cookie exists and is not None/empty
        3. Validate email exists in users database
        4. Grant access if both conditions are met
        5. Redirect to login otherwise

    Security Considerations:
        - Cookie value can be tampered with by client
        - No cryptographic signature verification
        - No session expiration checking
        - Vulnerable to session fixation attacks

    Example:
        Authenticated access:
            >>> response = client.get('/dashboard',
            ...     headers={'Cookie': 'user_email=teste@teste.com'})
            >>> response.status_code
            200

        Unauthenticated access:
            >>> response = client.get('/dashboard')
            >>> response.status_code
            302
            >>> response.location
            '/login'

    See Also:
        - login(): Route to authenticate and obtain session cookie
        - logout(): Route to end session
    """
    user_email = request.cookies.get('user_email')  # Recupera o cookie

    if user_email and user_email in users:
        return render_template_string(HTML_TEMPLATE, user=user_email)
    return redirect(url_for('login'))

# Rota para logout
@app.route('/logout')
def logout():
    """
    Terminate user session and remove authentication cookie.

    This route logs out the current user by deleting the 'user_email' cookie
    and redirecting to the login page. The cookie is removed using two methods
    for maximum compatibility: setting expiration to epoch 0 and using delete_cookie().

    Methods:
        GET: Terminate session and redirect to login

    Cookie Modifications:
        user_email: Set to empty string with expiration date in the past (deleted)

    Returns:
        Flask Response: HTTP 302 redirect to /login
        Set-Cookie: user_email=; expires=Thu, 01 Jan 1970 00:00:00 GMT
        Flash message: "Logout realizado com sucesso." (success)

    Side Effects:
        1. Removes 'user_email' cookie from client
        2. Adds success flash message to session
        3. Redirects browser to login page

    Logout Process:
        1. Create response object with redirect to login
        2. Set cookie expiration to epoch 0 (January 1, 1970)
        3. Call delete_cookie() for redundancy
        4. Add flash message confirming logout
        5. Return response to client

    Implementation Notes:
        - Uses both set_cookie(expires=0) and delete_cookie() for compatibility
        - Does not verify if user was actually logged in before logout
        - Flash message persists until displayed (survives redirect)

    Example:
        >>> response = client.get('/logout',
        ...     headers={'Cookie': 'user_email=teste@teste.com'})
        >>> response.status_code
        302
        >>> response.location
        '/login'
        >>> 'user_email=;' in response.headers.get('Set-Cookie', '')
        True

    Browser Behavior:
        After calling this route, the browser will:
        1. Delete the user_email cookie
        2. Navigate to /login
        3. Display success message "Logout realizado com sucesso."

    See Also:
        - login(): Route to re-authenticate after logout
        - dashboard(): Protected route that requires authentication
    """
    resp = make_response(redirect(url_for('login')))
    resp.set_cookie('user_email', '', expires=0)  # Remove o cookie definindo a expiração
    resp.delete_cookie('user_email')
    flash('Logout realizado com sucesso.', 'success')
    return resp

# Rota inicial
@app.route('/')
def index():
    """
    Display application landing page.

    This is the root route that serves as the application's entry point.
    It displays different content based on the user's authentication status:
    - For authenticated users: Shows a personalized welcome message with logout link
    - For unauthenticated users: Displays the login form

    Methods:
        GET: Display landing page with dynamic content based on authentication

    Cookie Usage:
        user_email (optional): If present, personalizes the welcome message

    Returns:
        Flask Response: Rendered HTML template
            - Content varies based on authentication status
            - Status code: 200 OK
            - Content-Type: text/html

    Template Variables:
        user (str or None): Email address from cookie, or None if not authenticated

    Behavior:
        1. Check for 'user_email' cookie in request
        2. Pass cookie value to template as 'user' variable
        3. Template conditionally renders login form or welcome message
        4. Return rendered HTML to client

    Authentication Status Detection:
        - Cookie present → User is considered authenticated
        - Cookie absent → User is considered unauthenticated
        - Note: Does not validate if email exists in database

    Example:
        Unauthenticated user:
            >>> response = client.get('/')
            >>> b'<h1>Login</h1>' in response.data
            True

        Authenticated user:
            >>> response = client.get('/',
            ...     headers={'Cookie': 'user_email=teste@teste.com'})
            >>> b'Bem-vindo, teste@teste.com!' in response.data
            True

    User Experience:
        - First-time visitors see the login form immediately
        - Returning users with valid cookies see their dashboard
        - Provides seamless entry point to the application

    See Also:
        - login(): Route for authentication
        - dashboard(): Protected route with additional validation
    """
    user_email = request.cookies.get('user_email')
    return render_template_string(HTML_TEMPLATE, user=user_email)

if __name__ == '__main__':
    app.run(debug=True)
