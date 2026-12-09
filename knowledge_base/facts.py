
# AI Smart Hostel Assistant
# Step 2: Knowledge Base

# Student Information
students = [
    {
        "student_id": 1,
        "name": "Rahul",
        "gender": "Male",
        "preferred_room": "Shared",
        "ac_preference": True
    },
    {
        "student_id": 2,
        "name": "Priya",
        "gender": "Female",
        "preferred_room": "Single",
        "ac_preference": True
    },
    {
        "student_id": 3,
        "name": "Amit",
        "gender": "Male",
        "preferred_room": "Shared",
        "ac_preference": False
    },
    {
        "student_id": 4,
        "name": "Sneha",
        "gender": "Female",
        "preferred_room": "Shared",
        "ac_preference": True
    }
]

# Hostel Room Information
rooms = [
    {
        "room_id": 101,
        "room_type": "Shared",
        "gender": "Male",
        "capacity": 2,
        "occupied": 1,
        "has_ac": True
    },
    {
        "room_id": 102,
        "room_type": "Single",
        "gender": "Female",
        "capacity": 1,
        "occupied": 0,
        "has_ac": True
    },
    {
        "room_id": 103,
        "room_type": "Shared",
        "gender": "Male",
        "capacity": 2,
        "occupied": 2,
        "has_ac": False
    },
    {
        "room_id": 104,
        "room_type": "Shared",
        "gender": "Female",
        "capacity": 3,
        "occupied": 1,
        "has_ac": True
    },
    {
        "room_id": 105,
        "room_type": "Single",
        "gender": "Male",
        "capacity": 1,
        "occupied": 0,
        "has_ac": False
    }
]

# Hostel Knowledge Facts
hostel_facts = [
    "Every room has a limited capacity.",
    "Students can only be allocated to available rooms.",
    "Students must be allocated according to hostel gender policy.",
    "Room preference should be considered.",
    "AC preference should be considered."
]


# Display Knowledge Base
def display_knowledge_base():

    print("\n===== AI SMART HOSTEL ASSISTANT =====")

    print("\nSTUDENT INFORMATION")

    for student in students:
        print(student)

    print("\nROOM INFORMATION")

    for room in rooms:
        print(room)

    print("\nHOSTEL RULE FACTS")

    for fact in hostel_facts:
        print("-", fact)


if __name__ == "__main__":
    display_knowledge_base()
