from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
import os

app = Flask(__name__)

UPLOAD_FOLDER = '/var/www/flaskapp/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

DATABASE = '/var/www/flaskapp/users.db'

# Create database
def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        firstname TEXT,
        lastname TEXT,
        email TEXT,
        address TEXT,
        wordcount INTEGER
    )''')

    conn.commit()
    conn.close()

init_db()


@app.route('/')
def home():
    return render_template('register.html')


@app.route('/register', methods=['POST'])
def register():

    username = request.form['username']
    password = request.form['password']
    firstname = request.form['firstname']
    lastname = request.form['lastname']
    email = request.form['email']
    address = request.form['address']

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("INSERT INTO users (username,password,firstname,lastname,email,address,wordcount) VALUES (?,?,?,?,?,?,?)",
              (username,password,firstname,lastname,email,address,0))

    conn.commit()
    conn.close()

    return redirect(url_for('profile', username=username))


@app.route('/profile/<username>')
def profile(username):

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE username=?", (username,))
    user = c.fetchone()

    conn.close()

    return render_template('profile.html', user=user)


@app.route('/login')
def login():
    return render_template('login.html')


@app.route('/relogin', methods=['POST'])
def relogin():

    username = request.form['username']
    password = request.form['password']

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
    user = c.fetchone()

    conn.close()

    if user:
        return redirect(url_for('profile', username=username))
    else:
        return "Invalid login"


@app.route('/upload/<username>', methods=['POST'])
def upload(username):

    file = request.files['file']

    path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)

    file.save(path)

    with open(path, 'r') as f:
        words = f.read().split()
        count = len(words)

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("UPDATE users SET wordcount=? WHERE username=?", (count, username))

    conn.commit()
    conn.close()

    return redirect(url_for('profile', username=username))


@app.route('/download')
def download():
    return send_file("/var/www/flaskapp/uploads/Limerick.txt", as_attachment=True)


if __name__ == "__main__":
    app.run()
