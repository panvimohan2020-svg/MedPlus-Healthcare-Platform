from flask import Flask, Blueprint, render_template, url_for, request, jsonify
from app.database.prescriptions_db import get_prescriptions_db

health_records_bp = Blueprint('health_records_bp', __name__)


    


@health_records_bp.route("/search_patient", methods=['GET',"POST"])
def search_patient():
    data = request.get_json()
    query = data.get("query", "").strip().lower()

    
    db=get_prescriptions_db()

    # Search by patient_id or name
    try:

        patients=db.execute("""
            SELECT * FROM patients
            WHERE LOWER(patient_id) = ? OR LOWER(name) = ?
        """, (query, query)).fetchone()
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        db.close()

    if patients:
        return jsonify({
            "id": patients["patient_id"],
            "name": patients["name"],
            "age": patients["age"],
            "gender": patients["gender"],
            "history": patients["medical_history"].split(","),
            "prescriptions": patients["prescriptions"].split(",")
        })
    else:
        return jsonify({"error": "No patient found"}), 404
    return render_template('cards/health_records.html')