
# knowledge_base/rules.py

def check_availability(room):
    return room["occupied"] < room["capacity"]


def check_gender(student, room):
    return student["gender"] == room["gender"]


def check_room_type(student, room):
    return student["preferred_room"] == room["room_type"]


def check_ac(student, room):
    return student["ac_preference"] == room["has_ac"]


def apply_rules(student, room):

    results = {}

    results["availability"] = check_availability(room)
    results["gender"] = check_gender(student, room)
    results["room_type"] = check_room_type(student, room)
    results["ac"] = check_ac(student, room)

    return results
