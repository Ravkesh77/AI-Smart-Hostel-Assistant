
# tests/test_allocation.py

import unittest

from reasoning.inference_engine import allocate_room


class TestHostelAllocation(unittest.TestCase):

    def setUp(self):

        self.student = {
            "name": "Rahul",
            "gender": "Male",
            "preferred_room": "Shared",
            "ac_preference": True
        }

        self.rooms = [
            {
                "room_id": 101,
                "room_type": "Shared",
                "gender": "Male",
                "capacity": 2,
                "occupied": 1,
                "has_ac": True
            }
        ]

    def test_successful_allocation(self):

        result = allocate_room(
            self.student, self.rooms
        )

        self.assertEqual(result["status"], "Allocated")
        self.assertEqual(result["room_id"], 101)

    def test_full_room(self):

        self.rooms[0]["occupied"] = 2

        result = allocate_room(
            self.student, self.rooms
        )

        self.assertEqual(result["status"], "Not Allocated")

    def test_gender_conflict(self):

        self.rooms[0]["gender"] = "Female"

        result = allocate_room(
            self.student, self.rooms
        )

        self.assertEqual(result["status"], "Not Allocated")

    def test_missing_information(self):

        student = {
            "name": "Rahul",
            "gender": "Male"
        }

        result = allocate_room(
            student, self.rooms
        )

        self.assertEqual(
            result["status"], "Missing Information"
        )


if __name__ == "__main__":
    unittest.main()
