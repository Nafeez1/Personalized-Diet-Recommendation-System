"""
Personalized Diet Recommendation System
Backend Flask Application with BMI-based AI Logic
"""

from flask import Flask, render_template, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# Database file path
DB_FILE = 'diet.db'

def init_database():
    """Initialize SQLite database and create users table if not exists"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create users table to store input data and BMI
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            age INTEGER NOT NULL,
            height REAL NOT NULL,
            weight REAL NOT NULL,
            goal TEXT NOT NULL,
            bmi REAL NOT NULL,
            bmi_category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized: {DB_FILE}")

def calculate_bmi(weight_kg, height_cm):
    """
    Calculate Body Mass Index (BMI)
    Formula: BMI = weight (kg) / (height (m))^2
    """
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 2)

def classify_bmi(bmi):
    """
    AI Rule-based Logic: Classify BMI into categories
    - BMI < 18.5 → Underweight
    - 18.5 ≤ BMI < 25 → Normal
    - BMI ≥ 25 → Overweight
    """
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 25:
        return "Normal"
    else:  # bmi >= 25
        return "Overweight"

def generate_diet_recommendation(bmi_category, goal, age):
    """
    AI Rule-based Decision Logic: Generate personalized diet recommendations
    Based on BMI category and user goal
    """
    recommendations = []
    
    # Base recommendations by BMI category
    if bmi_category == "Underweight":
        recommendations.append("📊 Your BMI indicates you are underweight.")
        recommendations.append("🍽️ **Diet Recommendations:**")
        recommendations.append("• Increase caloric intake with nutrient-dense foods")
        recommendations.append("• Include healthy fats: avocados, nuts, olive oil")
        recommendations.append("• Eat 5-6 smaller meals throughout the day")
        recommendations.append("• Focus on protein-rich foods: lean meats, eggs, dairy")
        recommendations.append("• Add complex carbohydrates: whole grains, sweet potatoes")
        
        if goal == "weight gain":
            recommendations.append("\n✅ Your goal aligns with your BMI status.")
            recommendations.append("• Aim for 300-500 extra calories per day")
            recommendations.append("• Include protein shakes or smoothies")
        elif goal == "weight loss":
            recommendations.append("\n⚠️ Caution: Weight loss is not recommended for underweight individuals.")
            recommendations.append("• Consult a healthcare professional before proceeding")
        else:
            recommendations.append("\n💡 Focus on healthy weight gain to reach normal BMI range.")
    
    elif bmi_category == "Normal":
        recommendations.append("📊 Your BMI is within the healthy range.")
        recommendations.append("🍽️ **Diet Recommendations:**")
        recommendations.append("• Maintain balanced nutrition with all food groups")
        recommendations.append("• Follow a Mediterranean-style diet")
        recommendations.append("• Include fruits and vegetables (5-7 servings daily)")
        recommendations.append("• Lean proteins: fish, chicken, legumes")
        recommendations.append("• Whole grains: brown rice, quinoa, oats")
        recommendations.append("• Healthy fats in moderation")
        
        if goal == "weight loss":
            recommendations.append("\n💡 For gradual weight loss:")
            recommendations.append("• Create a moderate calorie deficit (200-300 calories)")
            recommendations.append("• Increase protein intake to preserve muscle mass")
            recommendations.append("• Reduce processed foods and added sugars")
        elif goal == "weight gain":
            recommendations.append("\n💡 For healthy weight gain:")
            recommendations.append("• Focus on muscle building through strength training")
            recommendations.append("• Increase protein and complex carbs")
            recommendations.append("• Avoid excessive unhealthy fats")
        else:
            recommendations.append("\n✅ Continue maintaining your current healthy lifestyle!")
    
    else:  # Overweight
        recommendations.append("📊 Your BMI indicates you are overweight.")
        recommendations.append("🍽️ **Diet Recommendations:**")
        recommendations.append("• Create a sustainable calorie deficit")
        recommendations.append("• Focus on whole, unprocessed foods")
        recommendations.append("• Increase fiber intake: vegetables, fruits, whole grains")
        recommendations.append("• Choose lean proteins: fish, chicken breast, tofu")
        recommendations.append("• Limit refined carbohydrates and sugars")
        recommendations.append("• Stay hydrated (8-10 glasses of water daily)")
        recommendations.append("• Practice portion control")
        
        if goal == "weight loss":
            recommendations.append("\n✅ Your goal aligns with your BMI status.")
            recommendations.append("• Aim for 1-2 lbs weight loss per week")
            recommendations.append("• Combine diet with regular exercise")
            recommendations.append("• Track your food intake")
        elif goal == "weight gain":
            recommendations.append("\n⚠️ Weight gain is not recommended for overweight individuals.")
            recommendations.append("• Focus on weight loss to improve health")
        else:
            recommendations.append("\n💡 Consider setting a weight loss goal for better health outcomes.")
    
    # Age-specific considerations
    if age < 18:
        recommendations.append("\n👶 **Note:** As a minor, consult with a healthcare provider or nutritionist.")
    elif age > 65:
        recommendations.append("\n👴 **Note:** Older adults may need adjusted protein and nutrient intake.")
    
    return "\n".join(recommendations)

def save_to_database(age, height, weight, goal, bmi, bmi_category):
    """Save user input and calculated BMI to SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO users (age, height, weight, goal, bmi, bmi_category)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (age, height, weight, goal, bmi, bmi_category))
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    """Process user input and return diet recommendation"""
    try:
        # Get form data
        age = int(request.form.get('age'))
        height = float(request.form.get('height'))
        weight = float(request.form.get('weight'))
        goal = request.form.get('goal')
        
        # Validate inputs
        if age < 1 or age > 120:
            return jsonify({'error': 'Please enter a valid age (1-120)'}), 400
        if height < 50 or height > 250:
            return jsonify({'error': 'Please enter a valid height (50-250 cm)'}), 400
        if weight < 10 or weight > 300:
            return jsonify({'error': 'Please enter a valid weight (10-300 kg)'}), 400
        if goal not in ['weight_loss', 'weight_gain', 'maintain']:
            return jsonify({'error': 'Invalid goal selected'}), 400
        
        # Calculate BMI
        bmi = calculate_bmi(weight, height)
        
        # Classify BMI using AI logic
        bmi_category = classify_bmi(bmi)
        
        # Generate diet recommendation using AI rule-based logic
        recommendation = generate_diet_recommendation(bmi_category, goal, age)
        
        # Save to database
        save_to_database(age, height, weight, goal, bmi, bmi_category)
        
        # Return results
        return jsonify({
            'success': True,
            'bmi': bmi,
            'bmi_category': bmi_category,
            'recommendation': recommendation
        })
    
    except ValueError as e:
        return jsonify({'error': 'Invalid input. Please enter numeric values.'}), 400
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

if __name__ == '__main__':
    # Initialize database on startup
    init_database()
    
    # Run Flask app
    print("Starting Personalized Diet Recommendation System...")
    print("Access the application at: http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
