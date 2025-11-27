"""
Train Machine Learning Models for Nutritional Assistant

This script trains multiple ML models to predict:
1. Weekly weight change rate
2. Adherence rate
3. Goal achievement (classification)
4. Optimal calorie intake
5. Timeline to goal
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score, classification_report, accuracy_score
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

class NutritionMLTrainer:
    """Train and evaluate ML models for nutrition prediction"""
    
    def __init__(self, data_path='./dataset/nutrition_training_data.csv'):
        print("Loading training data...")
        self.df = pd.read_csv(data_path)
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        
        # Prepare data
        self._prepare_data()
    
    def _prepare_data(self):
        """Prepare and preprocess data for ML"""
        
        # Encode categorical variables
        print("\nEncoding categorical variables...")
        self.encoders['gender'] = LabelEncoder()
        self.df['gender_encoded'] = self.encoders['gender'].fit_transform(self.df['gender'])
        
        self.encoders['diet_preference'] = LabelEncoder()
        self.df['diet_preference_encoded'] = self.encoders['diet_preference'].fit_transform(self.df['diet_preference'])
        
        # Define feature sets
        self.base_features = [
            'age', 'gender_encoded', 'height_cm', 'initial_weight_kg', 
            'target_weight_kg', 'activity_level', 'diet_preference_encoded',
            'has_diabetes', 'has_hypertension', 'has_heart_disease',
            'sleep_hours', 'stress_level', 'bmi_initial', 'weight_to_lose_pct'
        ]
        
        print(f"✓ Features prepared: {len(self.base_features)} features")
    
    def train_weight_change_model(self):
        """Train model to predict weekly weight change rate"""
        
        print("\n" + "="*60)
        print("Training Model 1: Weekly Weight Change Predictor")
        print("="*60)
        
        X = self.df[self.base_features]
        y = self.df['weekly_weight_change_kg']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train Random Forest
        print("\nTraining Random Forest Regressor...")
        rf_model = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
        rf_model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = rf_model.predict(X_test_scaled)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n✓ Model Performance:")
        print(f"  RMSE: {rmse:.4f} kg/week")
        print(f"  R² Score: {r2:.4f}")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.base_features,
            'importance': rf_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print(f"\n  Top 5 Important Features:")
        for idx, row in feature_importance.head(5).iterrows():
            print(f"    {row['feature']}: {row['importance']:.4f}")
        
        # Save model
        self.models['weight_change'] = rf_model
        self.scalers['weight_change'] = scaler
        
        return rf_model, scaler, rmse, r2
    
    def train_adherence_model(self):
        """Train model to predict adherence rate"""
        
        print("\n" + "="*60)
        print("Training Model 2: Adherence Rate Predictor")
        print("="*60)
        
        X = self.df[self.base_features]
        y = self.df['adherence_rate']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train Gradient Boosting
        print("\nTraining Gradient Boosting Regressor...")
        gb_model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=5, random_state=42)
        gb_model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = gb_model.predict(X_test_scaled)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n✓ Model Performance:")
        print(f"  RMSE: {rmse:.4f}")
        print(f"  R² Score: {r2:.4f}")
        
        # Save model
        self.models['adherence'] = gb_model
        self.scalers['adherence'] = scaler
        
        return gb_model, scaler, rmse, r2
    
    def train_goal_achievement_model(self):
        """Train model to predict goal achievement (classification)"""
        
        print("\n" + "="*60)
        print("Training Model 3: Goal Achievement Classifier")
        print("="*60)
        
        X = self.df[self.base_features]
        y = self.df['goal_achieved']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train Random Forest Classifier
        print("\nTraining Random Forest Classifier...")
        rf_classifier = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
        rf_classifier.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = rf_classifier.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n✓ Model Performance:")
        print(f"  Accuracy: {accuracy:.4f}")
        print(f"\n  Classification Report:")
        print(classification_report(y_test, y_pred, target_names=['Not Achieved', 'Achieved']))
        
        # Save model
        self.models['goal_achievement'] = rf_classifier
        self.scalers['goal_achievement'] = scaler
        
        return rf_classifier, scaler, accuracy
    
    def train_calorie_model(self):
        """Train model to predict optimal daily calories"""
        
        print("\n" + "="*60)
        print("Training Model 4: Calorie Intake Predictor")
        print("="*60)
        
        X = self.df[self.base_features]
        y = self.df['avg_daily_calories']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train Random Forest
        print("\nTraining Random Forest Regressor...")
        rf_model = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
        rf_model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = rf_model.predict(X_test_scaled)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n✓ Model Performance:")
        print(f"  RMSE: {rmse:.2f} calories")
        print(f"  R² Score: {r2:.4f}")
        
        # Save model
        self.models['calories'] = rf_model
        self.scalers['calories'] = scaler
        
        return rf_model, scaler, rmse, r2
    
    def train_timeline_model(self):
        """Train model to predict timeline to goal"""
        
        print("\n" + "="*60)
        print("Training Model 5: Timeline Predictor")
        print("="*60)
        
        X = self.df[self.base_features]
        y = self.df['timeline_weeks']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train Random Forest
        print("\nTraining Random Forest Regressor...")
        rf_model = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
        rf_model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = rf_model.predict(X_test_scaled)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n✓ Model Performance:")
        print(f"  RMSE: {rmse:.2f} weeks")
        print(f"  R² Score: {r2:.4f}")
        
        # Save model
        self.models['timeline'] = rf_model
        self.scalers['timeline'] = scaler
        
        return rf_model, scaler, rmse, r2
    
    def save_models(self, output_dir='models'):
        """Save all trained models and preprocessors"""
        
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        print("\n" + "="*60)
        print("Saving Models")
        print("="*60)
        
        # Save models
        for name, model in self.models.items():
            filepath = f"{output_dir}/{name}_model.pkl"
            joblib.dump(model, filepath)
            print(f"✓ Saved: {filepath}")
        
        # Save scalers
        for name, scaler in self.scalers.items():
            filepath = f"{output_dir}/{name}_scaler.pkl"
            joblib.dump(scaler, filepath)
            print(f"✓ Saved: {filepath}")
        
        # Save encoders
        for name, encoder in self.encoders.items():
            filepath = f"{output_dir}/{name}_encoder.pkl"
            joblib.dump(encoder, filepath)
            print(f"✓ Saved: {filepath}")
        
        # Save feature names
        feature_info = {
            'base_features': self.base_features
        }
        joblib.dump(feature_info, f"{output_dir}/feature_info.pkl")
        print(f"✓ Saved: {output_dir}/feature_info.pkl")
        
        print(f"\n✓ All models saved to '{output_dir}/' directory")
    
    def generate_model_card(self):
        """Generate a model card with documentation"""
        
        model_card = """
# Nutritional Assistant ML Models - Model Card

## Model Overview
This package contains 5 trained machine learning models for personalized nutrition planning.

## Models Included

### 1. Weekly Weight Change Predictor
- **Type**: Random Forest Regressor
- **Purpose**: Predicts expected kg of weight change per week
- **Use Case**: Set realistic weight loss/gain expectations

### 2. Adherence Rate Predictor  
- **Type**: Gradient Boosting Regressor
- **Purpose**: Predicts how well user will follow the plan (0-1 scale)
- **Use Case**: Adjust recommendations based on predicted adherence

### 3. Goal Achievement Classifier
- **Type**: Random Forest Classifier
- **Purpose**: Predicts if user will achieve their goal (binary)
- **Use Case**: Identify users who may need extra support

### 4. Calorie Intake Predictor
- **Type**: Random Forest Regressor
- **Purpose**: Predicts optimal daily calorie intake
- **Use Case**: Personalize calorie recommendations beyond standard formulas

### 5. Timeline Predictor
- **Type**: Random Forest Regressor
- **Purpose**: Predicts realistic timeline to reach goal (weeks)
- **Use Case**: Set achievable timelines

## Input Features (14 total)
- Age (years)
- Gender (male/female)
- Height (cm)
- Initial Weight (kg)
- Target Weight (kg)
- Activity Level (1.2 - 1.9)
- Diet Preference (none/vegetarian/vegan/keto)
- Has Diabetes (0/1)
- Has Hypertension (0/1)
- Has Heart Disease (0/1)
- Sleep Hours (hours per night)
- Stress Level (1-10 scale)
- BMI Initial (calculated)
- Weight to Lose % (calculated)

## Training Data
- **Source**: Synthetic dataset based on patterns from:
  - Kaggle MyFitnessPal Dataset
  - USDA FoodData Central
  - CDC Nutrition & Physical Activity Data
- **Size**: 5,000 user profiles
- **Split**: 80% train, 20% test

## Performance Metrics
See training output for specific metrics for each model.

## Usage Example

```python
import joblib
import pandas as pd

# Load models
weight_model = joblib.load('models/weight_change_model.pkl')
scaler = joblib.load('models/weight_change_scaler.pkl')
gender_encoder = joblib.load('models/gender_encoder.pkl')
diet_encoder = joblib.load('models/diet_preference_encoder.pkl')

# Prepare input
user_data = {
    'age': 30,
    'gender_encoded': gender_encoder.transform(['male'])[0],
    'height_cm': 175,
    'initial_weight_kg': 85,
    'target_weight_kg': 75,
    'activity_level': 1.55,
    'diet_preference_encoded': diet_encoder.transform(['none'])[0],
    'has_diabetes': 0,
    'has_hypertension': 0,
    'has_heart_disease': 0,
    'sleep_hours': 7.5,
    'stress_level': 5,
    'bmi_initial': 27.8,
    'weight_to_lose_pct': -11.8
}

# Make prediction
X = pd.DataFrame([user_data])
X_scaled = scaler.transform(X)
prediction = weight_model.predict(X_scaled)
print(f"Predicted weekly weight change: {prediction[0]:.3f} kg/week")
```

## Limitations
- Models trained on synthetic data (need real user data for production)
- Does not account for medical conditions beyond basic flags
- Assumes consistent behavior over time
- Should not replace professional medical advice

## Ethical Considerations
- Predictions are estimates, not guarantees
- Users with medical conditions should consult healthcare providers
- Model may not generalize to all populations
- Regular retraining needed with real user data

## Contact
For questions or issues, please refer to project documentation.

---
Generated: """ + pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S') + """
"""
        
        with open('models/MODEL_CARD.md', 'w') as f:
            f.write(model_card)
        
        print("✓ Model card generated: models/MODEL_CARD.md")

def main():
    """Main training pipeline"""
    
    print("="*60)
    print("NUTRITIONAL ASSISTANT - ML MODEL TRAINING")
    print("="*60)
    
    # Initialize trainer
    trainer = NutritionMLTrainer('./dataset/nutrition_training_data.csv')
    
    # Train all models
    trainer.train_weight_change_model()
    trainer.train_adherence_model()
    trainer.train_goal_achievement_model()
    trainer.train_calorie_model()
    trainer.train_timeline_model()
    
    # Save models
    trainer.save_models()
    
    # Generate documentation
    trainer.generate_model_card()
    
    print("\n" + "="*60)
    print("✓ TRAINING COMPLETE!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Review model performance metrics above")
    print("  2. Test models with: python test_model.py")
    print("  3. Integrate into Flask API: python integrate_ml.py")
    print("  4. Deploy to production")
    print("="*60)

if __name__ == "__main__":
    main()