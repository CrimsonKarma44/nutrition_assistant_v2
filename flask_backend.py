from flask import Flask, request, jsonify
from flask_cors import CORS
import math

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

class NutritionalCalculator:
    """Calculate nutritional plans based on user data"""
    
    @staticmethod
    def calculate_bmr(age, gender, height, weight):
        """Calculate Basal Metabolic Rate using Harris-Benedict equation"""
        if gender == 'male':
            bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
        return bmr
    
    @staticmethod
    def calculate_tdee(bmr, activity_level):
        """Calculate Total Daily Energy Expenditure"""
        return bmr * activity_level
    
    @staticmethod
    def calculate_target_calories(tdee, weight_diff, timeline):
        """Calculate target daily calories based on goals"""
        weekly_goal = abs(weight_diff) / timeline
        # 7700 calories = 1 kg
        daily_calorie_adjustment = (weekly_goal * 7700) / 7
        
        if weight_diff < 0:  # Weight loss
            target = max(tdee - daily_calorie_adjustment, 1200)
        else:  # Weight gain
            target = tdee + daily_calorie_adjustment
        
        return target
    
    @staticmethod
    def calculate_macros(target_calories):
        """Calculate macronutrient distribution"""
        return {
            'protein': round((target_calories * 0.30) / 4),  # 4 cal/g
            'carbs': round((target_calories * 0.40) / 4),    # 4 cal/g
            'fats': round((target_calories * 0.30) / 9)      # 9 cal/g
        }

class MealPlanner:
    """Generate personalized meal plans"""
    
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
    
    @staticmethod
    def filter_by_allergies(options, allergies):
        """Filter food options based on allergies"""
        filtered = []
        for option in options:
            skip = False
            option_lower = option.lower()
            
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
                
            if not skip:
                filtered.append(option)
        
        return filtered if filtered else ['Consult a nutritionist for custom options']
    
    @staticmethod
    def filter_by_diet(options, diet_preference):
        """Filter food options based on diet preference"""
        if diet_preference == 'none':
            return options
        
        filtered = []
        for option in options:
            option_lower = option.lower()
            
            if diet_preference == 'vegetarian':
                if not any(meat in option_lower for meat in ['chicken', 'beef', 'fish', 'turkey', 'catfish', 'goat', 'cow']):
                    filtered.append(option)
            elif diet_preference == 'vegan':
                if not any(item in option_lower for item in ['chicken', 'beef', 'fish', 'turkey', 'egg', 'catfish', 'goat', 'cow', 'cheese', 'milk']):
                    filtered.append(option)
            elif diet_preference == 'keto':
                # Avoid high-carb Nigerian staples
                if not any(item in option_lower for item in ['rice', 'yam', 'plantain', 'eba', 'garri', 'fufu', 'semovita', 'starch', 'pap', 'bread', 'tuwo']):
                    filtered.append(option)
        
        return filtered if filtered else options
    
    @classmethod
    def generate_meal_plan(cls, target_calories, allergies, diet_preference):
        """Generate a complete meal plan"""
        meal_plan = []
        
        meal_distribution = {
            'breakfast': 0.25,
            'lunch': 0.35,
            'dinner': 0.30,
            'snacks': 0.10
        }
        
        for meal_type, percentage in meal_distribution.items():
            options = cls.MEAL_OPTIONS[meal_type]
            
            # Filter by allergies and diet preference
            filtered_options = cls.filter_by_allergies(options, allergies)
            filtered_options = cls.filter_by_diet(filtered_options, diet_preference)
            
            meal_plan.append({
                'meal': meal_type.capitalize(),
                'calories': round(target_calories * percentage),
                'options': filtered_options[:3]  # Top 3 options
            })
        
        return meal_plan

class ExercisePlanner:
    """Generate personalized exercise plans"""
    
    @staticmethod
    def generate_exercise_plan(activity_level, is_weight_loss):
        """Generate exercise plan based on activity level"""
        activity_level = float(activity_level)
        
        if activity_level < 1.375:  # Sedentary
            return [
                {
                    'day': 'Mon/Wed/Fri',
                    'activity': 'Brisk walking',
                    'duration': '30 mins',
                    'intensity': 'Moderate'
                },
                {
                    'day': 'Tue/Thu',
                    'activity': 'Strength training',
                    'duration': '20 mins',
                    'intensity': 'Light'
                },
                {
                    'day': 'Weekend',
                    'activity': 'Yoga or stretching',
                    'duration': '20 mins',
                    'intensity': 'Light'
                }
            ]
        elif activity_level < 1.55:  # Lightly active
            return [
                {
                    'day': 'Mon/Wed/Fri',
                    'activity': 'Cardio (running/cycling)' if is_weight_loss else 'Strength training',
                    'duration': '40 mins',
                    'intensity': 'Moderate'
                },
                {
                    'day': 'Tue/Thu',
                    'activity': 'Circuit training',
                    'duration': '30 mins',
                    'intensity': 'Moderate'
                },
                {
                    'day': 'Weekend',
                    'activity': 'Active recovery (swimming/walking)',
                    'duration': '30 mins',
                    'intensity': 'Light'
                }
            ]
        else:  # Moderately active or higher
            return [
                {
                    'day': 'Mon/Wed/Fri',
                    'activity': 'HIIT training',
                    'duration': '45 mins',
                    'intensity': 'High'
                },
                {
                    'day': 'Tue/Thu/Sat',
                    'activity': 'Strength training',
                    'duration': '50 mins',
                    'intensity': 'High'
                },
                {
                    'day': 'Sunday',
                    'activity': 'Active recovery',
                    'duration': '30 mins',
                    'intensity': 'Light'
                }
            ]

@app.route('/api/generate-plan', methods=['POST'])
def generate_plan():
    """Main endpoint to generate nutritional plan"""
    try:
        data = request.json
        
        # Extract user data
        age = int(data['age'])
        gender = data['gender']
        height = float(data['height'])
        weight = float(data['weight'])
        target_weight = float(data['targetWeight'])
        activity_level = float(data['activityLevel'])
        timeline = int(data['timeline'])
        allergies = data.get('allergies', [])
        conditions = data.get('conditions', [])
        diet_preference = data.get('dietPreference', 'none')
        
        # Calculate metrics
        calc = NutritionalCalculator()
        bmr = calc.calculate_bmr(age, gender, height, weight)
        tdee = calc.calculate_tdee(bmr, activity_level)
        weight_diff = target_weight - weight
        target_calories = calc.calculate_target_calories(tdee, weight_diff, timeline)
        macros = calc.calculate_macros(target_calories)
        
        # Generate meal plan
        meal_plan = MealPlanner.generate_meal_plan(
            target_calories, 
            allergies, 
            diet_preference
        )
        
        # Generate exercise plan
        exercise_plan = ExercisePlanner.generate_exercise_plan(
            activity_level,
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
            'meal_plan': meal_plan,
            'exercise_plan': exercise_plan
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Nutritional Assistant API is running'}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)