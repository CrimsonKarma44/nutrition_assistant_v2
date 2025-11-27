# Nutritional Assistant - Complete ML Setup Guide

## 📊 Dataset Sources

This project uses data patterns from the following trusted sources:

1. **Kaggle - MyFitnessPal Dataset**
   - URL: https://www.kaggle.com/datasets/zvikinozadze/myfitnesspal-dataset
   - Contains: Daily nutrient intake and fitness goals

2. **Kaggle - Weight Loss Regression Analysis**
   - URL: https://www.kaggle.com/code/chrisbow/my-weight-loss-regression-dataset-and-analysis
   - Contains: Real weight loss data with calorie tracking

3. **USDA FoodData Central**
   - URL: https://fdc.nal.usda.gov/
   - Contains: Comprehensive food nutritional database
   - API: https://fdc.nal.usda.gov/api-guide/

4. **CDC Nutrition, Physical Activity & Obesity Data**
   - URL: https://www.kaggle.com/datasets/spittman1248/cdc-data-nutrition-physical-activity-obesity
   - Contains: Population-level nutrition and activity patterns

## 🚀 Quick Start (Complete Pipeline)

### Step 1: Generate Training Dataset

```bash
python generate_dataset.py
```

This creates:
- `nutrition_training_data.csv` (5,000 samples)
- `nutrition_test_data.csv` (500 samples)
- `food_database.csv` (500 foods)

**Dataset Fields:**

**Input Features:**
- `age` - User age (18-70 years)
- `gender` - Male/Female
- `height_cm` - Height in centimeters
- `initial_weight_kg` - Starting weight
- `target_weight_kg` - Goal weight
- `activity_level` - Physical activity (1.2-1.9)
- `diet_preference` - none/vegetarian/vegan/keto
- `has_diabetes` - Binary flag (0/1)
- `has_hypertension` - Binary flag (0/1)
- `has_heart_disease` - Binary flag (0/1)
- `sleep_hours` - Average sleep (4-10 hours)
- `stress_level` - Scale 1-10
- `bmi_initial` - Calculated BMI
- `weight_to_lose_pct` - Percentage change needed

**Target Variables (what ML predicts):**
- `weekly_weight_change_kg` - Expected kg change per week
- `adherence_rate` - How well user follows plan (0-1)
- `goal_achieved` - Binary success indicator
- `avg_daily_calories` - Optimal calorie intake
- `timeline_weeks` - Realistic timeline to goal

**Outcome Variables:**
- `actual_weight_change_kg` - Total weight changed
- `success_rate` - Percentage of goal achieved
- `avg_daily_protein_g` - Protein intake
- `avg_daily_carbs_g` - Carbohydrate intake
- `avg_daily_fats_g` - Fat intake
- `avg_exercise_minutes_weekly` - Exercise duration

### Step 2: Train ML Models

```bash
python train_model.py
```

This trains 5 models:
1. **Weekly Weight Change Predictor** - Random Forest Regressor
2. **Adherence Rate Predictor** - Gradient Boosting Regressor
3. **Goal Achievement Classifier** - Random Forest Classifier
4. **Calorie Intake Predictor** - Random Forest Regressor
5. **Timeline Predictor** - Random Forest Regressor

All models are saved to `models/` directory.

### Step 3: Run ML-Enhanced API

```bash
python app_ml.py
```

The API will automatically load ML models and use them for predictions.

### Step 4: Test the System

```bash
curl -X POST http://localhost:5000/api/generate-plan \
  -H "Content-Type: application/json" \
  -d '{
    "age": 30,
    "gender": "male",
    "height": 175,
    "weight": 85,
    "targetWeight": 75,
    "activityLevel": "1.55",
    "timeline": 12,
    "conditions": ["None"],
    "allergies": ["None"],
    "dietPreference": "none",
    "sleepHours": 7,
    "stressLevel": 5
  }'
```

## 📁 Project Structure

```
nutritional-assistant/
├── backend/
│   ├── app.py                    # Basic rule-based API
│   ├── app_ml.py                 # ML-enhanced API
│   ├── generate_dataset.py       # Dataset generation
│   ├── train_model.py            # Model training
│   ├── requirements.txt          # Python dependencies
│   ├── models/                   # Trained ML models
│   │   ├── weight_change_model.pkl
│   │   ├── adherence_model.pkl
│   │   ├── goal_achievement_model.pkl
│   │   ├── calories_model.pkl
│   │   ├── timeline_model.pkl
│   │   ├── *_scaler.pkl         # Feature scalers
│   │   ├── *_encoder.pkl        # Categorical encoders
│   │   └── MODEL_CARD.md        # Model documentation
│   └── data/
│       ├── nutrition_training_data.csv
│       ├── nutrition_test_data.csv
│       └── food_database.csv
└── frontend/
    └── (React artifact code)
```

## 🔍 Understanding the Models

### Model 1: Weekly Weight Change Predictor
**Purpose:** Predicts realistic weekly weight change rate

**Why it matters:** 
- Sets realistic expectations
- Prevents unhealthy rapid weight loss/gain
- Personalized based on user characteristics

**Example:**
- User A (sedentary, high stress): -0.3 kg/week
- User B (active, good sleep): -0.6 kg/week

### Model 2: Adherence Rate Predictor
**Purpose:** Predicts how well user will stick to the plan (0-1 scale)

**Why it matters:**
- Identifies users needing extra support
- Adjusts recommendations for realistic adherence
- Factors in sleep, stress, age

**Key Factors:**
- Sleep quality (better sleep → higher adherence)
- Stress level (lower stress → higher adherence)
- Age (younger users often have higher adherence)

### Model 3: Goal Achievement Classifier
**Purpose:** Predicts if user will achieve their goal (Yes/No)

**Why it matters:**
- Early warning system for at-risk users
- Helps adjust plans proactively
- Provides success probability

**Output:**
- Binary: Will achieve (1) or Won't achieve (0)
- Probability: 0-100% chance of success

### Model 4: Calorie Intake Predictor
**Purpose:** Predicts optimal daily calorie intake

**Why it matters:**
- More accurate than standard BMR formulas
- Accounts for adherence patterns
- Personalized to individual characteristics

**Advantages over rule-based:**
- Learns from successful users
- Adjusts for lifestyle factors
- Considers medical conditions

### Model 5: Timeline Predictor
**Purpose:** Predicts realistic timeline to reach goal

**Why it matters:**
- Sets achievable timelines
- Prevents discouragement from unrealistic goals
- Accounts for user's lifestyle

## 🎯 Model Performance Expectations

With the synthetic dataset, you should see:

- **Weight Change Model**: R² ≈ 0.85-0.90
- **Adherence Model**: R² ≈ 0.80-0.85
- **Goal Achievement**: Accuracy ≈ 85-90%
- **Calorie Model**: R² ≈ 0.90-0.95
- **Timeline Model**: R² ≈ 0.85-0.90

⚠️ **Important:** These are synthetic data results. Real-world performance will vary and require retraining with actual user data.

## 📊 Using Real Data

### Option 1: Kaggle Datasets (Manual Download)

1. Download from Kaggle (requires account):
   - MyFitnessPal Dataset
   - Weight Loss datasets
   - CDC Nutrition data

2. Preprocess to match schema:
```python
import pandas as pd

# Load Kaggle data
kaggle_data = pd.read_csv('kaggle_nutrition_data.csv')

# Map to our schema
training_data = pd.DataFrame({
    'age': kaggle_data['Age'],
    'gender': kaggle_data['Gender'].map({'M': 'male', 'F': 'female'}),
    'height_cm': kaggle_data['Height_cm'],
    'initial_weight_kg': kaggle_data['Starting_Weight'],
    # ... map other fields
})

training_data.to_csv('nutrition_training_data.csv', index=False)
```

### Option 2: USDA FoodData Central API

```python
import requests

# Get API key from: https://fdc.nal.usda.gov/api-key-signup.html
API_KEY = 'your_api_key'

def fetch_food_data(food_name):
    url = f"https://api.nal.usda.gov/fdc/v1/foods/search"
    params = {
        'api_key': API_KEY,
        'query': food_name
    }
    response = requests.get(url, params=params)
    return response.json()

# Example: Get nutrition for chicken breast
data = fetch_food_data('chicken breast')
```

### Option 3: Collect Your Own Data

```python
# In app_ml.py, add data collection endpoint

@app.route('/api/log-outcome', methods=['POST'])
def log_outcome():
    """Log user outcomes for model retraining"""
    data = request.json
    
    # Save to database
    with open('user_outcomes.csv', 'a') as f:
        # Append user data and outcomes
        pass
    
    return jsonify({'status': 'logged'}), 200
```

## 🔄 Retraining Models with New Data

Once you collect real user data:

```bash
# 1. Combine synthetic and real data
python combine_datasets.py

# 2. Retrain models
python train_model.py --data combined_data.csv

# 3. Restart API to load new models
python app_ml.py
```

## 🧪 Testing Models

Create `test_model.py`:

```python
import joblib
import pandas as pd

# Load models
weight_model = joblib.load('models/weight_change_model.pkl')
scaler = joblib.load('models/weight_change_scaler.pkl')

# Test data
test_user = pd.DataFrame([{
    'age': 30,
    'gender_encoded': 1,  # male
    'height_cm': 175,
    'initial_weight_kg': 85,
    'target_weight_kg': 75,
    'activity_level': 1.55,
    # ... other features
}])

# Predict
X_scaled = scaler.transform(test_user)
prediction = weight_model.predict(X_scaled)

print(f"Predicted weekly weight change: {prediction[0]:.3f} kg")
```

## 🔐 Production Deployment

### 1. Add Database for User Data

```python
# Use PostgreSQL or MongoDB
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@localhost/nutrition_db'
db = SQLAlchemy(app)

class UserProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    age = db.Column(db.Integer)
    # ... other fields
```

### 2. Add Authentication

```python
from flask_jwt_extended import JWTManager, jwt_required

app.config['JWT_SECRET_KEY'] = 'your-secret-key'
jwt = JWTManager(app)

@app.route('/api/generate-plan', methods=['POST'])
@jwt_required()
def generate_plan():
    # Protected endpoint
    pass
```

### 3. Add Monitoring

```python
import logging

logging.basicConfig(
    filename='api.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

@app.route('/api/generate-plan', methods=['POST'])
def generate_plan():
    logging.info(f"Plan generated for user: {user_id}")
    # ...
```

### 4. Deploy to Cloud

**Heroku:**
```bash
heroku create nutrition-assistant-api
git push heroku main
```

**AWS:**
```bash
# Use Elastic Beanstalk or EC2
eb init -p python-3.9 nutrition-assistant
eb create nutrition-env
eb deploy
```

## 📈 Model Improvement Strategies

### 1. Feature Engineering
- Add BMI categories
- Create age groups
- Add seasonality features
- Include previous attempt history

### 2. Hyperparameter Tuning
```python
from sklearn.model_selection import GridSearchCV

param_grid = {
    'n_estimators': [100, 200, 300],
    'max_depth': [10, 15, 20],
    'min_samples_split': [2, 5, 10]
}

grid_search = GridSearchCV(RandomForestRegressor(), param_grid, cv=5)
grid_search.fit(X_train, y_train)
```

### 3. Ensemble Methods
```python
from sklearn.ensemble import VotingRegressor

ensemble = VotingRegressor([
    ('rf', RandomForestRegressor()),
    ('gb', GradientBoostingRegressor()),
    ('xgb', XGBRegressor())
])
```

### 4. Deep Learning (Advanced)
```python
import tensorflow as tf

model = tf.keras.Sequential([
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dropout(0.2),
    tf.keras.layers.Dense(64, activation='relu'),
    tf.keras.layers.Dense(1)
])
```

## 🐛 Troubleshooting

### Models Not Loading
```bash
# Check if models exist
ls models/

# Retrain if missing
python train_model.py
```

### Poor Predictions
```bash
# Check data quality
python -c "import pandas as pd; df = pd.read_csv('nutrition_training_data.csv'); print(df.describe())"

# Check for outliers
# Retrain with cleaned data
```

### API Errors
```bash
# Check logs
tail -f api.log

# Test health endpoint
curl http://localhost:5000/api/health
```

## 📚 Additional Resources

- **scikit-learn Documentation**: https://scikit-learn.org/
- **Flask ML Tutorial**: https://www.datacamp.com/tutorial/machine-learning-models-api-python
- **Kaggle Learn**: https://www.kaggle.com/learn
- **Fast.ai Course**: https://course.fast.ai/

## 🤝 Contributing

Improvements welcome:
1. Add more sophisticated ML models
2. Integrate with fitness APIs
3. Add meal planning algorithms
4. Improve prediction accuracy

## ⚠️ Disclaimer

This is an educational project. Always consult healthcare professionals for medical advice. ML predictions are estimates and should not replace professional guidance.

---

**Ready to start?** Run `python generate_dataset.py` to begin!