from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from database import init_db, get_db
# Remove the specific class imports since we're using raw SQL
import sqlite3
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
init_db(app)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('is_admin'):
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        
        # Check if user exists
        existing_user = db.execute(
            'SELECT id FROM users WHERE email = ?', (email,)
        ).fetchone()
        
        if existing_user:
            flash('Email already registered!', 'error')
            return render_template('register.html')
        
        # Create new user
        hashed_password = generate_password_hash(password)
        db.execute(
            'INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)',
            (username, email, hashed_password, False)
        )
        db.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE email = ?', (email,)
        ).fetchone()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = bool(user['is_admin'])
            
            if user['is_admin']:
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password!', 'error')
    
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if session.get('is_admin'):
        return redirect(url_for('admin_dashboard'))
    
    return render_template('dashboard.html')

@app.route('/tour')
def tour():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('tour.html')

@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    
    db = get_db()
    
    # Get statistics
    users_count = db.execute('SELECT COUNT(*) FROM users WHERE is_admin = 0').fetchone()[0]
    locations_count = db.execute('SELECT COUNT(*) FROM locations').fetchone()[0]
    feedback_count = db.execute('SELECT COUNT(*) FROM feedback').fetchone()[0]
    
    # Get recent feedback
    recent_feedback = db.execute('''
        SELECT f.*, u.username 
        FROM feedback f 
        JOIN users u ON f.user_id = u.id 
        ORDER BY f.created_at DESC 
        LIMIT 5
    ''').fetchall()
    
    return render_template('admin.html', 
                         users_count=users_count,
                         locations_count=locations_count,
                         feedback_count=feedback_count,
                         recent_feedback=recent_feedback)

# API Routes for Admin
@app.route('/api/users')
def get_users():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    db = get_db()
    users = db.execute('SELECT id, username, email, created_at FROM users WHERE is_admin = 0').fetchall()
    return jsonify([dict(user) for user in users])

@app.route('/api/locations')
def get_locations():
    db = get_db()
    locations = db.execute('SELECT * FROM locations ORDER BY name').fetchall()
    return jsonify([dict(loc) for loc in locations])

@app.route('/api/locations', methods=['POST'])
def add_location():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    db = get_db()
    
    db.execute(
        'INSERT INTO locations (name, description, image_path) VALUES (?, ?, ?)',
        (data['name'], data.get('description', ''), data.get('image_path', ''))
    )
    db.commit()
    
    return jsonify({'message': 'Location added successfully'})

@app.route('/api/steps', methods=['POST'])
def add_step():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image file'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'steps', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
        
        data = request.form
        db = get_db()
        
        db.execute(
            'INSERT INTO steps (from_location_id, to_location_id, image_path, description, step_order) VALUES (?, ?, ?, ?, ?)',
            (data['from_location_id'], data['to_location_id'], f'steps/{filename}', data.get('description', ''), data.get('step_order', 0))
        )
        db.commit()
        
        return jsonify({'message': 'Step added successfully'})
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/explore-images', methods=['POST'])
def add_explore_image():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image file'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'explore', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
        
        data = request.form
        db = get_db()
        
        db.execute(
            'INSERT INTO explore_images (location_id, image_path, name, description) VALUES (?, ?, ?, ?)',
            (data['location_id'], f'explore/{filename}', data['name'], data.get('description', ''))
        )
        db.commit()
        
        return jsonify({'message': 'Explore image added successfully'})
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/connections', methods=['POST'])
def add_connection():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    db = get_db()
    
    db.execute(
        'INSERT INTO connections (from_location_id, to_location_id, distance) VALUES (?, ?, ?)',
        (data['from_location_id'], data['to_location_id'], data.get('distance', 1))
    )
    db.commit()
    
    return jsonify({'message': 'Connection added successfully'})

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    db = get_db()
    
    db.execute(
        'INSERT INTO feedback (user_id, tour_rating, comments) VALUES (?, ?, ?)',
        (session['user_id'], data['rating'], data.get('comments', ''))
    )
    db.commit()
    
    return jsonify({'message': 'Feedback submitted successfully'})

@app.route('/api/feedback')
def get_feedback():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    db = get_db()
    feedback = db.execute('''
        SELECT f.*, u.username 
        FROM feedback f 
        JOIN users u ON f.user_id = u.id 
        ORDER BY f.created_at DESC
    ''').fetchall()
    
    return jsonify([dict(fb) for fb in feedback])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Create upload directories if they don't exist
    os.makedirs('static/uploads/locations', exist_ok=True)
    os.makedirs('static/uploads/steps', exist_ok=True)
    os.makedirs('static/uploads/explore', exist_ok=True)
    
    # Create static image directories if they don't exist
    os.makedirs('static/images/locations', exist_ok=True)
    os.makedirs('static/images/steps', exist_ok=True)
    os.makedirs('static/images/explore', exist_ok=True)
    
    print("🚀 Starting Campus 360° Navigator...")
    print("📧 Admin Login: admin@gmail.com / admin123")
    app.run(debug=True, host='0.0.0.0', port=5000)