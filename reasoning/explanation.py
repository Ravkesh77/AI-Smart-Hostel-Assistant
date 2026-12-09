
# reasoning/explanation.py

def explain_decision(student, result):

    print("\n===== AI DECISION EXPLANATION =====")

    print("Student:", student["name"])

    if result["status"] == "Not Allocated":

        print("Status: Not Allocated")
        print("Reason:", result["message"])
        return

    print("Status: Allocated")
    print("Selected Room:", result["room_id"])

    rules = result["rules"]

    print("\nReasoning:")

    print(
        "1. Room availability:",
        "Passed" if rules["availability"] else "Failed"
    )

    print(
        "2. Gender compatibility:",
        "Passed" if rules["gender"] else "Failed"
    )

    print(
        "3. Room type preference:",
        "Matched" if rules["room_type"] else "Not Matched"
    )

    print(
        "4. AC preference:",
        "Matched" if rules["ac"] else "Not Matched"
    )

    print("\nFinal Conclusion:")
    print(
        f"Room {result['room_id']} "
        "was selected based on the allocation rules."
    )
