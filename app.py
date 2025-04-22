from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Database configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'task_manager'
}

def get_db_connection():
    try:
        return mysql.connector.connect(**db_config)
    except mysql.connector.Error as err:
        flash('Database connection error. Please try again later.')
        return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def init_db():
    conn = get_db_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    try:
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL
            )
        ''')
        
        # Create tasks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                title VARCHAR(100) NOT NULL,
                description TEXT,
                due_date DATE NOT NULL,
                completed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()
    except mysql.connector.Error as err:
        flash('Database initialization error. Please check your database configuration.')
    finally:
        cursor.close()
        conn.close()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('task_manager'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please enter both username and password')
            return redirect(url_for('login'))
        
        conn = get_db_connection()
        if not conn:
            return redirect(url_for('login'))
            
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                return redirect(url_for('task_manager'))
            else:
                flash('Invalid username or password')
        except mysql.connector.Error as err:
            flash('Database error. Please try again later.')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not all([username, email, password, confirm_password]):
            flash('Please fill in all fields')
            return redirect(url_for('signup'))
        
        if password != confirm_password:
            flash('Passwords do not match')
            return redirect(url_for('signup'))
        
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        if not conn:
            return redirect(url_for('signup'))
            
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (username, email, password) VALUES (%s, %s, %s)',
                (username, email, hashed_password)
            )
            conn.commit()
            flash('Account created successfully! Please login.')
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            if err.errno == 1062:  # Duplicate entry error
                flash('Username or email already exists')
            else:
                flash('Database error. Please try again later.')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('signup.html')

@app.route('/task_manager')
@login_required
def task_manager():
    conn = get_db_connection()
    if not conn:
        return redirect(url_for('login'))
        
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            'SELECT * FROM tasks WHERE user_id = %s ORDER BY due_date',
            (session['user_id'],)
        )
        tasks = cursor.fetchall()
    except mysql.connector.Error as err:
        flash('Error fetching tasks. Please try again later.')
        tasks = []
    finally:
        cursor.close()
        conn.close()
    
    return render_template('task_manager.html', username=session['username'], tasks=tasks)

@app.route('/add_task', methods=['POST'])
@login_required
def add_task():
    title = request.form.get('title')
    description = request.form.get('description')
    due_date = request.form.get('due_date')
    
    if not all([title, description, due_date]):
        flash('Please fill in all fields')
        return redirect(url_for('task_manager'))
    
    conn = get_db_connection()
    if not conn:
        return redirect(url_for('task_manager'))
        
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO tasks (user_id, title, description, due_date) VALUES (%s, %s, %s, %s)',
            (session['user_id'], title, description, due_date)
        )
        conn.commit()
        flash('Task added successfully!')
    except mysql.connector.Error as err:
        flash('Error adding task. Please try again later.')
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('task_manager'))

@app.route('/complete_task/<int:task_id>')
@login_required
def complete_task(task_id):
    conn = get_db_connection()
    if not conn:
        return redirect(url_for('task_manager'))
        
    cursor = conn.cursor()
    try:
        cursor.execute(
            'UPDATE tasks SET completed = TRUE WHERE id = %s AND user_id = %s',
            (task_id, session['user_id'])
        )
        conn.commit()
        flash('Task marked as completed!')
    except mysql.connector.Error as err:
        flash('Error completing task. Please try again later.')
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('task_manager'))

@app.route('/delete_task/<int:task_id>')
@login_required
def delete_task(task_id):
    conn = get_db_connection()
    if not conn:
        return redirect(url_for('task_manager'))
        
    cursor = conn.cursor()
    try:
        cursor.execute(
            'DELETE FROM tasks WHERE id = %s AND user_id = %s',
            (task_id, session['user_id'])
        )
        conn.commit()
        flash('Task deleted successfully!')
    except mysql.connector.Error as err:
        flash('Error deleting task. Please try again later.')
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('task_manager'))

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.')
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True) 