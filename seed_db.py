import sqlite3

conn = sqlite3.connect("transcript.db")
cursor = conn.cursor()

# =========================
# ADD SAMPLE STUDENT
# =========================
cursor.execute("""
INSERT OR IGNORE INTO students 
(reg_no, full_name, faculty, department, email, phone, password)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    "REG001",
    "John Doe",
    "IT",
    "Computer Science",
    "john@example.com",
    "0788000000",
    "1234"
))

# =========================
# ADD SAMPLE COURSES
# =========================
cursor.execute("""
INSERT OR IGNORE INTO courses (course_code, course_title, credits)
VALUES (?, ?, ?)
""", ("CS101", "Introduction to Programming", 3))

cursor.execute("""
INSERT OR IGNORE INTO courses (course_code, course_title, credits)
VALUES (?, ?, ?)
""", ("CS102", "Database Systems", 4))

conn.commit()
conn.close()

print("Test data inserted successfully!")