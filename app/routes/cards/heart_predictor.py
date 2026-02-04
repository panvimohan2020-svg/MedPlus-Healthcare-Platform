from flask import Blueprint, render_template, request, jsonify
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

heart_bp = Blueprint('heart_bp', __name__)


def get_heart_model():
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    
    X_sample = np.random.rand(100, 13)
    y_sample = np.random.randint(0, 2, 100)
    model.fit(X_sample, y_sample)
    return model

heart_model = get_heart_model()

@heart_bp.route('/heart-predictor', methods=['GET', 'POST'])
def heart_predictor():
    if request.method == 'POST':
        try:
           
            age = float(request.form.get('age', 0))
            sex = int(request.form.get('sex', 0))
            cp = int(request.form.get('cp', 0))
            trestbps = float(request.form.get('trestbps', 0))
            chol = float(request.form.get('chol', 0))
            fbs = int(request.form.get('fbs', 0))
            restecg = int(request.form.get('restecg', 0))
            thalach = float(request.form.get('thalach', 0))
            exang = int(request.form.get('exang', 0))
            oldpeak = float(request.form.get('oldpeak', 0))
            slope = int(request.form.get('slope', 0))
            ca = int(request.form.get('ca', 0))
            thal = int(request.form.get('thal', 0))
            
            input_data = np.array([[age, sex, cp, trestbps, chol, fbs, restecg, 
                                   thalach, exang, oldpeak, slope, ca, thal]])
            
            
            prediction = heart_model.predict(input_data)[0]
            probability = heart_model.predict_proba(input_data)[0]
            
           
            risk_level = "High" if prediction == 1 else "Low"
            risk_percentage = probability[1] * 100
            
            recommendations = []
            if prediction == 1:
                recommendations = [
                    "Consult a cardiologist immediately",
                    "Maintain a heart-healthy diet low in saturated fats",
                    "Exercise regularly (30 minutes daily)",
                    "Monitor blood pressure daily",
                    "Quit smoking if applicable",
                    "Reduce stress through meditation or yoga",
                    "Take prescribed medications regularly"
                ]
            else:
                recommendations = [
                    "Maintain current healthy lifestyle",
                    "Regular health checkups every 6 months",
                    "Continue balanced diet and exercise",
                    "Monitor cholesterol levels annually",
                    "Stay hydrated and maintain healthy weight"
                ]
            
            return render_template('cards/heart_predictor.html', 
                                 prediction=True,
                                 risk_level=risk_level,
                                 risk_percentage=round(risk_percentage, 2),
                                 recommendations=recommendations)
        
        except Exception as e:
            return render_template('cards/heart_predictor.html', 
                                 error=f"Error processing data: {str(e)}")
    
    return render_template('cards/heart_predictor.html')