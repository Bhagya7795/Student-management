import os
import csv
from io import StringIO
from flask import Flask, jsonify, request, Response
from flask_cors import CORS
import mysql.connector

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)


def get_db_connection():
    """Creates and returns a fresh, secure database connection every time an API is called."""
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Devdb@0220", 
        database="student_management",
        ssl_disabled=True 
    )

@app.route("/")
def index():
    return app.send_static_file("index.html")




# 1. GET /api/students -> Fetch all records
@app.route("/api/students", methods=["GET"])
def get_all_students():
    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, full_name, email, phone, course, enrolled_on FROM students ORDER BY id DESC")
        students = cursor.fetchall()
        
        for s in students:
            if s.get("enrolled_on"):
                s["enrolled_on"] = s["enrolled_on"].strftime("%Y-%m-%d")
                
        cursor.close()
        db.close()
        return jsonify(students), 200
    except Exception as e:
        print(f"ERROR IN GET /api/students: {str(e)}")
        if db and db.is_connected():
            db.close()
        return jsonify({"error": f"Database error: {str(e)}"}), 500


# 2. POST /api/students -> Create a student record
@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    course = data.get("course", "").strip()

    if not full_name or not email or not phone or not course:
        return jsonify({"error": "All fields are required"}), 400

    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        query = "INSERT INTO students (full_name, email, phone, course) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (full_name, email, phone, course))
        db.commit()
        
        cursor.close()
        db.close()
        return jsonify({"message": "Student created successfully"}), 201
    except mysql.connector.Error as err:
        if db and db.is_connected():
            db.rollback()
            db.close()
        print(f"DATABASE INSERT ERROR: {str(err)}")
        if err.errno == 1062:
            return jsonify({"error": "Email address is already registered."}), 400
        return jsonify({"error": f"Database error: {str(err)}"}), 500


# 3. PUT /api/students/<id> -> Update student details by ID
@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.json
    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    course = data.get("course", "").strip()

    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        query = "UPDATE students SET full_name = %s, email = %s, phone = %s, course = %s WHERE id = %s"
        cursor.execute(query, (full_name, email, phone, course, student_id))
        db.commit()
        
        cursor.close()
        db.close()
        return jsonify({"message": "Student updated successfully!"}), 200
    except Exception as e:
        if db and db.is_connected():
            db.rollback()
            db.close()
        return jsonify({"error": str(e)}), 500


# 4. DELETE /api/students/<id> -> Delete student record by ID
@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        query = "DELETE FROM students WHERE id = %s"
        cursor.execute(query, (student_id,))
        db.commit()
        
        cursor.close()
        db.close()
        return jsonify({"message": "Student deleted successfully"}), 200
    except Exception as e:
        if db and db.is_connected():
            db.rollback()
            db.close()
        return jsonify({"error": str(e)}), 500


# 5. GET /api/students/search -> Search student names or courses
@app.route("/api/students/search", methods=["GET"])
def search_students():
    search_query = request.args.get("q", "").strip()
    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        
        if not search_query:
            cursor.execute("SELECT id, full_name, email, phone, course, enrolled_on FROM students ORDER BY id DESC")
        else:
            search_pattern = f"%{search_query}%"
            query = "SELECT id, full_name, email, phone, course, enrolled_on FROM students WHERE full_name LIKE %s OR course LIKE %s ORDER BY id DESC"
            cursor.execute(query, (search_pattern, search_pattern))
            
        students = cursor.fetchall()
        for s in students:
            if s.get("enrolled_on"):
                s["enrolled_on"] = s["enrolled_on"].strftime("%Y-%m-%d")
                
        cursor.close()
        db.close()
        return jsonify(students), 200
    except Exception as e:
        if db and db.is_connected():
            db.close()
        return jsonify({"error": str(e)}), 500


# --- OPTIONAL FEATURES (DASHBOARD STATS & EXPORT CSV) ---
@app.route("/api/dashboard-data", methods=["GET"])
def get_dashboard_data():
    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        
        cursor.execute("SELECT COUNT(*) as total FROM students")
        total_count = cursor.fetchone()["total"]

        cursor.execute("SELECT course, COUNT(*) as count FROM students GROUP BY course")
        course_data = cursor.fetchall()

        cursor.close()
        db.close()
        return jsonify({"total": total_count, "courses": course_data}), 200
    except Exception as e:
        if db and db.is_connected():
            db.close()
        return jsonify({"total": 0, "courses": []}), 200


@app.route("/export-csv", methods=["GET"])
def export_csv():
    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, full_name, email, phone, course, enrolled_on FROM students")
        records = cursor.fetchall()

        si = StringIO()
        cw = csv.writer(si)
        cw.writerow(["ID", "Full Name", "Email", "Phone", "Course", "Enrolled On"])
        
        for r in records:
            enrolled = r["enrolled_on"].strftime("%Y-%m-%d") if r["enrolled_on"] else ""
            cw.writerow([r["id"], r["full_name"], r["email"], r["phone"], r["course"], enrolled])

        cursor.close()
        db.close()
        response = Response(si.getvalue(), mimetype="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=students_records.csv"
        return response
    except Exception as e:
        if db and db.is_connected():
            db.close()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(port=5000, debug=True)