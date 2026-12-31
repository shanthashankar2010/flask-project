
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import mysql.connector
import os

app = Flask(__name__)
CORS(app)


# MySQL Database Connection
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "student_db")
    )


# Home Page
@app.route("/")
def home():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Management System</title>
        <style>
            body {
                font-family: Arial;
                margin: 40px;
                background: #f4f6f9;
            }
            h1 { color: #243b55; }
            input {
                padding: 10px;
                margin: 5px;
            }
            button {
                padding: 10px 15px;
                cursor: pointer;
            }
            table {
                border-collapse: collapse;
                width: 100%;
                margin-top: 20px;
                background: white;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }
            th {
                background: #243b55;
                color: white;
            }
        </style>
    </head>
    <body>

        <h1>Student Management System</h1>

        <h3>Add Student</h3>

        <form id="studentForm">
            <input id="name" placeholder="Student Name" required>
            <input id="email" type="email" placeholder="Email" required>
            <input id="age" type="number" placeholder="Age" required>
            <input id="department" placeholder="Department" required>
            <button type="submit">Add Student</button>
        </form>

        <h3>Student Records</h3>

        <button onclick="loadStudents()">Refresh Records</button>

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Age</th>
                    <th>Department</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody id="studentList"></tbody>
        </table>

        <script>

        async function loadStudents() {
            const response = await fetch('/api/students');
            const students = await response.json();

            document.getElementById('studentList').innerHTML =
                students.map(s => `
                <tr>
                    <td>${s.id}</td>
                    <td>${s.name}</td>
                    <td>${s.email}</td>
                    <td>${s.age}</td>
                    <td>${s.department}</td>
                    <td>
                        <button onclick="editStudent(${s.id})">Edit</button>
                        <button onclick="deleteStudent(${s.id})">Delete</button>
                    </td>
                </tr>
                `).join('');
        }

        document.getElementById('studentForm')
        .addEventListener('submit', async function(e) {

            e.preventDefault();

            const student = {
                name: document.getElementById('name').value,
                email: document.getElementById('email').value,
                age: Number(document.getElementById('age').value),
                department: document.getElementById('department').value
            };

            const response = await fetch('/api/students', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(student)
            });

            const result = await response.json();

            if (!response.ok) {
                alert(result.error);
                return;
            }

            this.reset();
            loadStudents();
        });

        async function editStudent(id) {
            const name = prompt("Enter new student name:");
            if (name === null) return;

            const email = prompt("Enter new email:");
            if (email === null) return;

            const age = prompt("Enter new age:");
            if (age === null) return;

            const department = prompt("Enter new department:");
            if (department === null) return;

            const response = await fetch('/api/students/' + id, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    name, email,
                    age: Number(age),
                    department
                })
            });

            const result = await response.json();

            if (!response.ok) {
                alert(result.error);
                return;
            }

            loadStudents();
        }

        async function deleteStudent(id) {
            if (!confirm("Are you sure you want to delete this student?"))
                return;

            const response = await fetch('/api/students/' + id, {
                method: 'DELETE'
            });

            const result = await response.json();

            if (!response.ok) {
                alert(result.error);
                return;
            }

            loadStudents();
        }

        loadStudents();

        </script>

    </body>
    </html>
    """)


# READ: Get All Students
@app.route("/api/students", methods=["GET"])
def get_students():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(students)


# CREATE: Add Student
@app.route("/api/students", methods=["POST"])
def add_student():

    data = request.get_json()

    required = ["name", "email", "age", "department"]

    if not data or any(not data.get(k) for k in required):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """INSERT INTO students
        (name, email, age, department)
        VALUES (%s, %s, %s, %s)""",
        (data["name"], data["email"],
         data["age"], data["department"])
    )

    conn.commit()

    new_id = cursor.lastrowid

    cursor.close()
    conn.close()

    return jsonify({
        "message": "Student added successfully",
        "id": new_id
    }), 201


# UPDATE: Update Student
@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):

    data = request.get_json()

    required = ["name", "email", "age", "department"]

    if not data or any(not data.get(k) for k in required):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """UPDATE students
        SET name=%s, email=%s, age=%s, department=%s
        WHERE id=%s""",
        (data["name"], data["email"],
         data["age"], data["department"], student_id)
    )

    conn.commit()
    changed = cursor.rowcount

    cursor.close()
    conn.close()

    if changed == 0:
        return jsonify({"error": "Student not found or no changes made"}), 404

    return jsonify({"message": "Student updated successfully"})


# DELETE: Delete Student
@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (student_id,)
    )

    conn.commit()
    deleted = cursor.rowcount

    cursor.close()
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student deleted successfully"})


# Start Flask Server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=True)
