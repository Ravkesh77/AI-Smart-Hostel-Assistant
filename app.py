
import sqlite3
from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Smart Hostel | Management System",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(exist_ok=True)
DB_PATH = DATABASE_DIR / "hostel.db"


# =========================================================
# 2. CUSTOM CSS - PROFESSIONAL DASHBOARD DESIGN
# =========================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #f4f7fb;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #172554 100%);
    }

    [data-testid="stSidebar"] * {
        color: #e5e7eb;
    }

    [data-testid="stSidebar"] .stRadio label {
        padding: 9px 10px;
        border-radius: 8px;
    }

    [data-testid="stSidebar"] .stRadio label:hover {
        background: #263653;
    }

    .brand {
        font-size: 23px;
        font-weight: 800;
        color: white;
        padding: 12px 0 3px 0;
    }

    .brand-subtitle {
        color: #9ca3af;
        font-size: 11px;
        letter-spacing: 2px;
        margin-bottom: 28px;
    }

    .page-title {
        font-size: 29px;
        font-weight: 800;
        color: #172033;
        margin-bottom: 3px;
    }

    .page-subtitle {
        color: #7b8495;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: white;
        padding: 19px;
        border-radius: 14px;
        border: 1px solid #e8edf4;
        box-shadow: 0 3px 12px rgba(15, 23, 42, 0.035);
        min-height: 125px;
    }

    .metric-label {
        color: #7b8495;
        font-size: 13px;
        font-weight: 600;
    }

    .metric-value {
        color: #172033;
        font-size: 29px;
        font-weight: 800;
        margin-top: 8px;
    }

    .metric-note {
        color: #8993a4;
        font-size: 11px;
        margin-top: 5px;
    }

    .section-heading {
        font-size: 18px;
        font-weight: 700;
        color: #172033;
        margin: 18px 0 12px 0;
    }

    .info-card {
        background: white;
        border: 1px solid #e8edf4;
        border-radius: 13px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .room-card {
        background: white;
        border: 1px solid #e4eaf2;
        border-radius: 13px;
        padding: 17px;
        margin-bottom: 12px;
    }

    .room-number {
        font-size: 20px;
        font-weight: 800;
        color: #172033;
    }

    .muted {
        color: #8490a2;
        font-size: 12px;
    }

    .status-available {
        color: #047857;
        background: #d1fae5;
        padding: 5px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
    }

    .status-full {
        color: #b91c1c;
        background: #fee2e2;
        padding: 5px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
    }

    .success-panel {
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        padding: 17px;
        border-radius: 12px;
        color: #065f46;
        margin: 12px 0;
    }

    .warning-panel {
        background: #fffbeb;
        border: 1px solid #fde68a;
        padding: 17px;
        border-radius: 12px;
        color: #92400e;
        margin: 12px 0;
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 40px;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 20px;
        border: 1px solid #e8edf4;
        border-radius: 13px;
    }

    hr {
        border-color: #e5eaf1;
    }

    #MainMenu, footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. DATABASE SETUP
# =========================================================

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def setup_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            gender TEXT NOT NULL,
            preferred_room TEXT NOT NULL,
            ac_preference INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_id INTEGER PRIMARY KEY,
            room_type TEXT NOT NULL,
            gender TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            occupied INTEGER NOT NULL DEFAULT 0,
            has_ac INTEGER NOT NULL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS allocations (
            allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            room_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Allocated',
            allocated_at TEXT
        )
    """)

    # Add allocated_at to an older allocations table if needed.
    columns = [
        row[1] for row in cursor.execute(
            "PRAGMA table_info(allocations)"
        ).fetchall()
    ]

    if "allocated_at" not in columns:
        cursor.execute(
            "ALTER TABLE allocations ADD COLUMN allocated_at TEXT"
        )

    # Add sample students only when the table is empty.
    student_count = cursor.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    if student_count == 0:
        sample_students = [
            ("Rahul Sharma", "Male", "Shared", 1),
            ("Priya Singh", "Female", "Single", 1),
            ("Amit Kumar", "Male", "Shared", 0),
            ("Sneha Verma", "Female", "Shared", 1),
        ]

        cursor.executemany("""
            INSERT INTO students
            (name, gender, preferred_room, ac_preference)
            VALUES (?, ?, ?, ?)
        """, sample_students)

    # Add sample rooms only when the table is empty.
    room_count = cursor.execute(
        "SELECT COUNT(*) FROM rooms"
    ).fetchone()[0]

    if room_count == 0:
        sample_rooms = [
            (101, "Shared", "Male", 2, 1, 1),
            (102, "Single", "Female", 1, 0, 1),
            (103, "Shared", "Male", 2, 2, 0),
            (104, "Shared", "Female", 3, 1, 1),
            (105, "Single", "Male", 1, 0, 0),
            (106, "Shared", "Female", 2, 0, 0),
        ]

        cursor.executemany("""
            INSERT INTO rooms
            (room_id, room_type, gender, capacity, occupied, has_ac)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_rooms)

    conn.commit()
    conn.close()


setup_database()


# =========================================================
# 4. DATABASE HELPER FUNCTIONS
# =========================================================

def read_data(query, params=()):
    conn = get_connection()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def execute_query(query, params=()):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    conn.close()


def get_students():
    return read_data("SELECT * FROM students ORDER BY student_id DESC")


def get_rooms():
    return read_data("SELECT * FROM rooms ORDER BY room_id")


def get_allocations():
    return read_data("""
        SELECT
            a.allocation_id,
            s.name AS student_name,
            s.gender,
            r.room_id,
            r.room_type,
            a.status,
            a.allocated_at
        FROM allocations a
        JOIN students s ON a.student_id = s.student_id
        JOIN rooms r ON a.room_id = r.room_id
        ORDER BY a.allocation_id DESC
    """)


# =========================================================
# 5. SYMBOLIC AI RULES AND INFERENCE ENGINE
# =========================================================

def evaluate_room(student, room):
    """
    Symbolic rules:
    1. Room must have available capacity.
    2. Student and room gender categories must match.
    3. Preferred room type earns 2 points.
    4. AC preference match earns 1 point.
    """

    available = room["occupied"] < room["capacity"]
    gender_match = student["gender"] == room["gender"]
    room_type_match = (
        student["preferred_room"] == room["room_type"]
    )
    ac_match = (
        bool(student["ac_preference"]) == bool(room["has_ac"])
    )

    score = 0

    if room_type_match:
        score += 2

    if ac_match:
        score += 1

    return {
        "available": available,
        "gender_match": gender_match,
        "room_type_match": room_type_match,
        "ac_match": ac_match,
        "score": score
    }


def find_suitable_rooms(student_id):
    student_df = read_data(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )

    if student_df.empty:
        return None, [], []

    student = student_df.iloc[0].to_dict()

    # Check whether the student already has an active allocation.
    existing = read_data("""
        SELECT * FROM allocations
        WHERE student_id = ? AND status = 'Allocated'
    """, (student_id,))

    if not existing.empty:
        return student, [], [{
            "room_id": None,
            "reason": "This student already has an allocated room."
        }]

    rooms_df = get_rooms()
    recommendations = []
    rejected = []

    for _, room_row in rooms_df.iterrows():
        room = room_row.to_dict()
        rules = evaluate_room(student, room)

        if not rules["available"]:
            rejected.append({
                "room_id": room["room_id"],
                "reason": "Room is full."
            })
            continue

        if not rules["gender_match"]:
            rejected.append({
                "room_id": room["room_id"],
                "reason": "Gender policy mismatch."
            })
            continue

        recommendations.append({
            "room": room,
            "rules": rules,
            "score": rules["score"]
        })

    recommendations.sort(
        key=lambda item: (
            -item["score"],
            item["room"]["room_id"]
        )
    )

    return student, recommendations, rejected


def confirm_allocation(student_id, room_id):
    """
    Recheck the rules immediately before saving the allocation.
    This prevents allocating a room that has become full.
    """

    conn = get_connection()
    cursor = conn.cursor()

    student_row = cursor.execute("""
        SELECT * FROM students WHERE student_id = ?
    """, (student_id,)).fetchone()

    room_row = cursor.execute("""
        SELECT * FROM rooms WHERE room_id = ?
    """, (room_id,)).fetchone()

    existing = cursor.execute("""
        SELECT allocation_id FROM allocations
        WHERE student_id = ? AND status = 'Allocated'
    """, (student_id,)).fetchone()

    if not student_row or not room_row:
        conn.close()
        return False, "Student or room could not be found."

    if existing:
        conn.close()
        return False, "This student already has an allocated room."

    student = {
        "gender": student_row[2],
        "preferred_room": student_row[3],
        "ac_preference": student_row[4]
    }

    room = {
        "room_id": room_row[0],
        "room_type": room_row[1],
        "gender": room_row[2],
        "capacity": room_row[3],
        "occupied": room_row[4],
        "has_ac": room_row[5]
    }

    rules = evaluate_room(student, room)

    if not rules["available"]:
        conn.close()
        return False, "This room is now full."

    if not rules["gender_match"]:
        conn.close()
        return False, "This room does not satisfy the gender policy."

    cursor.execute("""
        UPDATE rooms
        SET occupied = occupied + 1
        WHERE room_id = ? AND occupied < capacity
    """, (room_id,))

    if cursor.rowcount != 1:
        conn.rollback()
        conn.close()
        return False, "Room capacity changed. Please try again."

    cursor.execute("""
        INSERT INTO allocations
        (student_id, room_id, status, allocated_at)
        VALUES (?, ?, 'Allocated', ?)
    """, (student_id, room_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()

    return True, f"Room {room_id} allocated successfully."


# =========================================================
# 6. REUSABLE UI FUNCTIONS
# =========================================================

def page_header(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def metric_card(label, value, note, icon):
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{icon} &nbsp; {label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
    """, unsafe_allow_html=True)


def section_heading(text):
    st.markdown(
        f'<div class="section-heading">{text}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 7. SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:
    st.markdown(
        '<div class="brand">🏨 SMART HOSTEL</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="brand-subtitle">AI MANAGEMENT SYSTEM</div>',
        unsafe_allow_html=True
    )

    st.markdown("### MAIN MENU")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Students",
            "Rooms",
            "AI Room Allocation",
            "Allocation History",
            "Knowledge Graph"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("**SYSTEM STATUS**")
    st.markdown("🟢 Database Connected")
    st.markdown("🟢 AI Rules Active")
    st.markdown("---")
    st.caption("Symbolic AI College Project")
    st.caption("Version 1.0")


# =========================================================
# 8. DASHBOARD
# =========================================================

if page == "Dashboard":

    page_header(
        "Hostel Dashboard",
        "Welcome to your smart hostel management workspace."
    )

    students_df = get_students()
    rooms_df = get_rooms()
    allocations_df = get_allocations()

    total_students = len(students_df)
    total_rooms = len(rooms_df)
    total_beds = int(rooms_df["capacity"].sum()) if total_rooms else 0
    occupied_beds = int(rooms_df["occupied"].sum()) if total_rooms else 0
    available_beds = total_beds - occupied_beds
    occupancy = (
        round((occupied_beds / total_beds) * 100, 1)
        if total_beds else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "Total Students", total_students,
            "Registered students", "👨‍🎓"
        )

    with c2:
        metric_card(
            "Total Rooms", total_rooms,
            "Rooms in hostel", "🏢"
        )

    with c3:
        metric_card(
            "Available Beds", available_beds,
            "Beds currently vacant", "🛏️"
        )

    with c4:
        metric_card(
            "Occupancy Rate", f"{occupancy}%",
            f"{occupied_beds} of {total_beds} beds occupied", "📊"
        )

    section_heading("Hostel Occupancy")

    
    left, right = st.columns([2, 1])

    with left:
        st.markdown(f"""
            <div class="info-card">
                <b>Overall bed utilization</b>
                <h2 style="color:#172033;">{occupancy}%</h2>
                <p style="color:#8490a2;">
                    {occupied_beds} occupied beds ·
                    {available_beds} available beds
                </p>
            </div>
        """, unsafe_allow_html=True)

        st.progress(occupancy / 100 if total_beds else 0)

    with right:
        st.markdown(f"""
            <div class="info-card">
                <b>Allocation Records</b>
                <h2 style="color:#172033; font-size:32px;">
                    {len(allocations_df)}
                </h2>
                <p style="color:#8490a2;">
                    Successful room allocations
                </p>
            </div>
        """, unsafe_allow_html=True)


    with left:
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.write("**Overall bed utilization**")
        st.progress(occupancy / 100 if total_beds else 0)
        st.write(
            f"{occupied_beds} occupied beds  ·  "
            f"{available_beds} available beds"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.write("**Allocation Records**")
        st.markdown(
            f"<h2 style='color:#172033'>{len(allocations_df)}</h2>",
            unsafe_allow_html=True
        )
        st.caption("Successful room allocations")
        st.markdown("</div>", unsafe_allow_html=True)

    section_heading("Room Availability")

    if not rooms_df.empty:
        display_rooms = rooms_df.copy()
        display_rooms["Status"] = display_rooms.apply(
            lambda r: "Available"
            if r["occupied"] < r["capacity"] else "Full",
            axis=1
        )
        display_rooms["Available Beds"] = (
            display_rooms["capacity"] - display_rooms["occupied"]
        )
        display_rooms["AC"] = display_rooms["has_ac"].map(
            {1: "Yes", 0: "No"}
        )

        st.dataframe(
            display_rooms[
                [
                    "room_id", "room_type", "gender",
                    "capacity", "occupied", "Available Beds",
                    "AC", "Status"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# 9. STUDENT MANAGEMENT
# =========================================================

elif page == "Students":

    page_header(
        "Student Management",
        "Register students and manage their room preferences."
    )

    tab1, tab2 = st.tabs(["➕ Register Student", "👨‍🎓 Student Directory"])

    with tab1:
        st.subheader("New Student Registration")

        with st.form("student_registration", clear_on_submit=True):
            name = st.text_input("Student Full Name")
            col1, col2 = st.columns(2)

            with col1:
                gender = st.selectbox(
                    "Gender",
                    ["Male", "Female"]
                )

                preferred_room = st.selectbox(
                    "Preferred Room Type",
                    ["Single", "Shared"]
                )

            with col2:
                ac_preference = st.selectbox(
                    "AC Preference",
                    ["Yes", "No"]
                )

            submitted = st.form_submit_button(
                "Register Student",
                use_container_width=True
            )

            if submitted:
                if not name.strip():
                    st.error("Please enter the student's name.")
                else:
                    execute_query("""
                        INSERT INTO students
                        (name, gender, preferred_room, ac_preference)
                        VALUES (?, ?, ?, ?)
                    """, (
                        name.strip(),
                        gender,
                        preferred_room,
                        1 if ac_preference == "Yes" else 0
                    ))

                    st.success(f"{name} registered successfully!")
                    st.rerun()

    with tab2:
        students_df = get_students()

        if students_df.empty:
            st.info("No students registered yet.")
        else:
            students_df["AC Preference"] = students_df[
                "ac_preference"
            ].map({1: "Yes", 0: "No"})

            st.dataframe(
                students_df[
                    [
                        "student_id", "name", "gender",
                        "preferred_room", "AC Preference"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            section_heading("Remove Student")

            student_options = {
                f"{row['name']} (ID: {row['student_id']})":
                int(row["student_id"])
                for _, row in students_df.iterrows()
            }

            selected_student = st.selectbox(
                "Select a student",
                list(student_options.keys()),
                key="remove_student"
            )

            if st.button("Delete Student", type="secondary"):
                student_id = student_options[selected_student]

                active = read_data("""
                    SELECT allocation_id FROM allocations
                    WHERE student_id = ? AND status = 'Allocated'
                """, (student_id,))

                if not active.empty:
                    st.error(
                        "This student has an active room allocation. "
                        "Release the allocation before deleting."
                    )
                else:
                    execute_query(
                        "DELETE FROM students WHERE student_id = ?",
                        (student_id,)
                    )
                    st.success("Student deleted.")
                    st.rerun()


# =========================================================
# 10. ROOM MANAGEMENT
# =========================================================

elif page == "Rooms":

    page_header(
        "Room Management",
        "Manage hostel rooms, capacities, facilities and availability."
    )

    rooms_df = get_rooms()

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "Total Rooms", len(rooms_df),
            "Registered rooms", "🏢"
        )

    with c2:
        available = (
            int((rooms_df["capacity"] - rooms_df["occupied"]).sum())
            if not rooms_df.empty else 0
        )
        metric_card(
            "Vacant Beds", available,
            "Beds available", "🛏️"
        )

    with c3:
        full_rooms = (
            int((rooms_df["occupied"] >= rooms_df["capacity"]).sum())
            if not rooms_df.empty else 0
        )
        metric_card(
            "Full Rooms", full_rooms,
            "At maximum capacity", "🔒"
        )

    tab1, tab2 = st.tabs(["Room Overview", "Add New Room"])

    with tab1:
        if rooms_df.empty:
            st.info("No rooms have been added.")
        else:
            for _, room in rooms_df.iterrows():
                is_available = room["occupied"] < room["capacity"]
                status = "Available" if is_available else "Full"
                status_class = (
                    "status-available" if is_available
                    else "status-full"
                )

                st.markdown(f"""
                    <div class="room-card">
                        <div style="display:flex; justify-content:space-between;">
                            <div class="room-number">
                                Room {room['room_id']}
                            </div>
                            <span class="{status_class}">{status}</span>
                        </div>
                        <p class="muted">
                            {room['room_type']} Room ·
                            {room['gender']} ·
                            {'AC Available' if room['has_ac'] else 'Non-AC'}
                        </p>
                        <b>{room['occupied']} / {room['capacity']}</b>
                        <span class="muted"> beds occupied</span>
                    </div>
                """, unsafe_allow_html=True)

                st.progress(
                    min(room["occupied"] / room["capacity"], 1.0)
                    if room["capacity"] else 0
                )

    with tab2:
        with st.form("add_room_form", clear_on_submit=True):
            st.subheader("Add a New Hostel Room")

            room_id = st.number_input(
                "Room Number",
                min_value=1,
                step=1
            )

            col1, col2 = st.columns(2)

            with col1:
                room_type = st.selectbox(
                    "Room Type",
                    ["Single", "Shared"]
                )

                room_gender = st.selectbox(
                    "Room Category",
                    ["Male", "Female"]
                )

            with col2:
                capacity = st.number_input(
                    "Total Bed Capacity",
                    min_value=1,
                    max_value=10,
                    value=2
                )

                has_ac = st.selectbox(
                    "AC Facility",
                    ["Yes", "No"]
                )

            add_room = st.form_submit_button(
                "Add Room",
                use_container_width=True
            )

            if add_room:
                try:
                    execute_query("""
                        INSERT INTO rooms
                        (room_id, room_type, gender, capacity, occupied, has_ac)
                        VALUES (?, ?, ?, ?, 0, ?)
                    """, (
                        int(room_id),
                        room_type,
                        room_gender,
                        int(capacity),
                        1 if has_ac == "Yes" else 0
                    ))

                    st.success(f"Room {room_id} added successfully.")
                    st.rerun()

                except sqlite3.IntegrityError:
                    st.error("This room number already exists.")


# =========================================================
# 11. AI ROOM ALLOCATION
# =========================================================

elif page == "AI Room Allocation":

    page_header(
        "AI Room Allocation",
        "Symbolic AI evaluates hostel rules and recommends a suitable room."
    )

    students_df = get_students()

    if students_df.empty:
        st.warning("Please register a student before using AI allocation.")
    else:
        student_options = {
            f"{row['name']} (ID: {row['student_id']})":
            int(row["student_id"])
            for _, row in students_df.iterrows()
        }

        selected_label = st.selectbox(
            "Select Student",
            list(student_options.keys())
        )

        selected_id = student_options[selected_label]

        student_info = students_df[
            students_df["student_id"] == selected_id
        ].iloc[0]

        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.write("**Student Preference Profile**")

        a, b, c = st.columns(3)

        a.write(f"**Gender:** {student_info['gender']}")
        b.write(f"**Room:** {student_info['preferred_room']}")
        c.write(
            f"**AC:** "
            f"{'Required' if student_info['ac_preference'] else 'Not required'}"
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if st.button(
            "✨ Find Suitable Room with AI",
            type="primary",
            use_container_width=True
        ):
            student, recommendations, rejected = find_suitable_rooms(
                selected_id
            )

            st.session_state["allocation_result"] = {
                "student_id": selected_id,
                "student": student,
                "recommendations": recommendations,
                "rejected": rejected
            }

        result = st.session_state.get("allocation_result")

        if result and result["student_id"] == selected_id:

            if result["recommendations"]:
                best = result["recommendations"][0]
                room = best["room"]
                rules = best["rules"]

                st.markdown("""
                    <div class="success-panel">
                        <b>AI Analysis Complete</b><br>
                        A suitable room has been found using the hostel
                        knowledge base and production rules.
                    </div>
                """, unsafe_allow_html=True)

                st.subheader("🏆 Best Recommended Room")

                x1, x2, x3 = st.columns(3)

                with x1:
                    metric_card(
                        "Recommended Room",
                        room["room_id"],
                        room["room_type"],
                        "🏠"
                    )

                with x2:
                    metric_card(
                        "AI Match Score",
                        f"{best['score']}/3",
                        "Preference score",
                        "🎯"
                    )

                with x3:
                    metric_card(
                        "Available Beds",
                        room["capacity"] - room["occupied"],
                        "Before allocation",
                        "🛏️"
                    )

                section_heading("AI Reasoning - Rule Evaluation")

                rule_rows = [
                    {
                        "Rule": "Room availability",
                        "Result": "Passed" if rules["available"] else "Failed",
                        "Meaning": "Room has vacant capacity"
                    },
                    {
                        "Rule": "Gender compatibility",
                        "Result": "Passed" if rules["gender_match"] else "Failed",
                        "Meaning": "Matches hostel policy"
                    },
                    {
                        "Rule": "Room type preference",
                        "Result": "Matched" if rules["room_type_match"] else "Not matched",
                        "Meaning": "Preferred room type"
                    },
                    {
                        "Rule": "AC preference",
                        "Result": "Matched" if rules["ac_match"] else "Not matched",
                        "Meaning": "AC preference considered"
                    }
                ]

                st.dataframe(
                    pd.DataFrame(rule_rows),
                    use_container_width=True,
                    hide_index=True
                )

                st.info(
                    f"**AI Conclusion:** Room {room['room_id']} is "
                    f"recommended because it satisfies the mandatory "
                    f"availability and gender rules. Its preference score "
                    f"is {best['score']} out of 3."
                )

                section_heading("Other Suitable Rooms")

                for item in result["recommendations"][1:]:
                    other = item["room"]
                    st.write(
                        f"Room {other['room_id']} — "
                        f"Score: {item['score']}/3 — "
                        f"{other['room_type']}"
                    )

                st.warning(
                    "The room is only recommended at this stage. "
                    "Confirm below to save the allocation."
                )

                if st.button(
                    f"Confirm Allocation - Room {room['room_id']}",
                    type="primary",
                    use_container_width=True
                ):
                    success, message = confirm_allocation(
                        selected_id,
                        room["room_id"]
                    )

                    if success:
                        st.success(message)
                        st.session_state.pop("allocation_result", None)
                        st.rerun()
                    else:
                        st.error(message)
                        st.session_state.pop("allocation_result", None)

            else:
                st.error("No suitable room could be recommended.")

                for item in result["rejected"]:
                    if item["room_id"] is None:
                        st.write(item["reason"])
                    else:
                        st.write(
                            f"Room {item['room_id']}: {item['reason']}"
                        )

                st.info(
                    "This is an example of symbolic reasoning: "
                    "the system identifies why available options were rejected."
                )


# =========================================================
# 12. ALLOCATION HISTORY
# =========================================================

elif page == "Allocation History":

    page_header(
        "Allocation History",
        "View students and the rooms assigned to them."
    )

    history_df = get_allocations()

    if history_df.empty:
        st.info("No room allocations have been recorded yet.")
    else:
        st.markdown(
            f"**Total allocation records:** {len(history_df)}"
        )

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        section_heading("Release a Room")

        active_records = history_df[
            history_df["status"] == "Allocated"
        ]

        if active_records.empty:
            st.info("There are no active allocations.")
        else:
            allocation_options = {
                f"{row['student_name']} - Room {row['room_id']}":
                {
                    "allocation_id": int(row["allocation_id"]),
                    "room_id": int(row["room_id"])
                }
                for _, row in active_records.iterrows()
            }

            selected_allocation = st.selectbox(
                "Select an allocation to release",
                list(allocation_options.keys())
            )

            if st.button("Release Room", type="secondary"):
                selected = allocation_options[selected_allocation]

                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE allocations
                    SET status = 'Released'
                    WHERE allocation_id = ? AND status = 'Allocated'
                """, (selected["allocation_id"],))

                if cursor.rowcount == 1:
                    cursor.execute("""
                        UPDATE rooms
                        SET occupied = CASE
                            WHEN occupied > 0 THEN occupied - 1
                            ELSE 0
                        END
                        WHERE room_id = ?
                    """, (selected["room_id"],))

                    conn.commit()
                    conn.close()

                    st.success("Room released successfully.")
                    st.rerun()
                else:
                    conn.close()
                    st.error("This allocation is no longer active.")


# =========================================================
# 13. KNOWLEDGE GRAPH
# =========================================================

elif page == "Knowledge Graph":

    page_header(
        "Knowledge Representation",
        "Explore the semantic network of students, rooms and hostel facts."
    )

    students_df = get_students()
    rooms_df = get_rooms()

    st.markdown("""
        <div class="info-card">
            <b>What is this?</b><br>
            This semantic network represents knowledge using nodes and
            relationships. Students, rooms, preferences and facilities
            are represented as connected concepts.
        </div>
    """, unsafe_allow_html=True)

    graph_lines = [
        'digraph HostelKnowledge {',
        'graph [bgcolor="white", rankdir="LR", pad="0.3"];',
        'node [shape=box, style="rounded,filled", fontname="Arial", color="#dbe3ef"];',
        'edge [fontname="Arial", color="#94a3b8", fontsize=10];',
        '"Hostel" [fillcolor="#dbeafe"];',
        '"Room Policy" [fillcolor="#fef3c7"];',
        '"Room Type" [fillcolor="#fef3c7"];',
        '"AC Facility" [fillcolor="#fef3c7"];',
        '"Availability" [fillcolor="#dcfce7"];',
        '"Hostel" -> "Room Policy" [label="follows"];',
        '"Hostel" -> "Availability" [label="checks"];',
        '"Hostel" -> "Room Type" [label="supports"];',
        '"Hostel" -> "AC Facility" [label="records"];'
    ]

    for _, student in students_df.iterrows():
        node = f"Student {student['student_id']}"
        graph_lines.append(
            f'"{node}" [fillcolor="#dbeafe"];'
        )
        graph_lines.append(
            f'"{node}" -> "Room Type" [label="prefers"];'
        )
        graph_lines.append(
            f'"{node}" -> "Room Policy" [label="must follow"];'
        )

    for _, room in rooms_df.iterrows():
        node = f"Room {room['room_id']}"
        graph_lines.append(
            f'"{node}" [fillcolor="#ede9fe"];'
        )
        graph_lines.append(
            f'"{node}" -> "Room Type" [label="has type"];'
        )
        graph_lines.append(
            f'"{node}" -> "AC Facility" [label="has facility"];'
        )
        graph_lines.append(
            f'"{node}" -> "Availability" [label="has capacity"];'
        )

    graph_lines.append("}")

    st.graphviz_chart("\n".join(graph_lines), use_container_width=True)

    section_heading("Knowledge Base Facts")

    facts = [
        "Every room has a fixed bed capacity.",
        "Only rooms with vacant beds can be allocated.",
        "Students must follow the hostel gender policy.",
        "Student room preferences should be considered.",
        "AC preferences should be considered during recommendation.",
        "The AI system explains why a room is selected or rejected."
    ]

    for index, fact in enumerate(facts, start=1):
        st.markdown(f"**{index}.** {fact}")

    section_heading("Production Rules")

    st.code("""
RULE 1:
IF occupied beds < room capacity
THEN room is available.

RULE 2:
IF student gender = room gender
THEN gender policy is satisfied.

RULE 3:
IF preferred room type = actual room type
THEN add 2 preference points.

RULE 4:
IF AC preference = room AC facility
THEN add 1 preference point.

FINAL DECISION:
Recommend an available room that satisfies
mandatory rules and has the highest preference score.
    """, language="text")


# =========================================================
# 14. FOOTER
# =========================================================

st.markdown("---")
st.markdown(
    """
    <div style="text-align:center; color:#929bad; font-size:11px;">
        AI SMART HOSTEL ASSISTANT · SYMBOLIC AI PROJECT ·
        Knowledge Base + Production Rules + Inference Engine
    </div>
    """,
    unsafe_allow_html=True
)
