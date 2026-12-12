from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import sqlite3
import os
from datetime import datetime
import uuid
from ai_classifier import GrievanceClassifier

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize AI classifier
classifier = GrievanceClassifier()

def get_db_connection():
    conn = sqlite3.connect('grievance_system.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    # Users table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            department TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Complaints table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            location TEXT,
            image_path TEXT,
            category TEXT NOT NULL,
            department TEXT NOT NULL,
            priority TEXT NOT NULL,
            predicted_resolution_days INTEGER,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Status logs table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS status_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id TEXT NOT NULL,
            old_status TEXT,
            new_status TEXT NOT NULL,
            remarks TEXT,
            changed_by INTEGER,
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (changed_by) REFERENCES users (id)
        )
    ''')
    
    # Create default admin user
    admin_hash = generate_password_hash('admin123')
    conn.execute('''
        INSERT OR IGNORE INTO users (username, email, password_hash, role)
        VALUES (?, ?, ?, ?)
    ''', ('admin', 'admin@grievance.com', admin_hash, 'admin'))
    
    # Create sample officers
    officer_hash = generate_password_hash('officer123')
    departments = ['Water', 'Electricity', 'Road', 'Sanitation', 'Transport', 'Safety']
    for dept in departments:
        conn.execute('''
            INSERT OR IGNORE INTO users (username, email, password_hash, role, department)
            VALUES (?, ?, ?, ?, ?)
        ''', (f'{dept.lower()}_officer', f'{dept.lower()}@grievance.com', officer_hash, 'officer', dept))
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if not username or not email or not password:
            flash('All fields are required')
            return render_template('register.html')
        
        conn = get_db_connection()
        
        # Check if user exists
        existing_user = conn.execute(
            'SELECT id FROM users WHERE username = ? OR email = ?',
            (username, email)
        ).fetchone()
        
        if existing_user:
            flash('Username or email already exists')
            conn.close()
            return render_template('register.html')
        
        # Create new user
        password_hash = generate_password_hash(password)
        conn.execute(
            'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
            (username, email, password_hash)
        )
        conn.commit()
        conn.close()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['department'] = user['department']
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'officer':
                return redirect(url_for('officer_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/submit_complaint', methods=['GET', 'POST'])
def submit_complaint():
    if 'user_id' not in session or session['role'] != 'user':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        text = request.form['text']
        location = request.form['location']
        
        if not text or not location:
            flash('Complaint text and location are required')
            return render_template('submit_complaint.html')
        
        # Handle image upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename:
                filename = secure_filename(file.filename)
                filename = f"{uuid.uuid4()}_{filename}"
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(image_path)
        
        # AI Classification
        classification = classifier.classify_complaint(text)
        
        # Generate unique complaint ID
        complaint_id = f"GRV{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:8].upper()}"
        
        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO complaints (
                complaint_id, user_id, text, location, image_path,
                category, department, priority, predicted_resolution_days
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            complaint_id, session['user_id'], text, location, image_path,
            classification['category'], classification['department'],
            classification['priority'], classification['estimated_days']
        ))
        
        # Log initial status
        conn.execute('''
            INSERT INTO status_logs (complaint_id, new_status, changed_by)
            VALUES (?, ?, ?)
        ''', (complaint_id, 'Pending', session['user_id']))
        
        conn.commit()
        conn.close()
        
        flash(f'Complaint submitted successfully! Your complaint ID is: {complaint_id}')
        return redirect(url_for('user_dashboard'))
    
    return render_template('submit_complaint.html')

@app.route('/user_dashboard')
def user_dashboard():
    if 'user_id' not in session or session['role'] != 'user':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    complaints = conn.execute('''
        SELECT * FROM complaints WHERE user_id = ? ORDER BY created_at DESC
    ''', (session['user_id'],)).fetchall()
    conn.close()
    
    return render_template('user_dashboard.html', complaints=complaints)

@app.route('/officer_dashboard')
def officer_dashboard():
    if 'user_id' not in session or session['role'] != 'officer':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    complaints = conn.execute('''
        SELECT * FROM complaints WHERE department = ? ORDER BY created_at DESC
    ''', (session['department'],)).fetchall()
    conn.close()
    
    return render_template('officer_dashboard.html', complaints=complaints)

@app.route('/update_status/<complaint_id>', methods=['POST'])
def update_status(complaint_id):
    if 'user_id' not in session or session['role'] != 'officer':
        return redirect(url_for('login'))
    
    new_status = request.form['status']
    remarks = request.form.get('remarks', '')
    
    conn = get_db_connection()
    
    # Get current status
    current = conn.execute(
        'SELECT status FROM complaints WHERE complaint_id = ?', (complaint_id,)
    ).fetchone()
    
    if current:
        old_status = current['status']
        
        # Update complaint status
        conn.execute('''
            UPDATE complaints SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE complaint_id = ?
        ''', (new_status, complaint_id))
        
        # Log status change
        conn.execute('''
            INSERT INTO status_logs (complaint_id, old_status, new_status, remarks, changed_by)
            VALUES (?, ?, ?, ?, ?)
        ''', (complaint_id, old_status, new_status, remarks, session['user_id']))
        
        conn.commit()
        flash('Status updated successfully')
    
    conn.close()
    return redirect(url_for('officer_dashboard'))

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Get all complaints
    complaints = conn.execute('''
        SELECT c.*, u.username FROM complaints c
        JOIN users u ON c.user_id = u.id
        ORDER BY c.created_at DESC
    ''').fetchall()
    
    # Get statistics
    stats = {}
    
    # Complaints by department
    dept_stats = conn.execute('''
        SELECT department, COUNT(*) as count FROM complaints GROUP BY department
    ''').fetchall()
    stats['departments'] = dict(dept_stats)
    
    # Status counts
    status_stats = conn.execute('''
        SELECT status, COUNT(*) as count FROM complaints GROUP BY status
    ''').fetchall()
    stats['status'] = dict(status_stats)
    
    # Officers
    officers = conn.execute('''
        SELECT * FROM users WHERE role = 'officer'
    ''').fetchall()
    
    conn.close()
    
    return render_template('admin_dashboard.html', 
                         complaints=complaints, 
                         stats=stats, 
                         officers=officers)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)