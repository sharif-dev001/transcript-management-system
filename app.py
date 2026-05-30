from flask import Flask, render_template, request, redirect, Response, session
import sqlite3

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from io import BytesIO

app = Flask(__name__)
app.secret_key = "transcript_secret_key"

# =========================
# SQLITE CONNECTION
# =========================
def get_db_connection():
    conn = sqlite3.connect('transcript.db')
    conn.row_factory = sqlite3.Row
    return conn


# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


# =========================
# STUDENTS MODULE
# =========================

@app.route('/students')
def students():
    conn = get_db_connection()
    data = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template('students.html', students=data)


@app.route('/add_student', methods=['GET', 'POST'])
def add_student():

    if request.method == 'POST':

        reg_no = request.form['reg_no']
        full_name = request.form['full_name']
        faculty = request.form['faculty']
        department = request.form['department']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO students (reg_no, full_name, faculty, department, email, phone, password)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (reg_no, full_name, faculty, department, email, phone, password))

        conn.commit()
        conn.close()

        return redirect('/students')

    return render_template('add_student.html')


# =========================
# COURSES MODULE
# =========================

@app.route('/courses')
def courses():
    conn = get_db_connection()
    data = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()
    return render_template('courses.html', courses=data)


@app.route('/add_course', methods=['GET', 'POST'])
def add_course():

    if request.method == 'POST':

        course_code = request.form['course_code']
        course_title = request.form['course_title']
        credits = request.form['credits']

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO courses (course_code, course_title, credits)
            VALUES (?, ?, ?)
        """, (course_code, course_title, credits))

        conn.commit()
        conn.close()

        return redirect('/courses')

    return render_template('add_course.html')


# =========================
# RESULTS MODULE
# =========================

@app.route('/results')
def results():

    conn = get_db_connection()

    data = conn.execute("""
        SELECT results.id,
               students.full_name,
               courses.course_title,
               results.marks,
               results.grade,
               results.semester
        FROM results
        JOIN students ON results.student_id = students.id
        JOIN courses ON results.course_id = courses.id
    """).fetchall()

    conn.close()

    return render_template('results.html', results=data)


@app.route('/add_result', methods=['GET', 'POST'])
def add_result():

    conn = get_db_connection()

    students = conn.execute("SELECT id, full_name FROM students").fetchall()
    courses = conn.execute("SELECT id, course_title FROM courses").fetchall()

    if request.method == 'POST':

        student_id = request.form['student_id']
        course_id = request.form['course_id']
        marks = int(request.form['marks'])
        semester = request.form['semester']

        # Grade Calculation
        if marks >= 70:
            grade = 'A'
        elif marks >= 60:
            grade = 'B'
        elif marks >= 50:
            grade = 'C'
        elif marks >= 40:
            grade = 'D'
        else:
            grade = 'F'

        conn.execute("""
            INSERT INTO results(student_id, course_id, marks, grade, semester)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, course_id, marks, grade, semester))

        conn.commit()
        conn.close()

        return redirect('/results')

    conn.close()

    return render_template('add_result.html', students=students, courses=courses)


# =========================
# TRANSCRIPT MODULE
# =========================

@app.route('/transcript/<int:student_id>')
def transcript(student_id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    results = conn.execute("""
        SELECT courses.course_code,
               courses.course_title,
               courses.credits,
               results.marks,
               results.grade
        FROM results
        JOIN courses ON results.course_id = courses.id
        WHERE results.student_id = ?
    """, (student_id,)).fetchall()

    conn.close()

    # GPA Calculation
    total_points = 0
    total_credits = 0

    for r in results:

        credits = r["credits"]
        grade = r["grade"]

        if grade == 'A':
            points = 5
        elif grade == 'B':
            points = 4
        elif grade == 'C':
            points = 3
        elif grade == 'D':
            points = 2
        else:
            points = 0

        total_points += points * credits
        total_credits += credits

    gpa = round(total_points / total_credits, 2) if total_credits else 0

    return render_template(
        'transcript.html',
        student=student,
        results=results,
        gpa=gpa
    )


# =========================
# DOWNLOAD TRANSCRIPT PDF
# =========================

@app.route('/download_transcript/<int:student_id>')
def download_transcript(student_id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    results = conn.execute("""
        SELECT courses.course_code,
               courses.course_title,
               courses.credits,
               results.marks,
               results.grade
        FROM results
        JOIN courses ON results.course_id = courses.id
        WHERE results.student_id = ?
    """, (student_id,)).fetchall()

    conn.close()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    title = Paragraph(
        "<b>Catholic University of Rwanda</b><br/>Official Academic Transcript",
        styles['Title']
    )

    elements.append(title)
    elements.append(Spacer(1, 20))

    student_info = Paragraph(
        f"""
        <b>Registration No:</b> {student["reg_no"]}<br/>
        <b>Full Name:</b> {student["full_name"]}<br/>
        <b>Faculty:</b> {student["faculty"]}<br/>
        <b>Department:</b> {student["department"]}<br/>
        <b>Email:</b> {student["email"]}
        """,
        styles['BodyText']
    )

    elements.append(student_info)
    elements.append(Spacer(1, 20))

    data = [['Course Code', 'Course Title', 'Credits', 'Marks', 'Grade']]

    for r in results:
        data.append([
            r["course_code"],
            r["course_title"],
            str(r["credits"]),
            str(r["marks"]),
            r["grade"]
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.beige),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))

    elements.append(table)

    doc.build(elements)

    pdf = buffer.getvalue()
    buffer.close()

    return Response(
        pdf,
        mimetype='application/pdf',
        headers={
            'Content-Disposition': f'attachment;filename=transcript_{student_id}.pdf'
        }
    )


# =========================
# LOGIN
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        reg_no = request.form['reg_no']
        password = request.form['password']

        conn = get_db_connection()

        student = conn.execute("""
            SELECT * FROM students
            WHERE reg_no=? AND password=?
        """, (reg_no, password)).fetchone()

        conn.close()

        if student:
            session['student_id'] = student["id"]
            return redirect('/my_transcript')

        return "Invalid Registration Number or Password"

    return render_template('login.html')


# =========================
# MY TRANSCRIPT
# =========================

@app.route('/my_transcript')
def my_transcript():

    if 'student_id' not in session:
        return redirect('/login')

    student_id = session['student_id']

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (student_id,)
    ).fetchone()

    results = conn.execute("""
        SELECT courses.course_code,
               courses.course_title,
               courses.credits,
               results.marks,
               results.grade
        FROM results
        JOIN courses ON results.course_id = courses.id
        WHERE results.student_id = ?
    """, (student_id,)).fetchall()

    conn.close()

    total_points = 0
    total_credits = 0

    for r in results:

        credits = r["credits"]
        grade = r["grade"]

        if grade == 'A':
            points = 5
        elif grade == 'B':
            points = 4
        elif grade == 'C':
            points = 3
        elif grade == 'D':
            points = 2
        else:
            points = 0

        total_points += points * credits
        total_credits += credits

    gpa = round(total_points / total_credits, 2) if total_credits else 0

    return render_template(
        'transcript.html',
        student=student,
        results=results,
        gpa=gpa
    )


# =========================
# LOGOUT
# =========================

@app.route('/logout')
def logout():
    session.pop('student_id', None)
    return redirect('/login')


# RUN SERVER
if __name__ == "__main__":
    app.run(debug=True)