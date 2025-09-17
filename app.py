from flask import Flask, render_template, request, redirect, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'supersecret'

# Connect to your database
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="201619Sk",
        database="emr_system"
    )

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        dob = request.form['dob']
        gender = request.form['gender']
        contact = request.form['contact']
        password = request.form['password']

        if not all([name, dob, gender, contact, password]):
            flash("All fields are required.")
            return redirect('/register')

        try:
            conn = get_db()
            cursor = conn.cursor()
            sql = ("INSERT INTO patients (name, dob, gender, contact, password_hash) "
                   "VALUES (%s, %s, %s, %s, SHA2(%s, 256))")
            cursor.execute(sql, (name, dob, gender, contact, password))
            conn.commit()
            flash(f"Registered successfully! Your Patient ID is {cursor.lastrowid}", "success")
        except mysql.connector.Error as e:
            flash(f"Database error: {e}", "danger")
        finally:
            cursor.close()
            conn.close()

        return redirect('/register')

    return render_template('register.html')

@app.route('/appointment', methods=['GET', 'POST'])
def appointment():
    if request.method == 'POST':
        pid = request.form['patient_id']
        appt_date = request.form['appt_date']
        appt_time = request.form['appt_time']
        reason = request.form['reason']

        if not all([pid, appt_date, appt_time, reason]):
            flash("All fields are required.")
            return redirect('/appointment')

        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM patients WHERE id = %s", (pid,))
            if not cursor.fetchone():
                flash("No patient with this ID found.", "warning")
                return redirect('/appointment')

            sql = ("INSERT INTO appointments (patient_id, appt_date, appt_time, reason) "
                   "VALUES (%s, %s, %s, %s)")
            cursor.execute(sql, (pid, appt_date, appt_time, reason))
            conn.commit()
            flash("Appointment booked successfully!", "success")
        except mysql.connector.Error as e:
            flash(f"Database error: {e}", "danger")
        finally:
            cursor.close()
            conn.close()

        return redirect('/appointment')

    return render_template('appointment.html')

if __name__ == '__main__':
    app.run(debug=True)
