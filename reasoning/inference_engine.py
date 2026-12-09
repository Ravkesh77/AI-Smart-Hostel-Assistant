
# reasoning/inference_engine.py

from knowledge_base.rules import apply_rules


def find_suitable_rooms(student, rooms):

    required = [
        "name", "gender",
        "preferred_room", "ac_preference"
    ]

    missing = [
        field for field in required
        if field not in student or student[field] is None
    ]

    if missing:
        return {
            "status": "Missing Information",
            "message": "Missing: " + ", ".join(missing),
            "recommendations": []
        }

    if student["gender"] not in ["Male", "Female"]:
        return {
            "status": "Invalid Information",
            "message": "Unknown gender policy category.",
            "recommendations": []
        }

    if student["preferred_room"] not in ["Single", "Shared"]:
        return {
            "status": "Invalid Information",
            "message": "Unknown room preference.",
            "recommendations": []
        }

    if not isinstance(student["ac_preference"], bool):
        return {
            "status": "Invalid Information",
            "message": "AC preference must be True or False.",
            "recommendations": []
        }

    recommendations = []
    rejected = []

    for room in rooms:

        results = apply_rules(student, room)

        if not results["availability"]:
            rejected.append({
                "room_id": room["room_id"],
                "reason": "Room is full."
            })
            continue

        if not results["gender"]:
            rejected.append({
                "room_id": room["room_id"],
                "reason": "Gender policy mismatch."
            })
            continue

        score = 0

        if results["room_type"]:
            score += 2

        if results["ac"]:
            score += 1

        recommendations.append({
            "room": room,
            "score": score,
            "rules": results
        })

    recommendations.sort(
        key=lambda x: (
            -x["score"],
            x["room"]["room_id"]
        )
    )

    return {
        "status": "Suitable Rooms Found"
        if recommendations else "Not Allocated",
        "recommendations": recommendations,
        "rejected": rejected
    }


def allocate_room(student, rooms):

    result = find_suitable_rooms(student, rooms)

    if not result["recommendations"]:
        return result

    best = result["recommendations"][0]

    return {
        **result,
        "status": "Allocated",
        "room_id": best["room"]["room_id"],
        "score": best["score"],
        "rules": best["rules"]
    }
