# Nutritional Assistant - Setup Guide

## Project Structure
```
nutritional-assistant/
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── models/  (for future ML models)
└── frontend/
    └── (React artifact code)
```

## Backend Setup (Flask + Python)

### 1. Install Python
Make sure you have Python 3.8+ installed:
```bash
python --version
```

### 2. Create Virtual Environment
```bash
# Navigate to your project directory
cd nutritional-assistant/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Flask Server
```bash
python app.py
```

The backend will run on `http://localhost:5000`

### 5. Test the API
```bash
# Health check
curl http://localhost:5000/api/health
```

## Frontend Setup (React)

The React code is already provided in the artifact above. To use it:

1. The frontend will automatically try to connect to `http://localhost:5000`
2. Make sure the Flask backend is running first
3. The React app will send POST requests to `/api/generate-plan`

## API Endpoints

### POST `/api/generate-plan`
Generate a personalized nutritional plan

**Request Body:**
```json
{
  "age": 25,
  "gender": "male",
  "height": 175,
  "weight": 80,
  "targetWeight": 70,
  "activityLevel": "1.55",
  "timeline": 12,
  "conditions": ["None"],
  "allergies": ["None"],
  "dietPreference": "none"
}
```

**Response:**
```json
{
  "bmr": 1800,
  "tdee": 2790,
  "target_calories": 2200,
  "macros": {
    "protein": 165,
    "carbs": 220,
    "fats": 73
  },
  "meal_plan": [...],
  "exercise_plan": [...]
}
```

### GET `/api/health`
Health check endpoint

## Future ML Integration

### Phase 1: Data Collection
Create a database to store user data and outcomes:

```python
# Add to app.py
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///nutrition.db'
db = SQLAlchemy(app)

class UserData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    height = db.Column(db.Float)
    weight = db.Column(db.Float)
    target_weight = db.Column(db.Float)
    activity_level = db.Column(db.Float)
    success = db.Column(db.Boolean)  # Did they reach their goal?
    weight_loss_rate = db.Column(db.Float)  # kg per week
```

### Phase 2: Train ML Model
```python
from sklearn.ensemble import RandomForestRegressor
import pandas as pd

# Load collected data
df = pd.read_sql('SELECT * FROM user_data', db.engine)

# Features and target
X = df[['age', 'gender_encoded', 'height', 'weight', 'activity_level']]
y = df['weight_loss_rate']

# Train model
model = RandomForestRegressor(n_estimators=100)
model.fit(X, y)

# Save model
import joblib
joblib.dump(model, 'models/weight_predictor.pkl')
```

### Phase 3: Use ML Model in API
```python
# Load model
model = joblib.load('models/weight_predictor.pkl')

# In generate_plan endpoint
predicted_rate = model.predict([[age, gender_encoded, height, weight, activity_level]])
```

## Datasets for ML Training

1. **Kaggle Nutrition Datasets:**
   - MyFitnessPal Food Database
   - Nutrition Facts for Common Foods
   - Weight Loss Dataset

2. **Government Sources:**
   - USDA FoodData Central API
   - CDC Health Statistics

3. **Create Your Own:**
   - Collect user feedback
   - Track success rates
   - A/B test different recommendations

## Deployment Options

### Option 1: Local Development
- Keep running on localhost
- Good for testing and development

### Option 2: Heroku (Free Tier)
```bash
# Install Heroku CLI
# Create Procfile
echo "web: python app.py" > Procfile

# Deploy
heroku create nutritional-assistant
git push heroku main
```

### Option 3: AWS/GCP/Azure
- Deploy Flask app on EC2/App Engine/App Service
- Use managed databases (RDS/Cloud SQL)
- Add authentication and rate limiting

## Next Steps

1. ✅ Basic rule-based system (DONE)
2. 📊 Add database to store user data
3. 🤖 Collect data and train ML model
4. 📈 Add data visualization for progress tracking
5. 🔐 Add user authentication
6. 📱 Create mobile app version
7. 🌐 Deploy to production

## Troubleshooting

### CORS Issues
If you get CORS errors, make sure `flask-cors` is installed and configured:
```python
from flask_cors import CORS
CORS(app)
```

### Port Already in Use
```bash
# Kill process on port 5000
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux:
lsof -ti:5000 | xargs kill -9
```

### Module Not Found
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

## Contributing

Feel free to enhance this project:
- Add more meal options
- Improve ML models
- Add recipe recommendations
- Integrate with fitness trackers
- Add progress tracking features

## License

MIT License - Feel free to use and modify for your projects!