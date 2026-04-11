from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from database import init_db, get_db
import sqlite3
from config import Config
import shutil
import re
from flask_mail import Mail, Message
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

# Initialize Flask-Mail
mail = Mail(app)

# Initialize database
init_db(app)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def sanitize_folder_name(name):
    """Convert location name to safe folder name"""
    safe_name = re.sub(r'[^\w\s-]', '', name)
    safe_name = re.sub(r'[-\s]+', '_', safe_name)
    return safe_name.strip('_')

def send_welcome_email_to_user(username, user_email):
    """Send welcome email to user when they log in"""
    try:
        msg = Message(
            subject='Welcome to Campus 360° Navigator!',
            recipients=[user_email],  # Send to USER's email
            sender=app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.body = f"""
Hello {username},

Welcome to Campus 360° Navigator!

You have successfully logged into your account.

Need Help?
If you need more information, please contact this number: {app.config['SUPPORT_CONTACT_NUMBER']}.

Thank you for using Campus Navigator!

Best regards,
Campus Navigator Team
        """
        
        msg.html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f4f4f4;
            margin: 0;
            padding: 0;
        }}
        .email-container {{
            max-width: 600px;
            margin: 20px auto;
            background-color: #ffffff;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .content {{
            padding: 30px;
        }}
        .welcome-message {{
            background-color: #f8f9fa;
            padding: 20px;
            border-left: 4px solid #667eea;
            margin: 20px 0;
            border-radius: 5px;
        }}
        .contact-box {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            padding: 25px;
            margin: 25px 0;
            border-radius: 8px;
            text-align: center;
        }}
        .contact-box h2 {{
            margin: 0 0 15px 0;
            font-size: 20px;
        }}
        .contact-number {{
            font-size: 24px;
            font-weight: bold;
            letter-spacing: 2px;
            background-color: rgba(255,255,255,0.2);
            padding: 15px;
            border-radius: 5px;
            margin-top: 10px;
        }}
        .footer {{
            background-color: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        .icon {{
            font-size: 40px;
            margin-bottom: 10px;
        }}
    </style>
</head>
<body>
    <div class="email-container">
        <div class="header">
            <div class="icon">🎓</div>
            <h1>Campus 360° Navigator</h1>
        </div>
        
        <div class="content">
            <h2>Hello {username}! 👋</h2>
            
            <div class="welcome-message">
                <p><strong>Welcome back!</strong></p>
                <p>You have successfully logged into your Campus Navigator account.</p>
                <p>Explore campus locations, take virtual tours, and navigate with ease!</p>
            </div>
            
            <div class="contact-box">
                <h2>📞 Need Help?</h2>
                <p style="margin: 10px 0;">If you need more information, please contact this number:</p>
                <div class="contact-number">{app.config['SUPPORT_CONTACT_NUMBER']}</div>
            </div>
            
            <p style="margin-top: 30px;">Thank you for using Campus Navigator!</p>
            <p><strong>Best regards,</strong><br>Campus Navigator Team</p>
        </div>
        
        <div class="footer">
            <p>This is an automated message from Campus 360° Navigator.</p>
            <p>Login Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>
        """
        
        mail.send(msg)
        print(f"✅ Welcome email sent to user: {user_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email to user: {str(e)}")
        return False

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
            
            # Send welcome email to USER (not admin) when they login
            if not user['is_admin']:  # Only send to regular users
                email_sent = send_welcome_email_to_user(user['username'], user['email'])
                if email_sent:
                    flash('Login successful! Check your email for contact information.', 'success')
                else:
                    flash('Login successful! (Email notification failed)', 'warning')
            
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
    
    try:
        data = request.form
        image_path = ''
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                location_name = sanitize_folder_name(data['name'])
                upload_path = os.path.join('static', 'images', 'locations', location_name)
                os.makedirs(upload_path, exist_ok=True)
                file_path = os.path.join(upload_path, filename)
                file.save(file_path)
                image_path = f'images/locations/{location_name}/{filename}'
        
        db = get_db()
        db.execute(
            'INSERT INTO locations (name, description, image_path) VALUES (?, ?, ?)',
            (data['name'], data.get('description', ''), image_path)
        )
        db.commit()
        
        return jsonify({'message': 'Location added successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/locations/<int:location_id>', methods=['PUT'])
def update_location(location_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.form
        db = get_db()
        current = db.execute('SELECT * FROM locations WHERE id = ?', (location_id,)).fetchone()
        if not current:
            return jsonify({'error': 'Location not found'}), 404
        
        image_path = current['image_path']
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                location_name = sanitize_folder_name(data['name'])
                upload_path = os.path.join('static', 'images', 'locations', location_name)
                os.makedirs(upload_path, exist_ok=True)
                file_path = os.path.join(upload_path, filename)
                file.save(file_path)
                image_path = f'images/locations/{location_name}/{filename}'
        
        db.execute(
            'UPDATE locations SET name = ?, description = ?, image_path = ? WHERE id = ?',
            (data['name'], data.get('description', ''), image_path, location_id)
        )
        db.commit()
        
        return jsonify({'message': 'Location updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/locations/<int:location_id>', methods=['DELETE'])
def delete_location(location_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_db()
        db.execute('DELETE FROM locations WHERE id = ?', (location_id,))
        db.commit()
        return jsonify({'message': 'Location deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/steps')
def get_steps():
    db = get_db()
    steps = db.execute('''
        SELECT s.*, l1.name as from_name, l2.name as to_name
        FROM steps s
        LEFT JOIN locations l1 ON s.from_location_id = l1.id
        LEFT JOIN locations l2 ON s.to_location_id = l2.id
        ORDER BY s.created_at DESC
    ''').fetchall()
    return jsonify([dict(step) for step in steps])

@app.route('/api/steps', methods=['POST'])
def add_step():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            data = request.form
            from_id = data['from_location_id']
            to_id = data['to_location_id']
            
            step_folder = f"{from_id}-{to_id}"
            upload_path = os.path.join('static', 'images', 'steps', step_folder)
            os.makedirs(upload_path, exist_ok=True)
            
            filepath = os.path.join(upload_path, filename)
            file.save(filepath)
            
            db = get_db()
            db.execute(
                'INSERT INTO steps (from_location_id, to_location_id, image_path, description, step_order) VALUES (?, ?, ?, ?, ?)',
                (from_id, to_id, f'images/steps/{step_folder}/{filename}',
                 data.get('description', ''), data.get('step_order', 0))
            )
            db.commit()
            
            return jsonify({'message': f'Step added successfully in folder: {step_folder}'})
        
        return jsonify({'error': 'Invalid file type'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/steps/<int:step_id>', methods=['PUT'])
def update_step(step_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.form
        db = get_db()
        current = db.execute('SELECT * FROM steps WHERE id = ?', (step_id,)).fetchone()
        if not current:
            return jsonify({'error': 'Step not found'}), 404
        
        image_path = current['image_path']
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                from_id = data['from_location_id']
                to_id = data['to_location_id']
                
                step_folder = f"{from_id}-{to_id}"
                upload_path = os.path.join('static', 'images', 'steps', step_folder)
                os.makedirs(upload_path, exist_ok=True)
                
                filepath = os.path.join(upload_path, filename)
                file.save(filepath)
                image_path = f'images/steps/{step_folder}/{filename}'
        
        db.execute(
            'UPDATE steps SET from_location_id = ?, to_location_id = ?, image_path = ?, description = ?, step_order = ? WHERE id = ?',
            (data['from_location_id'], data['to_location_id'], image_path,
             data.get('description', ''), data.get('step_order', 0), step_id)
        )
        db.commit()
        
        return jsonify({'message': 'Step updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/steps/<int:step_id>', methods=['DELETE'])
def delete_step(step_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_db()
        db.execute('DELETE FROM steps WHERE id = ?', (step_id,))
        db.commit()
        return jsonify({'message': 'Step deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/explore-images')
def get_explore_images():
    db = get_db()
    explore_images = db.execute('''
        SELECT e.*, l.name as location_name
        FROM explore_images e
        LEFT JOIN locations l ON e.location_id = l.id
        ORDER BY e.created_at DESC
    ''').fetchall()
    return jsonify([dict(img) for img in explore_images])

@app.route('/api/explore-images', methods=['POST'])
def add_explore_image():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            data = request.form
            location_id = data['location_id']
            
            db = get_db()
            location = db.execute('SELECT name FROM locations WHERE id = ?', (location_id,)).fetchone()
            if not location:
                return jsonify({'error': 'Location not found'}), 404
            
            location_folder = sanitize_folder_name(location['name'])
            upload_path = os.path.join('static', 'images', 'explore', location_folder)
            os.makedirs(upload_path, exist_ok=True)
            
            filepath = os.path.join(upload_path, filename)
            file.save(filepath)
            
            db.execute(
                'INSERT INTO explore_images (location_id, image_path, name, description) VALUES (?, ?, ?, ?)',
                (location_id, f'images/explore/{location_folder}/{filename}', data['name'], data.get('description', ''))
            )
            db.commit()
            
            return jsonify({'message': f'Explore image added successfully in folder: {location_folder}'})
        
        return jsonify({'error': 'Invalid file type'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/explore-images/<int:image_id>', methods=['PUT'])
def update_explore_image(image_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.form
        db = get_db()
        current = db.execute('SELECT * FROM explore_images WHERE id = ?', (image_id,)).fetchone()
        if not current:
            return jsonify({'error': 'Explore image not found'}), 404
        
        image_path = current['image_path']
        
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                location_id = data['location_id']
                
                location = db.execute('SELECT name FROM locations WHERE id = ?', (location_id,)).fetchone()
                if not location:
                    return jsonify({'error': 'Location not found'}), 404
                
                location_folder = sanitize_folder_name(location['name'])
                upload_path = os.path.join('static', 'images', 'explore', location_folder)
                os.makedirs(upload_path, exist_ok=True)
                
                filepath = os.path.join(upload_path, filename)
                file.save(filepath)
                image_path = f'images/explore/{location_folder}/{filename}'
        
        db.execute(
            'UPDATE explore_images SET location_id = ?, image_path = ?, name = ?, description = ? WHERE id = ?',
            (data['location_id'], image_path, data['name'], data.get('description', ''), image_id)
        )
        db.commit()
        
        return jsonify({'message': 'Explore image updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/explore-images/<int:image_id>', methods=['DELETE'])
def delete_explore_image(image_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_db()
        db.execute('DELETE FROM explore_images WHERE id = ?', (image_id,))
        db.commit()
        return jsonify({'message': 'Explore image deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/connections')
def get_connections():
    db = get_db()
    connections = db.execute('''
        SELECT c.*, l1.name as from_name, l2.name as to_name
        FROM connections c
        LEFT JOIN locations l1 ON c.from_location_id = l1.id
        LEFT JOIN locations l2 ON c.to_location_id = l2.id
        ORDER BY c.created_at DESC
    ''').fetchall()
    return jsonify([dict(conn) for conn in connections])

@app.route('/api/connections', methods=['POST'])
def add_connection():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.json
        db = get_db()
        db.execute(
            'INSERT INTO connections (from_location_id, to_location_id, distance) VALUES (?, ?, ?)',
            (data['from_location_id'], data['to_location_id'], data.get('distance', 1))
        )
        db.commit()
        return jsonify({'message': 'Connection added successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/connections/<int:connection_id>', methods=['PUT'])
def update_connection(connection_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.json
        db = get_db()
        db.execute(
            'UPDATE connections SET from_location_id = ?, to_location_id = ?, distance = ? WHERE id = ?',
            (data['from_location_id'], data['to_location_id'], data.get('distance', 1), connection_id)
        )
        db.commit()
        return jsonify({'message': 'Connection updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/connections/<int:connection_id>', methods=['DELETE'])
def delete_connection(connection_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_db()
        db.execute('DELETE FROM connections WHERE id = ?', (connection_id,))
        db.commit()
        return jsonify({'message': 'Connection deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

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
    os.makedirs('static/images/locations', exist_ok=True)
    os.makedirs('static/images/steps', exist_ok=True)
    os.makedirs('static/images/explore', exist_ok=True)
    
    print("🚀 Starting Campus 360° Navigator...")
    print("📧 Admin Login: admin@gmail.com / admin123")
    print("🌐 Access URLs:")
    print("   → http://localhost:5000")
    print("   → http://192.168.2.193:5000")
    print("   → http://192.168.0.1:5000")
    print("🔓 Running in HTTP mode - No SSL warnings!")
    print("\n📁 Image Upload Locations (Dynamic Folders):")
    print("   → Locations: static/images/locations/{location_name}/")
    print("   → Steps: static/images/steps/{from_id}-{to_id}/")
    print("   → Explore: static/images/explore/{location_name}/")
    print("📧 Email notifications enabled - Users receive welcome email on login")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
