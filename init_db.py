import sqlite3

conn = sqlite3.connect("transcript.db")
cursor = conn.cursor()

# =========================
# STUDENTS TABLE
# =========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reg_no TEXT UNIQUE,
    full_name TEXT,
    faculty TEXT,
    department TEXT,
    email TEXT,
    phone TEXT,
    password TEXT
)
""")

# =========================
# COURSES TABLE
# =========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code TEXT,
    course_title TEXT,
    credits INTEGER
)
""")

# =========================
# RESULTS TABLE
# =========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    course_id INTEGER,
    marks INTEGER,
    grade TEXT,
    semester TEXT,
    FOREIGN KEY(student_id) REFERENCES students(id),
    FOREIGN KEY(course_id) REFERENCES courses(id)
)
""")

conn.commit()
conn.close()

print("Database created successfully!")