import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STUDENTS_FILE = BASE_DIR / "students.csv"
ROOMS_FILE = BASE_DIR / "rooms.json"
PAYMENTS_FILE = BASE_DIR / "payments.json"


# ============================================================
# PART A - STUDENT MANAGEMENT
# ============================================================

class StudentManagement:
    def __init__(self, students):
        # Shared dictionary: student_id -> student details
        self.students = students

    def add_student(self):
        student_id = input("Enter Student ID: ").strip()
        if not student_id:
            print("Student ID cannot be empty.")
            return
        if student_id in self.students:
            print("Student ID already exists.")
            return

        name = input("Enter Name: ").strip()
        department = input("Enter Department: ").strip()
        year = input("Enter Year: ").strip()
        contact = input("Enter Contact Number: ").strip()

        if not all([name, department, year, contact]):
            print("All fields are required.")
            return
        if not contact.isdigit() or not 8 <= len(contact) <= 15:
            print("Contact number must contain 8 to 15 digits.")
            return

        self.students[student_id] = {
            "name": name,
            "department": department,
            "year": year,
            "contact": contact
        }
        print("Student added successfully.")

    def display_students(self):
        if not self.students:
            print("No student records found.")
            return

        print("\n--- ALL HOSTEL STUDENTS ---")
        for student_id, details in sorted(self.students.items()):
            print(
                f"ID: {student_id} | Name: {details['name']} | "
                f"Department: {details['department']} | "
                f"Year: {details['year']} | Contact: {details['contact']}"
            )

    def search_student(self):
        query = input("Enter Student ID or Name: ").strip().lower()
        matches = [
            (student_id, details)
            for student_id, details in self.students.items()
            if query == student_id.lower() or query in details["name"].lower()
        ]

        if not matches:
            print("Student not found.")
            return

        for student_id, details in matches:
            print("\nStudent Details")
            print("Student ID:", student_id)
            print("Name:", details["name"])
            print("Department:", details["department"])
            print("Year:", details["year"])
            print("Contact:", details["contact"])

    def update_student(self):
        student_id = input("Enter Student ID to update: ").strip()
        if student_id not in self.students:
            print("Student not found.")
            return

        details = self.students[student_id]
        print("Press Enter to keep the existing value.")

        name = input(f"Name [{details['name']}]: ").strip()
        department = input(
            f"Department [{details['department']}]: "
        ).strip()
        year = input(f"Year [{details['year']}]: ").strip()
        contact = input(f"Contact [{details['contact']}]: ").strip()

        if name:
            details["name"] = name
        if department:
            details["department"] = department
        if year:
            details["year"] = year
        if contact:
            if not contact.isdigit() or not 8 <= len(contact) <= 15:
                print("Invalid contact number. Update cancelled.")
                return
            details["contact"] = contact

        print("Student information updated successfully.")

    def delete_student(self, rooms, payments):
        student_id = input("Enter Student ID to delete: ").strip()
        if student_id not in self.students:
            print("Student not found.")
            return

        # Remove the student from any room before deleting the record.
        for room in rooms.values():
            if student_id in room["student_ids"]:
                room["student_ids"].remove(student_id)

        self.students.pop(student_id)
        payments.pop(student_id, None)
        print("Student and related allocation/payment records deleted.")

    def department_wise_students(self, rooms):
        department = input("Enter Department: ").strip().lower()
        found = False

        for student_id, details in sorted(self.students.items()):
            if details["department"].lower() == department:
                room_id = find_student_room(student_id, rooms)
                print(
                    f"{student_id} | {details['name']} | "
                    f"Year: {details['year']} | Room: {room_id or 'Not allocated'}"
                )
                found = True

        if not found:
            print("No students found in this department.")


# ============================================================
# PART B - ROOM ALLOCATION
# ============================================================

class RoomManagement:
    def __init__(self, rooms, students):
        # Shared dictionary: room_id -> room details
        self.rooms = rooms
        self.students = students

    def add_room(self):
        room_id = input("Enter Room ID: ").strip()
        if not room_id:
            print("Room ID cannot be empty.")
            return
        if room_id in self.rooms:
            print("Room already exists.")
            return

        room_type = input("Enter Room Type: ").strip()
        capacity = get_integer("Enter Room Capacity: ", minimum=1)
        monthly_fee = get_float("Enter Monthly Fee: ", minimum=0)

        if not room_type:
            print("Room type cannot be empty.")
            return

        self.rooms[room_id] = {
            "room_type": room_type,
            "capacity": capacity,
            "monthly_fee": monthly_fee,
            "student_ids": []
        }
        print("Room added successfully.")

    def allocate_room(self):
        student_id = input("Enter Student ID: ").strip()
        room_id = input("Enter Room ID: ").strip()

        if student_id not in self.students:
            print("Student not found. Add the student first.")
            return
        if room_id not in self.rooms:
            print("Room not found.")
            return
        if find_student_room(student_id, self.rooms):
            print("Student is already allocated to a room.")
            return

        room = self.rooms[room_id]
        if len(room["student_ids"]) >= room["capacity"]:
            print("Room is full. Allocation not possible.")
            return

        room["student_ids"].append(student_id)
        print("Room allocated successfully.")

    def check_room_availability(self):
        room_id = input("Enter Room ID: ").strip()
        if room_id not in self.rooms:
            print("Room not found.")
            return

        room = self.rooms[room_id]
        available = room["capacity"] - len(room["student_ids"])
        print("Room Capacity:", room["capacity"])
        print("Occupied Beds:", len(room["student_ids"]))
        print("Available Beds:", available)
        print("Status:", "Available" if available > 0 else "Full")

    def transfer_student(self):
        student_id = input("Enter Student ID: ").strip()
        new_room_id = input("Enter New Room ID: ").strip()

        if student_id not in self.students:
            print("Student not found.")
            return
        old_room_id = find_student_room(student_id, self.rooms)
        if old_room_id is None:
            print("Student is not currently allocated to a room.")
            return
        if new_room_id not in self.rooms:
            print("Destination room not found.")
            return
        if new_room_id == old_room_id:
            print("Student is already in that room.")
            return

        new_room = self.rooms[new_room_id]
        if len(new_room["student_ids"]) >= new_room["capacity"]:
            print("Destination room is full.")
            return

        self.rooms[old_room_id]["student_ids"].remove(student_id)
        new_room["student_ids"].append(student_id)
        print(f"Student transferred from {old_room_id} to {new_room_id}.")

    def display_rooms(self):
        if not self.rooms:
            print("No rooms found.")
            return

        print("\n--- ROOM DETAILS ---")
        for room_id, room in sorted(self.rooms.items()):
            occupied = len(room["student_ids"])
            available = room["capacity"] - occupied
            status = "Full" if available == 0 else "Vacant Beds Available"

            print(f"\nRoom ID: {room_id}")
            print("Room Type:", room["room_type"])
            print("Capacity:", room["capacity"])
            print("Monthly Fee:", f"Rs. {room['monthly_fee']:.2f}")
            print("Occupied:", occupied)
            print("Available:", available)
            print("Student IDs:", ", ".join(room["student_ids"]) or "None")
            print("Status:", status)


# ============================================================
# PART C - FEE MANAGEMENT AND ANALYTICS
# ============================================================

class FeeManagement:
    def __init__(self, students, rooms, payments):
        self.students = students
        self.rooms = rooms
        # payments: student_id -> month (YYYY-MM) -> amount paid
        self.payments = payments

    def record_payment(self):
        student_id = input("Enter Student ID: ").strip()
        if student_id not in self.students:
            print("Student not found.")
            return

        room_id = find_student_room(student_id, self.rooms)
        if room_id is None:
            print("Student has not been allocated a room.")
            return

        month = input("Enter Month (YYYY-MM): ").strip()
        if not valid_month(month):
            print("Invalid month. Use YYYY-MM, for example 2026-12.")
            return

        monthly_fee = self.rooms[room_id]["monthly_fee"]
        already_paid = self.payments.get(student_id, {}).get(month, 0.0)
        pending = max(0.0, monthly_fee - already_paid)

        print(f"Monthly Fee: Rs. {monthly_fee:.2f}")
        print(f"Already Paid: Rs. {already_paid:.2f}")
        print(f"Pending Fee: Rs. {pending:.2f}")

        if pending <= 0:
            print("This month's fee is already fully paid.")
            return

        amount = get_float("Enter Payment Amount: ", minimum=0.01)
        if amount > pending:
            print("Payment cannot exceed the pending fee.")
            return

        self.payments.setdefault(student_id, {})
        self.payments[student_id][month] = already_paid + amount
        print("Payment recorded successfully.")

    def pending_fees(self):
        month = input("Enter Month (YYYY-MM): ").strip()
        if not valid_month(month):
            print("Invalid month. Use YYYY-MM.")
            return

        if not self.students:
            print("No student records found.")
            return

        print(f"\n--- PENDING FEES FOR {month} ---")
        any_allocated = False

        for student_id, details in sorted(self.students.items()):
            room_id = find_student_room(student_id, self.rooms)
            if room_id is None:
                continue

            any_allocated = True
            fee = self.rooms[room_id]["monthly_fee"]
            paid = self.payments.get(student_id, {}).get(month, 0.0)
            pending = max(0.0, fee - paid)
            status = "Paid" if pending == 0 else "Unpaid / Partially Paid"

            print(
                f"{student_id} | {details['name']} | Room: {room_id} | "
                f"Paid: Rs. {paid:.2f} | Pending: Rs. {pending:.2f} | {status}"
            )

        if not any_allocated:
            print("No students have been allocated rooms.")

    def total_fee_collection(self):
        month = input("Enter Month (YYYY-MM): ").strip()
        if not valid_month(month):
            print("Invalid month. Use YYYY-MM.")
            return

        total = sum(
            monthly.get(month, 0.0)
            for monthly in self.payments.values()
        )
        print(f"Total Fee Collection for {month}: Rs. {total:.2f}")

    def room_analytics(self):
        total_capacity = sum(
            room["capacity"] for room in self.rooms.values()
        )
        total_occupied = sum(
            len(room["student_ids"]) for room in self.rooms.values()
        )

        if total_capacity == 0:
            print("No rooms available.")
            return

        occupancy = total_occupied / total_capacity * 100
        occupied_by_type = {}

        for room in self.rooms.values():
            room_type = room["room_type"]
            occupied_by_type[room_type] = (
                occupied_by_type.get(room_type, 0) + len(room["student_ids"])
            )

        print(f"Total Capacity: {total_capacity}")
        print(f"Occupied Beds: {total_occupied}")
        print(f"Occupancy Percentage: {occupancy:.2f}%")

        if occupied_by_type and max(occupied_by_type.values()) > 0:
            most_occupied_type = max(
                occupied_by_type, key=occupied_by_type.get
            )
            print(
                "Most Occupied Room Type:",
                most_occupied_type,
                f"({occupied_by_type[most_occupied_type]} students)"
            )
        else:
            print("Most Occupied Room Type: No occupied rooms")


# ============================================================
# PART D - REPORTS AND DATA MANAGEMENT
# ============================================================

class HostelRecords:
    def __init__(self, students, rooms, payments):
        self.students = students
        self.rooms = rooms
        self.payments = payments

    def save_students(self):
        with STUDENTS_FILE.open("w", newline="", encoding="utf-8") as file:
            fieldnames = [
                "student_id", "name", "department", "year", "contact"
            ]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for student_id, details in sorted(self.students.items()):
                writer.writerow({
                    "student_id": student_id,
                    **details
                })

        print("Student details saved in students.csv.")

    def save_rooms(self):
        with ROOMS_FILE.open("w", encoding="utf-8") as file:
            json.dump(self.rooms, file, indent=4)
        print("Room details saved in rooms.json.")

    def save_payments(self):
        with PAYMENTS_FILE.open("w", encoding="utf-8") as file:
            json.dump(self.payments, file, indent=4)
        print("Payment records saved in payments.json.")

    def save_all(self):
        self.save_students()
        self.save_rooms()
        self.save_payments()

    def load_records(self):
        loaded_students = {}
        loaded_rooms = {}
        loaded_payments = {}

        try:
            if STUDENTS_FILE.exists():
                with STUDENTS_FILE.open(
                    "r", newline="", encoding="utf-8-sig"
                ) as file:
                    reader = csv.DictReader(file)
                    for row in reader:
                        student_id = (row.get("student_id") or "").strip()
                        if student_id:
                            loaded_students[student_id] = {
                                "name": row.get("name", ""),
                                "department": row.get("department", ""),
                                "year": row.get("year", ""),
                                "contact": row.get("contact", "")
                            }

            if ROOMS_FILE.exists():
                with ROOMS_FILE.open("r", encoding="utf-8") as file:
                    raw_rooms = json.load(file)

                for room_id, room in raw_rooms.items():
                    capacity = int(room["capacity"])
                    monthly_fee = float(room["monthly_fee"])
                    student_ids = list(room.get("student_ids", []))

                    if capacity < 1 or monthly_fee < 0:
                        raise ValueError(f"Invalid room values for {room_id}.")
                    if len(student_ids) > capacity:
                        raise ValueError(f"Room {room_id} exceeds its capacity.")

                    loaded_rooms[room_id] = {
                        "room_type": str(room["room_type"]),
                        "capacity": capacity,
                        "monthly_fee": monthly_fee,
                        "student_ids": student_ids
                    }

            if PAYMENTS_FILE.exists():
                with PAYMENTS_FILE.open("r", encoding="utf-8") as file:
                    raw_payments = json.load(file)

                for student_id, monthly in raw_payments.items():
                    loaded_payments[student_id] = {
                        month: float(amount)
                        for month, amount in monthly.items()
                    }

            # Validate allocations: each student may occupy only one room.
            allocated_students = []
            for room in loaded_rooms.values():
                for student_id in room["student_ids"]:
                    if student_id not in loaded_students:
                        raise ValueError(
                            f"Room contains unknown student ID: {student_id}"
                        )
                    allocated_students.append(student_id)

            if len(allocated_students) != len(set(allocated_students)):
                raise ValueError("A student is allocated to more than one room.")

            self.students.clear()
            self.students.update(loaded_students)
            self.rooms.clear()
            self.rooms.update(loaded_rooms)
            self.payments.clear()
            self.payments.update(loaded_payments)

            print("Previous records loaded successfully.")

        except FileNotFoundError:
            print("One or more data files were not found.")
        except (json.JSONDecodeError, csv.Error, KeyError, TypeError, ValueError) as error:
            print("Could not load records:", error)

    def generate_reports(self):
        print("\n========== HOSTELHUB REPORT ==========")
        print("Total Students:", len(self.students))
        print("Total Rooms:", len(self.rooms))

        total_capacity = sum(
            room["capacity"] for room in self.rooms.values()
        )
        occupied = sum(
            len(room["student_ids"]) for room in self.rooms.values()
        )
        vacant = total_capacity - occupied
        occupancy = occupied / total_capacity * 100 if total_capacity else 0

        print("Total Bed Capacity:", total_capacity)
        print("Occupied Beds:", occupied)
        print("Vacant Beds:", vacant)
        print(f"Occupancy Percentage: {occupancy:.2f}%")

        total_collection = sum(
            amount
            for monthly in self.payments.values()
            for amount in monthly.values()
        )
        print(f"Total Fee Collection: Rs. {total_collection:.2f}")

        print("\n--- Room-wise Report ---")
        for room_id, room in sorted(self.rooms.items()):
            print(
                f"Room: {room_id} | Type: {room['room_type']} | "
                f"Occupied: {len(room['student_ids'])}/{room['capacity']} | "
                f"Fee: Rs. {room['monthly_fee']:.2f}"
            )

        print("======================================")

    def export_report_csv(self):
        report_file = BASE_DIR / "hostel_report.csv"
        with report_file.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "Room ID", "Room Type", "Capacity", "Occupied",
                "Vacant", "Monthly Fee"
            ])
            for room_id, room in sorted(self.rooms.items()):
                occupied = len(room["student_ids"])
                writer.writerow([
                    room_id,
                    room["room_type"],
                    room["capacity"],
                    occupied,
                    room["capacity"] - occupied,
                    room["monthly_fee"]
                ])
        print("Room report exported to hostel_report.csv.")


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_integer(prompt, minimum=None):
    while True:
        try:
            value = int(input(prompt))
            if minimum is not None and value < minimum:
                print(f"Enter a value greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid whole number.")


def get_float(prompt, minimum=None):
    while True:
        try:
            value = float(input(prompt))
            if minimum is not None and value < minimum:
                print(f"Enter a value greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def valid_month(month):
    if len(month) != 7 or month[4] != "-":
        return False
    year_text, month_text = month.split("-")
    return (
        len(year_text) == 4
        and year_text.isdigit()
        and month_text.isdigit()
        and 1 <= int(month_text) <= 12
    )


def find_student_room(student_id, rooms):
    for room_id, room in rooms.items():
        if student_id in room["student_ids"]:
            return room_id
    return None


# ============================================================
# MAIN PROGRAM - ONE SHARED DATA STORE FOR ALL FOUR PARTS
# ============================================================

def main():
    students = {}
    rooms = {}
    payments = {}

    student_manager = StudentManagement(students)
    room_manager = RoomManagement(rooms, students)
    fee_manager = FeeManagement(students, rooms, payments)
    records = HostelRecords(students, rooms, payments)

    # Load existing data when the program starts.
    records.load_records()

    while True:
        print("\n========== HOSTELHUB ==========")
        print("1. Student Management (Part A)")
        print("2. Room Allocation (Part B)")
        print("3. Fee Management and Analytics (Part C)")
        print("4. Reports and Data Management (Part D)")
        print("5. Save All Records")
        print("6. Exit")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            while True:
                print("\n--- STUDENT MANAGEMENT ---")
                print("1. Add Student")
                print("2. Display All Students")
                print("3. Search Student by ID or Name")
                print("4. Update Student")
                print("5. Delete Student")
                print("6. Department-wise Students")
                print("7. Back to Main Menu")

                option = input("Enter choice: ").strip()

                if option == "1":
                    student_manager.add_student()
                elif option == "2":
                    student_manager.display_students()
                elif option == "3":
                    student_manager.search_student()
                elif option == "4":
                    student_manager.update_student()
                elif option == "5":
                    student_manager.delete_student(rooms, payments)
                elif option == "6":
                    student_manager.department_wise_students(rooms)
                elif option == "7":
                    break
                else:
                    print("Invalid choice.")

                if option in {"1", "4", "5"}:
                    records.save_all()

        elif choice == "2":
            while True:
                print("\n--- ROOM ALLOCATION ---")
                print("1. Add Room")
                print("2. Allocate Room to Student")
                print("3. Check Room Availability")
                print("4. Transfer Student")
                print("5. Display Vacant and Occupied Rooms")
                print("6. Back to Main Menu")

                option = input("Enter choice: ").strip()

                if option == "1":
                    room_manager.add_room()
                elif option == "2":
                    room_manager.allocate_room()
                elif option == "3":
                    room_manager.check_room_availability()
                elif option == "4":
                    room_manager.transfer_student()
                elif option == "5":
                    room_manager.display_rooms()
                elif option == "6":
                    break
                else:
                    print("Invalid choice.")

                if option in {"1", "2", "4"}:
                    records.save_all()

        elif choice == "3":
            while True:
                print("\n--- FEE MANAGEMENT AND ANALYTICS ---")
                print("1. Record Monthly Fee Payment")
                print("2. Calculate Pending Fees and Identify Unpaid Students")
                print("3. Calculate Total Fee Collection")
                print("4. Room Occupancy Analytics")
                print("5. Back to Main Menu")

                option = input("Enter choice: ").strip()

                if option == "1":
                    fee_manager.record_payment()
                    records.save_all()
                elif option == "2":
                    fee_manager.pending_fees()
                elif option == "3":
                    fee_manager.total_fee_collection()
                elif option == "4":
                    fee_manager.room_analytics()
                elif option == "5":
                    break
                else:
                    print("Invalid choice.")

        elif choice == "4":
            while True:
                print("\n--- REPORTS AND DATA MANAGEMENT ---")
                print("1. Save Student Details in CSV")
                print("2. Save Room Allocation Records in JSON")
                print("3. Save Fee Payment Records")
                print("4. Load Previous Records")
                print("5. Generate Occupancy and Fee Reports")
                print("6. Export Room Report to CSV")
                print("7. Back to Main Menu")

                option = input("Enter choice: ").strip()

                if option == "1":
                    records.save_students()
                elif option == "2":
                    records.save_rooms()
                elif option == "3":
                    records.save_payments()
                elif option == "4":
                    records.load_records()
                elif option == "5":
                    records.generate_reports()
                elif option == "6":
                    records.export_report_csv()
                elif option == "7":
                    break
                else:
                    print("Invalid choice.")

        elif choice == "5":
            records.save_all()

        elif choice == "6":
            records.save_all()
            print("All records saved. Thank you for using HostelHub!")
            break

        else:
            print("Invalid choice. Please select 1 to 6.")


if __name__ == "__main__":
    main()
