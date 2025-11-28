"""
ML-Enhanced Flask API for Nutritional Assistant
Integrates trained ML models for personalized predictions
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
import numpy as np
import os

app = Flask(__name__)
CORS(app)

class MLNutritionPredictor:
    """Load and use ML models for predictions"""
    
    def __init__(self, models_dir='models'):
        self.models_dir = models_dir
        self.models_loaded = False
        self.load_models()
    
    def load_models(self):
        """Load all trained models and preprocessors"""
        try:
            # Load models
            self.weight_model = joblib.load(f'{self.models_dir}/weight_change_model.pkl')
            self.adherence_model = joblib.load(f'{self.models_dir}/adherence_model.pkl')
            self.goal_model = joblib.load(f'{self.models_dir}/goal_achievement_model.pkl')
            self.calorie_model = joblib.load(f'{self.models_dir}/calories_model.pkl')
            self.timeline_model = joblib.load(f'{self.models_dir}/timeline_model.pkl')
            
            # Load scalers
            self.weight_scaler = joblib.load(f'{self.models_dir}/weight_change_scaler.pkl')
            self.adherence_scaler = joblib.load(f'{self.models_dir}/adherence_scaler.pkl')
            self.goal_scaler = joblib.load(f'{self.models_dir}/goal_achievement_scaler.pkl')
            self.calorie_scaler = joblib.load(f'{self.models_dir}/calories_scaler.pkl')
            self.timeline_scaler = joblib.load(f'{self.models_dir}/timeline_scaler.pkl')
            
            # Load encoders
            self.gender_encoder = joblib.load(f'{self.models_dir}/gender_encoder.pkl')
            self.diet_encoder = joblib.load(f'{self.models_dir}/diet_preference_encoder.pkl')
            
            # Load feature info
            self.feature_info = joblib.load(f'{self.models_dir}/feature_info.pkl')
            self.base_features = self.feature_info['base_features']
            
            self.models_loaded = True
            print("✓ ML models loaded successfully")
            
        except FileNotFoundError as e:
            print(f"⚠ ML models not found: {e}")
            print("  Run 'python train_model.py' first to train models")
            self.models_loaded = False
    
    def prepare_input(self, user_data):
        """Prepare user input for ML models"""
        
        # Encode categorical variables
        gender_encoded = self.gender_encoder.transform([user_data['gender']])[0]
        diet_encoded = self.diet_encoder.transform([user_data['diet_preference']])[0]
        
        # Calculate derived features
        bmi_initial = user_data['weight'] / (user_data['height']/100) ** 2
        weight_to_lose_pct = ((user_data['target_weight'] - user_data['weight']) / 
                              user_data['weight'] * 100)
        
        # Create feature dictionary
        features = {
            'age': user_data['age'],
            'gender_encoded': gender_encoded,
            'height_cm': user_data['height'],
            'initial_weight_kg': user_data['weight'],
            'target_weight_kg': user_data['target_weight'],
            'activity_level': user_data['activity_level'],
            'diet_preference_encoded': diet_encoded,
            'has_diabetes': 1 if 'Diabetes' in user_data.get('conditions', []) else 0,
            'has_hypertension': 1 if 'Hypertension' in user_data.get('conditions', []) else 0,
            'has_heart_disease': 1 if 'Heart Disease' in user_data.get('conditions', []) else 0,
            'sleep_hours': user_data.get('sleep_hours', 7),
            'stress_level': user_data.get('stress_level', 5),
            'bmi_initial': bmi_initial,
            'weight_to_lose_pct': weight_to_lose_pct
        }
        
        return pd.DataFrame([features])[self.base_features]
    
    def predict_all(self, user_data):
        """Make predictions using all models"""
        
        if not self.models_loaded:
            return None
        
        # Prepare input
        X = self.prepare_input(user_data)
        
        # Make predictions
        predictions = {}
        
        # Weight change prediction
        X_scaled = self.weight_scaler.transform(X)
        predictions['weekly_weight_change'] = float(self.weight_model.predict(X_scaled)[0])
        
        # Adherence prediction
        X_scaled = self.adherence_scaler.transform(X)
        predictions['adherence_rate'] = float(self.adherence_model.predict(X_scaled)[0])
        
        # Goal achievement prediction
        X_scaled = self.goal_scaler.transform(X)
        predictions['goal_achievement_prob'] = float(self.goal_model.predict_proba(X_scaled)[0][1])
        predictions['will_achieve_goal'] = bool(self.goal_model.predict(X_scaled)[0])
        
        # Calorie prediction
        X_scaled = self.calorie_scaler.transform(X)
        predictions['predicted_calories'] = int(self.calorie_model.predict(X_scaled)[0])
        
        # Timeline prediction
        X_scaled = self.timeline_scaler.transform(X)
        predictions['predicted_timeline_weeks'] = int(self.timeline_model.predict(X_scaled)[0])
        
        return predictions

class NutritionalCalculator:
    """Calculate nutritional plans (fallback for when ML models not available)"""
    
    @staticmethod
    def calculate_bmr(age, gender, height, weight):
        if gender == 'male':
            bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
        return bmr
    
    @staticmethod
    def calculate_tdee(bmr, activity_level):
        return bmr * activity_level
    
    @staticmethod
    def calculate_target_calories(tdee, weight_diff, timeline):
        weekly_goal = abs(weight_diff) / timeline
        daily_calorie_adjustment = (weekly_goal * 7700) / 7
        
        if weight_diff < 0:
            target = max(tdee - daily_calorie_adjustment, 1200)
        else:
            target = tdee + daily_calorie_adjustment
        
        return target
    
    @staticmethod
    def calculate_macros(target_calories):
        return {
            'protein': round((target_calories * 0.30) / 4),
            'carbs': round((target_calories * 0.40) / 4),
            'fats': round((target_calories * 0.30) / 9)
        }

class MealPlanner:
    """Generate meal plans"""
    
    MEAL_OPTIONS = {
        'breakfast': [
            'Akara (bean cakes) with pap (ogi)',
            'Moi moi with bread and eggs',
            'Yam porridge with vegetables',
            'Plantain and scrambled eggs',
            'Oatmeal with local fruits (banana, papaya)',
            'Bread with egg sauce and avocado'
        ],
        'lunch': [
            'Jollof rice with grilled chicken and salad',
            'Ofada rice with ayamase (designer stew)',
            'Fried rice with grilled fish and plantain',
            'Beans and plantain with fish stew',
            'Coconut rice with vegetable sauce',
            'Tuwo shinkafa with miyan kuka'
        ],
        'dinner': [
            'Efo riro (vegetable soup) with poundo yam',
            'Egusi soup with wheat fufu',
            'Okra soup with eba (garri)',
            'Banga soup with starch',
            'Edikang ikong with semovita',
            'Pepper soup with catfish and yam'
        ],
        'snacks': [
            'Roasted groundnuts (30g)',
            'Fresh fruits (mango, orange, watermelon)',
            'Coconut chips',
            'Tiger nuts (aya)',
            'Roasted plantain chips',
            'Zobo drink with dates'
        ]
    }
    
    @classmethod
    def generate_meal_plan(cls, target_calories, allergies, diet_preference):
        meal_plan = []
        meal_distribution = {
            'breakfast': 0.25,
            'lunch': 0.35,
            'dinner': 0.30,
            'snacks': 0.10
        }
        
        for meal_type, percentage in meal_distribution.items():
            options = cls.MEAL_OPTIONS[meal_type]
            filtered_options = cls._filter_options(options, allergies, diet_preference)
            
            meal_plan.append({
                'meal': meal_type.capitalize(),
                'calories': round(target_calories * percentage),
                'options': filtered_options[:3]
            })
        
        return meal_plan
    
    @staticmethod
    def _filter_options(options, allergies, diet_preference):
        filtered = []
        for option in options:
            option_lower = option.lower()
            
            # Filter by allergies
            skip = False
            if 'Dairy' in allergies and any(word in option_lower for word in ['milk', 'cheese']):
                skip = True
            if 'Gluten' in allergies and any(word in option_lower for word in ['wheat', 'bread', 'semovita', 'pasta']):
                skip = True
            if 'Nuts' in allergies and any(word in option_lower for word in ['groundnut', 'nuts', 'tiger nut', 'coconut']):
                skip = True
            if 'Eggs' in allergies and 'egg' in option_lower:
                skip = True
            if 'Shellfish' in allergies and any(word in option_lower for word in ['fish', 'shrimp', 'catfish']):
                skip = True
            if 'Soy' in allergies and any(word in option_lower for word in ['soy', 'moi moi']):
                skip = True
            
            # Filter by diet preference
            if diet_preference == 'vegetarian':
                if any(meat in option_lower for meat in ['chicken', 'beef', 'fish', 'turkey', 'catfish', 'goat', 'cow']):
                    skip = True
            elif diet_preference == 'vegan':
                if any(item in option_lower for item in ['chicken', 'beef', 'fish', 'turkey', 'egg', 'catfish', 'goat', 'cow', 'cheese', 'milk']):
                    skip = True
            elif diet_preference == 'keto':
                if any(item in option_lower for item in ['rice', 'yam', 'plantain', 'eba', 'garri', 'fufu', 'semovita', 'starch', 'pap', 'bread', 'tuwo']):
                    skip = True
            
            if not skip:
                filtered.append(option)
        
        return filtered if filtered else ['Consult a nutritionist for custom options']

class ExercisePlanner:
    """Generate exercise plans"""
    
    @staticmethod
    def generate_exercise_plan(activity_level, is_weight_loss):
        activity_level = float(activity_level)
        
        if activity_level < 1.375:
            return [
                {'day': 'Mon/Wed/Fri', 'activity': 'Brisk walking', 'duration': '30 mins', 'intensity': 'Moderate'},
                {'day': 'Tue/Thu', 'activity': 'Strength training', 'duration': '20 mins', 'intensity': 'Light'},
                {'day': 'Weekend', 'activity': 'Yoga or stretching', 'duration': '20 mins', 'intensity': 'Light'}
            ]
        elif activity_level < 1.55:
            return [
                {'day': 'Mon/Wed/Fri', 'activity': 'Cardio (running/cycling)' if is_weight_loss else 'Strength training', 'duration': '40 mins', 'intensity': 'Moderate'},
                {'day': 'Tue/Thu', 'activity': 'Circuit training', 'duration': '30 mins', 'intensity': 'Moderate'},
                {'day': 'Weekend', 'activity': 'Active recovery', 'duration': '30 mins', 'intensity': 'Light'}
            ]
        else:
            return [
                {'day': 'Mon/Wed/Fri', 'activity': 'HIIT training', 'duration': '45 mins', 'intensity': 'High'},
                {'day': 'Tue/Thu/Sat', 'activity': 'Strength training', 'duration': '50 mins', 'intensity': 'High'},
                {'day': 'Sunday', 'activity': 'Active recovery', 'duration': '30 mins', 'intensity': 'Light'}
            ]

# Initialize ML predictor
ml_predictor = MLNutritionPredictor()

@app.route('/api/generate-plan', methods=['POST'])
def generate_plan():
    """Generate personalized nutritional plan with ML predictions"""
    try:
        data = request.json
        
        # Extract user data
        user_input = {
            'age': int(data['age']),
            'gender': data['gender'],
            'height': float(data['height']),
            'weight': float(data['weight']),
            'target_weight': float(data['targetWeight']),
            'activity_level': float(data['activityLevel']),
            'timeline': int(data.get('timeline', 12)),
            'conditions': data.get('conditions', []),
            'allergies': data.get('allergies', []),
            'diet_preference': data.get('dietPreference', 'none'),
            'sleep_hours': float(data.get('sleepHours', 7)),
            'stress_level': int(data.get('stressLevel', 5))
        }
        
        # Calculate basic metrics
        calc = NutritionalCalculator()
        bmr = calc.calculate_bmr(user_input['age'], user_input['gender'], 
                                 user_input['height'], user_input['weight'])
        tdee = calc.calculate_tdee(bmr, user_input['activity_level'])
        weight_diff = user_input['target_weight'] - user_input['weight']
        
        # Use ML predictions if available
        if ml_predictor.models_loaded:
            ml_predictions = ml_predictor.predict_all(user_input)
            
            # Use ML-predicted calories
            target_calories = ml_predictions['predicted_calories']
            timeline = ml_predictions['predicted_timeline_weeks']
            
            # Add ML insights to response
            ml_insights = {
                'predicted_weekly_change': round(ml_predictions['weekly_weight_change'], 3),
                'predicted_adherence': round(ml_predictions['adherence_rate'] * 100, 1),
                'success_probability': round(ml_predictions['goal_achievement_prob'] * 100, 1),
                'recommended_timeline': ml_predictions['predicted_timeline_weeks'],
                'ml_enabled': True
            }
            print("was used")
        else:
            # Fallback to rule-based calculation
            target_calories = calc.calculate_target_calories(tdee, weight_diff, user_input['timeline'])
            timeline = user_input['timeline']
            ml_insights = {'ml_enabled': False}
        
        # Calculate macros
        macros = calc.calculate_macros(target_calories)
        
        # Generate meal and exercise plans
        meal_plan = MealPlanner.generate_meal_plan(
            target_calories, 
            user_input['allergies'], 
            user_input['diet_preference']
        )
        
        exercise_plan = ExercisePlanner.generate_exercise_plan(
            user_input['activity_level'],
            weight_diff < 0
        )
        
        # Prepare response
        response = {
            'bmr': round(bmr),
            'tdee': round(tdee),
            'target_calories': round(target_calories),
            'macros': macros,
            'weight_diff': weight_diff,
            'is_weight_loss': weight_diff < 0,
            'timeline_weeks': timeline,
            'meal_plan': meal_plan,
            'exercise_plan': exercise_plan,
            'ml_insights': ml_insights
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Nutritional Assistant API is running',
        'ml_models_loaded': ml_predictor.models_loaded
    }), 200

@app.route('/api/ml-status', methods=['GET'])
def ml_status():
    """Check ML models status"""
    if ml_predictor.models_loaded:
        return jsonify({
            'ml_enabled': True,
            'models': [
                'weight_change_predictor',
                'adherence_predictor',
                'goal_achievement_classifier',
                'calorie_predictor',
                'timeline_predictor'
            ]
        }), 200
    else:
        return jsonify({
            'ml_enabled': False,
            'message': 'ML models not loaded. Run train_model.py to train models.'
        }), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')