from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import sqlite3

app = Flask(__name__)
app.secret_key = 'secretkey123'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

#  MODEL 
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    grade = db.Column(db.String(10), nullable=False)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# ROUTE LOGIN 
@app.route('/')
def login_page():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    user = db.session.execute(
        text("SELECT * FROM user WHERE username=:u AND password=:p"),
        {'u': username, 'p': password}
    ).fetchone()

    if user:
        session['user'] = username
        flash("Login berhasil!", "success")
        return redirect(url_for('index'))
    else:
        flash("Username atau password salah!", "danger")
        return redirect(url_for('login_page'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("Anda sudah logout.", "info")
    return redirect(url_for('login_page'))

#  CRUD STUDENTS
@app.route('/students')
def index():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    students = db.session.execute(text('SELECT * FROM student')).fetchall()
    return render_template('index.html', students=students)

@app.route('/add', methods=['POST'])
def add_student():
    name = request.form['name']
    age = request.form['age']
    grade = request.form['grade']
    connection = sqlite3.connect('instance/students.db')
    cursor = connection.cursor()
    query = f"INSERT INTO student (name, age, grade) VALUES ('{name}', {age}, '{grade}')"
    cursor.execute(query)
    connection.commit()
    connection.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete_student(id):
    db.session.execute(text(f"DELETE FROM student WHERE id={id}"))
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        grade = request.form['grade']
        db.session.execute(text(f"UPDATE student SET name='{name}', age={age}, grade='{grade}' WHERE id={id}"))
        db.session.commit()
        return redirect(url_for('index'))
    else:
        student = db.session.execute(text(f"SELECT * FROM student WHERE id={id}")).fetchone()
        return render_template('edit.html', student=student)

# ------------------- RUN -------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        existing = db.session.execute(text("SELECT * FROM user WHERE username='admin'")).fetchone()
        if not existing:
            db.session.execute(text("INSERT INTO user (username, password) VALUES ('admin', 'admin123')"))
            db.session.commit()
    app.run(host='0.0.0.0', port=5000, debug=True)
