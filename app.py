from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mysqldb import MySQL
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'flaskdb'

# File upload folder
UPLOAD_FOLDER = os.path.join('static', 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

mysql = MySQL(app)


# ✅ Home (form page)
@app.route('/')
def form():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM usersdata")
    data = cur.fetchall()
    cur.close()
    return render_template('combined.html', usersdata=data, user=None, edit_mode=False)


# ✅ Submit (Insert)
@app.route('/submit', methods=['POST'])
def submit():
    first_name = request.form.get('fname').strip()
    last_name = request.form.get('lname').strip()
    dob = request.form.get('dob')
    age = request.form.get('age')
    gender = request.form.get('gender')
    languages = ",".join(request.form.getlist('language'))
    phone = request.form.get('phone')
    state = request.form.get('states')
    district = request.form.get('districts')
    town = request.form.get('towns')
    file = request.files.get('upload_files')

    cur = mysql.connection.cursor()

    # ✅ Check duplicate (first+last or phone)
    cur.execute("SELECT * FROM usersdata WHERE (first_name=%s AND last_name=%s) OR phone=%s",
                (first_name, last_name, phone))
    existing_user = cur.fetchone()

    if existing_user:
        flash("⚠️ User already exists! Duplicate entries are not allowed.", "error")
        cur.close()
        return redirect(url_for('form'))

    # ✅ Handle file upload
    filename = None
    if file and file.filename != '':
        filename = file.filename
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    else:
        filename = "No File"

    cur.execute("""
        INSERT INTO usersdata
        (first_name, last_name, dob, age, gender, languages, phone, state, district, town, upload_files)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (first_name, last_name, dob, age, gender, languages, phone, state, district, town, filename))

    mysql.connection.commit()
    cur.close()
    flash("✅ Data saved successfully!", "success")
    return redirect(url_for('form'))


# ✅ Delete user
@app.route('/delete/<int:Sno>')
def delete(Sno):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM usersdata WHERE Sno=%s", (Sno,))
    mysql.connection.commit()
    cur.close()
    flash("🗑️ User deleted successfully!", "success")
    return redirect(url_for('form'))


# ✅ Edit user
@app.route('/edit/<int:Sno>')
def edit(Sno):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM usersdata WHERE Sno=%s", (Sno,))
    user = cur.fetchone()
    cur.execute("SELECT * FROM usersdata")
    data = cur.fetchall()
    cur.close()
    return render_template('combined.html', usersdata=data, user=user, edit_mode=True)


# ✅ Update user
@app.route('/update/<int:Sno>', methods=['POST'])
def update(Sno):
    first_name = request.form.get('fname').strip()
    last_name = request.form.get('lname').strip()
    dob = request.form.get('dob')
    age = request.form.get('age')
    gender = request.form.get('gender')
    languages = ",".join(request.form.getlist('language'))
    phone = request.form.get('phone')
    state = request.form.get('states')
    district = request.form.get('districts')
    town = request.form.get('towns')
    file = request.files.get('upload_files')

    cur = mysql.connection.cursor()

    # ✅ Preserve old file if not updated
    cur.execute("SELECT upload_files FROM usersdata WHERE Sno=%s", (Sno,))
    old_file = cur.fetchone()[0]

    if file and file.filename != '':
        filename = file.filename
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    else:
        filename = old_file

    cur.execute("""
        UPDATE usersdata SET
        first_name=%s, last_name=%s, dob=%s, age=%s, gender=%s, languages=%s,
        phone=%s, state=%s, district=%s, town=%s, upload_files=%s
        WHERE Sno=%s
    """, (first_name, last_name, dob, age, gender, languages,
          phone, state, district, town, filename, Sno))

    mysql.connection.commit()
    cur.close()
    flash("✅ User updated successfully!", "success")
    return redirect(url_for('form'))


if __name__ == '__main__':
    app.run(debug=True)
