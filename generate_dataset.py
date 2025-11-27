"""
Generate Synthetic Training Dataset for Nutritional Assistant ML Model

Data Sources Referenced:
1. Kaggle - MyFitnessPal Dataset: https://www.kaggle.com/datasets/zvikinozadze/myfitnesspal-dataset
2. Kaggle - Weight Loss Analysis: https://www.kaggle.com/code/chrisbow/my-weight-loss-regression-dataset-and-analysis
3. USDA FoodData Central: https://fdc.nal.usda.gov/
4. CDC Nutrition & Physical Activity Data: https://www.kaggle.com/datasets/spittman1248/cdc-data-nutrition-physical-activity-obesity

This script generates synthetic data based on realistic patterns observed in the above sources.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

class NutritionDataGenerator:
    """Generate synthetic nutritional data for ML training"""
    
    def __init__(self, n_samples=5000):
        self.n_samples = n_samples
        
    def generate_user_profiles(self):
        """Generate user demographic and health profiles"""
        
        data = {
            'user_id': range(1, self.n_samples + 1),
            'age': np.random.randint(18, 70, self.n_samples),
            'gender': np.random.choice(['male', 'female'], self.n_samples),
            'height_cm': [],
            'initial_weight_kg': [],
            'target_weight_kg': [],
            'activity_level': np.random.choice([1.2, 1.375, 1.55, 1.725, 1.9], self.n_samples, 
                                               p=[0.25, 0.30, 0.25, 0.15, 0.05]),
            'diet_preference': np.random.choice(['none', 'vegetarian', 'vegan', 'keto'], 
                                                self.n_samples, p=[0.60, 0.20, 0.10, 0.10]),
            'has_diabetes': np.random.choice([0, 1], self.n_samples, p=[0.85, 0.15]),
            'has_hypertension': np.random.choice([0, 1], self.n_samples, p=[0.80, 0.20]),
            'has_heart_disease': np.random.choice([0, 1], self.n_samples, p=[0.90, 0.10]),
            'sleep_hours': np.random.normal(7, 1.5, self.n_samples).clip(4, 10),
            'stress_level': np.random.randint(1, 11, self.n_samples),  # 1-10 scale
        }
        
        # Generate realistic heights based on gender
        for gender in data['gender']:
            if gender == 'male':
                height = np.random.normal(175, 7)  # cm
            else:
                height = np.random.normal(162, 7)  # cm
            data['height_cm'].append(round(height, 1))
        
        # Generate initial weights based on height and add realistic variation
        for i, height in enumerate(data['height_cm']):
            # Calculate ideal BMI range weight
            ideal_bmi = np.random.uniform(20, 25)
            ideal_weight = ideal_bmi * (height/100) ** 2
            
            # Add realistic variation (some people are overweight/underweight)
            weight_variation = np.random.choice([0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4], 
                                               p=[0.05, 0.10, 0.30, 0.25, 0.15, 0.10, 0.05])
            initial_weight = ideal_weight * weight_variation
            data['initial_weight_kg'].append(round(initial_weight, 1))
            
            # Set target weight (usually 5-20 kg difference)
            current_bmi = initial_weight / (height/100) ** 2
            if current_bmi > 25:  # Overweight - want to lose
                target_weight = initial_weight - np.random.uniform(5, 20)
            elif current_bmi < 18.5:  # Underweight - want to gain
                target_weight = initial_weight + np.random.uniform(3, 10)
            else:  # Normal - maintain or slight change
                target_weight = initial_weight + np.random.uniform(-5, 5)
            
            data['target_weight_kg'].append(round(target_weight, 1))
        
        return pd.DataFrame(data)
    
    def calculate_bmr(self, age, gender, height, weight):
        """Calculate BMR using Harris-Benedict equation"""
        if gender == 'male':
            return 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
        else:
            return 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
    
    def generate_outcomes(self, df):
        """Generate realistic outcomes based on user profiles"""
        
        outcomes = {
            'timeline_weeks': [],
            'actual_weight_change_kg': [],
            'weekly_weight_change_kg': [],
            'adherence_rate': [],  # 0-1, how well they followed the plan
            'avg_daily_calories': [],
            'avg_daily_protein_g': [],
            'avg_daily_carbs_g': [],
            'avg_daily_fats_g': [],
            'avg_exercise_minutes_weekly': [],
            'goal_achieved': [],
            'success_rate': []  # Percentage of goal achieved
        }
        
        for idx, row in df.iterrows():
            # Calculate BMR and TDEE
            bmr = self.calculate_bmr(row['age'], row['gender'], row['height_cm'], row['initial_weight_kg'])
            tdee = bmr * row['activity_level']
            
            # Set timeline (8-52 weeks)
            weight_diff = abs(row['target_weight_kg'] - row['initial_weight_kg'])
            timeline = max(8, min(52, int(weight_diff * 4)))  # Aim for 0.25-0.5 kg per week
            outcomes['timeline_weeks'].append(timeline)
            
            # Adherence rate influenced by factors
            base_adherence = 0.7
            # Younger people tend to have better adherence
            age_factor = 0.1 if row['age'] < 30 else (-0.05 if row['age'] > 50 else 0)
            # Higher stress reduces adherence
            stress_factor = -0.02 * (row['stress_level'] - 5)
            # Better sleep improves adherence
            sleep_factor = 0.05 if row['sleep_hours'] >= 7 else -0.1
            
            adherence = np.clip(base_adherence + age_factor + stress_factor + sleep_factor + 
                               np.random.normal(0, 0.1), 0.3, 1.0)
            outcomes['adherence_rate'].append(round(adherence, 2))
            
            # Calculate actual weight change based on adherence
            target_change = row['target_weight_kg'] - row['initial_weight_kg']
            actual_change = target_change * adherence * np.random.uniform(0.8, 1.1)
            outcomes['actual_weight_change_kg'].append(round(actual_change, 2))
            
            weekly_change = actual_change / timeline
            outcomes['weekly_weight_change_kg'].append(round(weekly_change, 3))
            
            # Calculate calories based on goals
            if target_change < 0:  # Weight loss
                calorie_deficit = abs(weekly_change * 7700 / 7)
                avg_calories = tdee - calorie_deficit
            else:  # Weight gain
                calorie_surplus = abs(weekly_change * 7700 / 7)
                avg_calories = tdee + calorie_surplus
            
            # Adjust for adherence
            actual_calories = tdee + (avg_calories - tdee) * adherence
            outcomes['avg_daily_calories'].append(round(actual_calories))
            
            # Calculate macros (30% protein, 40% carbs, 30% fats)
            outcomes['avg_daily_protein_g'].append(round((actual_calories * 0.30) / 4))
            outcomes['avg_daily_carbs_g'].append(round((actual_calories * 0.40) / 4))
            outcomes['avg_daily_fats_g'].append(round((actual_calories * 0.30) / 9))
            
            # Exercise minutes based on activity level
            activity_to_minutes = {1.2: 0, 1.375: 90, 1.55: 180, 1.725: 270, 1.9: 360}
            base_minutes = activity_to_minutes[row['activity_level']]
            actual_minutes = base_minutes * adherence * np.random.uniform(0.8, 1.2)
            outcomes['avg_exercise_minutes_weekly'].append(round(actual_minutes))
            
            # Goal achievement
            success_rate = abs(actual_change / target_change) if target_change != 0 else 1.0
            success_rate = np.clip(success_rate, 0, 1.5)  # Cap at 150%
            outcomes['success_rate'].append(round(success_rate, 2))
            outcomes['goal_achieved'].append(1 if 0.9 <= success_rate <= 1.1 else 0)
        
        return pd.DataFrame(outcomes)
    
    def generate_complete_dataset(self):
        """Generate complete dataset with all features and outcomes"""
        print("Generating user profiles...")
        profiles_df = self.generate_user_profiles()
        
        print("Calculating outcomes...")
        outcomes_df = self.generate_outcomes(profiles_df)
        
        # Combine profiles and outcomes
        complete_df = pd.concat([profiles_df, outcomes_df], axis=1)
        
        # Add derived features
        complete_df['bmi_initial'] = complete_df['initial_weight_kg'] / (complete_df['height_cm']/100) ** 2
        complete_df['bmi_target'] = complete_df['target_weight_kg'] / (complete_df['height_cm']/100) ** 2
        complete_df['weight_to_lose_pct'] = ((complete_df['target_weight_kg'] - complete_df['initial_weight_kg']) / 
                                             complete_df['initial_weight_kg'] * 100)
        
        # Add timestamp
        complete_df['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return complete_df
    
    def generate_food_database(self, n_foods=500):
        """Generate a food database for meal recommendations"""
        
        food_categories = {
            'protein': ['Chicken', 'Goat meat', 'Beef', 'Catfish', 'Tilapia', 'Mackerel (Titus)', 
                       'Eggs', 'Beans (black-eyed peas)', 'Moi moi', 'Akara'],
            'carbs': ['White rice', 'Jollof rice', 'Ofada rice', 'Yam', 'Plantain',
                     'Eba (garri)', 'Fufu', 'Semovita', 'Tuwo', 'Pounded yam'],
            'vegetables': ['Efo (spinach)', 'Ugwu (pumpkin leaves)', 'Waterleaf', 'Okra', 'Tomatoes', 
                          'Bell peppers', 'Bitter leaf', 'Uziza leaves', 'Scent leaf', 'Garden egg'],
            'fats': ['Palm oil', 'Groundnut oil', 'Coconut', 'Groundnuts', 'Shea butter',
                    'Avocado', 'Melon seeds (egusi)', 'Coconut oil', 'Cashews', 'Palm kernel']
        }
        
        foods = []
        for category, items in food_categories.items():
            for item in items:
                # Generate realistic nutritional values per 100g
                if category == 'protein':
                    calories = np.random.randint(120, 250)
                    protein = np.random.randint(18, 35)
                    carbs = np.random.randint(0, 15)
                    fats = np.random.randint(3, 18)
                elif category == 'carbs':
                    calories = np.random.randint(100, 180)
                    protein = np.random.randint(2, 10)
                    carbs = np.random.randint(20, 40)
                    fats = np.random.randint(0, 8)
                elif category == 'vegetables':
                    calories = np.random.randint(15, 45)
                    protein = np.random.randint(1, 5)
                    carbs = np.random.randint(2, 10)
                    fats = np.random.randint(0, 2)
                else:  # fats
                    calories = np.random.randint(200, 350)
                    protein = np.random.randint(2, 12)
                    carbs = np.random.randint(0, 15)
                    fats = np.random.randint(20, 35)
                
                foods.append({
                    'food_name': item,
                    'category': category,
                    'calories_per_100g': calories,
                    'protein_g_per_100g': protein,
                    'carbs_g_per_100g': carbs,
                    'fats_g_per_100g': fats,
                    'fiber_g_per_100g': np.random.randint(0, 8) if category in ['carbs', 'vegetables'] else 0,
                    'is_vegetarian': 1 if category != 'protein' or item in ['Beans (black-eyed peas)', 'Moi moi', 'Akara', 'Eggs'] else 0,
                    'is_vegan': 1 if category in ['vegetables', 'carbs', 'fats'] or item in ['Beans (black-eyed peas)', 'Moi moi', 'Akara'] else 0,
                    'is_keto_friendly': 1 if carbs < 10 else 0,
                    'common_allergens': 'dairy' if 'milk' in item.lower()
                                       else 'nuts' if any(nut in item.lower() for nut in ['groundnut', 'cashew', 'coconut'])
                                       else 'gluten' if any(grain in item.lower() for grain in ['wheat', 'semovita', 'bread'])
                                       else 'soy' if 'moi moi' in item.lower()
                                       else 'eggs' if 'egg' in item.lower()
                                       else 'shellfish' if 'fish' in item.lower()
                                       else 'none'
                })
        
        return pd.DataFrame(foods)

def main():
    """Generate and save all datasets"""
    
    print("="*60)
    print("Nutritional Assistant - Dataset Generation")
    print("="*60)
    
    # Generate main training dataset
    generator = NutritionDataGenerator(n_samples=5000)
    
    print("\n1. Generating training dataset (5000 samples)...")
    training_data = generator.generate_complete_dataset()
    
    # Save training data
    training_data.to_csv('nutrition_training_data.csv', index=False)
    print(f"✓ Saved: nutrition_training_data.csv ({len(training_data)} rows)")
    
    # Display summary statistics
    print("\n" + "="*60)
    print("DATASET SUMMARY")
    print("="*60)
    print(f"\nTotal Users: {len(training_data)}")
    print(f"Age Range: {training_data['age'].min()}-{training_data['age'].max()} years")
    print(f"Gender Distribution: {training_data['gender'].value_counts().to_dict()}")
    print(f"\nGoal Achievement Rate: {training_data['goal_achieved'].mean()*100:.1f}%")
    print(f"Average Adherence Rate: {training_data['adherence_rate'].mean()*100:.1f}%")
    print(f"Average Weekly Weight Change: {training_data['weekly_weight_change_kg'].mean():.3f} kg")
    
    print("\n" + "="*60)
    print("KEY STATISTICS BY ACTIVITY LEVEL")
    print("="*60)
    activity_stats = training_data.groupby('activity_level').agg({
        'goal_achieved': 'mean',
        'adherence_rate': 'mean',
        'weekly_weight_change_kg': 'mean'
    }).round(3)
    print(activity_stats)
    
    # Generate food database
    print("\n2. Generating food database...")
    food_db = generator.generate_food_database()
    food_db.to_csv('food_database.csv', index=False)
    print(f"✓ Saved: food_database.csv ({len(food_db)} foods)")
    
    # Create a smaller test set
    print("\n3. Creating test dataset (500 samples)...")
    test_generator = NutritionDataGenerator(n_samples=500)
    test_data = test_generator.generate_complete_dataset()
    test_data.to_csv('nutrition_test_data.csv', index=False)
    print(f"✓ Saved: nutrition_test_data.csv ({len(test_data)} rows)")
    
    print("\n" + "="*60)
    print("DATASET FIELDS")
    print("="*60)
    print("\nInput Features (for ML model):")
    input_features = ['age', 'gender', 'height_cm', 'initial_weight_kg', 'target_weight_kg',
                     'activity_level', 'diet_preference', 'has_diabetes', 'has_hypertension',
                     'has_heart_disease', 'sleep_hours', 'stress_level', 'bmi_initial', 
                     'weight_to_lose_pct']
    for feature in input_features:
        print(f"  - {feature}")
    
    print("\nTarget Variables (what to predict):")
    target_vars = ['weekly_weight_change_kg', 'adherence_rate', 'goal_achieved', 
                  'avg_daily_calories', 'timeline_weeks']
    for target in target_vars:
        print(f"  - {target}")
    
    print("\n" + "="*60)
    print("✓ Dataset generation complete!")
    print("="*60)
    print("\nGenerated files:")
    print("  1. nutrition_training_data.csv - Main training dataset (5000 samples)")
    print("  2. nutrition_test_data.csv - Test dataset (500 samples)")
    print("  3. food_database.csv - Food nutritional database")
    print("\nNext steps:")
    print("  1. Run: python train_model.py")
    print("  2. Integrate trained model into Flask API")
    print("  3. Test predictions with real user data")
    print("="*60)

if __name__ == "__main__":
    main()