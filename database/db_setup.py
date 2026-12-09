
# database/db_setup.py

import sqlite3
from knowledge_base.facts import students, rooms

DB_PATH = "database/hostel.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def setup_database():

    conn = get_connection()
    cursor = conn.cursor()

    # Student table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            gender TEXT NOT NULL,
            preferred_room TEXT NOT NULL,
            ac_preference INTEGER NOT NULL
        )
    """)

    # Room table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_id INTEGER PRIMARY KEY,
            room_type TEXT NOT NULL,
            gender TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            occupied INTEGER NOT NULL,
            has_ac INTEGER NOT NULL
        )
    """)

    # Allocation table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS allocations (
            allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            room_id INTEGER,
            status TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id),
            FOREIGN KEY(room_id) REFERENCES rooms(room_id)
        )
    """)

    # Insert sample data only if tables are empty
    cursor.execute("SELECT COUNT(*) FROM students")
    if cursor.fetchone()[0] == 0:

        for s in students:
            cursor.execute("""
                INSERT INTO students VALUES (?, ?, ?, ?, ?)
            """, (
                s["student_id"],
                s["name"],
                s["gender"],
                s["preferred_room"],
                int(s["ac_preference"])
            ))

    cursor.execute("SELECT COUNT(*) FROM rooms")
    if cursor.fetchone()[0] == 0:

        for r in rooms:
            cursor.execute("""
                INSERT INTO rooms VALUES (?, ?, ?, ?, ?, ?)
            """, (
                r["room_id"],
                r["room_type"],
                r["gender"],
                r["capacity"],
                r["occupied"],
                int(r["has_ac"])
            ))

    conn.commit()
    conn.close()

    print("Database created successfully!")


if __name__ == "__main__":
    setup_database()
