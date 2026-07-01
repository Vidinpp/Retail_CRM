import os
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
from database import get_connection

app = Flask(__name__)

# this secret key help to keep secure 
app.secret_key = "super_secret_key_123"

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_connection()
        cursor = conn.cursor()
        try:
            #saving new user username and pass
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
            conn.commit()
            return redirect(url_for('login'))
        except Exception as e:
            return f"Username already exists or Error: {e}"
        finally:
            cursor.close()
            conn.close()
    return render_template('signup.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            # this help to rem logging details
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('profile'))
        else:
            return "Invalid username or password! Go back and try again."
            
    return render_template('login.html')


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    username = session['username']
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    if request.method == 'POST':
        full_name = request.form['full_name']
        address = request.form['address']
        education = request.form['education']
        
        # this help to handle mobile upload
        photo_file = request.files.get('photo')
        filename = None
        if photo_file and photo_file.filename != '':
            filename = secure_filename(photo_file.filename)
            photo_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
        cursor.execute("SELECT * FROM profile WHERE user_id = %s", (user_id,))
        existing_profile = cursor.fetchone()
        
        if existing_profile:
            
            if filename:
                cursor.execute("UPDATE profile SET full_name=%s, address=%s, education=%s, photo=%s WHERE user_id=%s",
                               (full_name, address, education, filename, user_id))
            else:
                cursor.execute("UPDATE profile SET full_name=%s, address=%s, education=%s WHERE user_id=%s",
                               (full_name, address, education, user_id))
        else:
            cursor.execute("INSERT INTO profile (user_id, full_name, address, education, photo) VALUES (%s, %s, %s, %s, %s)",
                           (user_id, full_name, address, education, filename))
        conn.commit()
        return redirect(url_for('profile'))
    cursor.execute("SELECT * FROM profile WHERE user_id = %s", (user_id,))
    user_profile = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('profile.html', username=username, profile=user_profile)

@app.route('/logout')
def logout():
    session.clear() # 
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)