import React, { useState } from 'react';
import { Activity, Heart, ChevronRight, Loader2, Utensils } from 'lucide-react';
import './NutritionalAssistant.css';

interface FormData {
  age: string;
  gender: string;
  height: string;
  weight: string;
  targetWeight: string;
  activityLevel: string;
  timeline: string;
  conditions: string[];
  allergies: string[];
  dietPreference: string;
}

interface MealPlan {
  meal: string;
  calories: number;
  options: string[];
}

interface ExercisePlan {
  day: string;
  activity: string;
  duration: string;
  intensity: string;
}

interface Results {
  bmr: number;
  tdee: number;
  target_calories: number;
  macros: {
    protein: number;
    carbs: number;
    fats: number;
  };
  weight_diff: number;
  is_weight_loss: boolean;
  timeline_weeks: number;
  meal_plan: MealPlan[];
  exercise_plan: ExercisePlan[];
  ml_insights?: {
    predicted_weekly_change: number;
    predicted_adherence: number;
    success_probability: number;
    recommended_timeline: number;
    ml_enabled: boolean;
  };
}

export default function NutritionalAssistant() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState<FormData>({
    age: '',
    gender: '',
    height: '',
    weight: '',
    targetWeight: '',
    activityLevel: '',
    timeline: '',
    conditions: [],
    allergies: [],
    dietPreference: ''
  });
  const [results, setResults] = useState<Results | null>(null);

  const conditions = ['Diabetes', 'Hypertension', 'Heart Disease', 'PCOS', 'Thyroid', 'None'];
  const allergies = ['Dairy', 'Gluten', 'Nuts', 'Soy', 'Eggs', 'Shellfish', 'None'];
  const activityLevels = [
    { value: '1.2', label: 'Sedentary (little to no exercise)' },
    { value: '1.375', label: 'Lightly Active (1-3 days/week)' },
    { value: '1.55', label: 'Moderately Active (3-5 days/week)' },
    { value: '1.725', label: 'Very Active (6-7 days/week)' },
    { value: '1.9', label: 'Extremely Active (athlete)' }
  ];

  const handleInputChange = (field: keyof FormData, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const toggleArray = (field: 'conditions' | 'allergies', value: string) => {
    setFormData(prev => ({
      ...prev,
      [field]: prev[field].includes(value)
        ? prev[field].filter(item => item !== value)
        : [...prev[field], value]
    }));
  };

  const generatePlan = async () => {
    setLoading(true);
    
    try {
      const response = await fetch('http://localhost:5000/api/generate-plan', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData)
      });

      const data = await response.json();
      setResults(data);
      setStep(3);
    } catch (error) {
      console.error('Error generating plan:', error);
      alert('Flask backend not connected. Please start the backend server: python app_ml.py');
    } finally {
      setLoading(false);
    }
  };

  const canProceed = () => {
    if (step === 1) {
      return formData.age && formData.gender && formData.height && formData.weight && formData.targetWeight && formData.timeline;
    }
    if (step === 2) {
      return formData.activityLevel;
    }
    return false;
  };

  const renderStep1 = () => (
    <div className="space-y-6">
      <div className="form-grid">
        <div className="form-group">
          <label className="form-label">Age</label>
          <input
            type="number"
            value={formData.age}
            onChange={(e) => handleInputChange('age', e.target.value)}
            className="form-input"
            placeholder="Enter your age"
          />
        </div>
        <div className="form-group">
          <label className="form-label">Gender</label>
          <div className="button-group">
            {['male', 'female'].map(gender => (
              <button
                key={gender}
                onClick={() => handleInputChange('gender', gender)}
                className={`btn-gender ${formData.gender === gender ? 'selected' : ''}`}
              >
                {gender.charAt(0).toUpperCase() + gender.slice(1)}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="form-grid">
        <div className="form-group">
          <label className="form-label">Height (cm)</label>
          <input
            type="number"
            value={formData.height}
            onChange={(e) => handleInputChange('height', e.target.value)}
            className="form-input"
            placeholder="Enter your height"
          />
        </div>
        <div className="form-group">
          <label className="form-label">Current Weight (kg)</label>
          <input
            type="number"
            value={formData.weight}
            onChange={(e) => handleInputChange('weight', e.target.value)}
            className="form-input"
            placeholder="Enter your weight"
          />
        </div>
      </div>

      <div className="form-grid">
        <div className="form-group">
          <label className="form-label">Target Weight (kg)</label>
          <input
            type="number"
            value={formData.targetWeight}
            onChange={(e) => handleInputChange('targetWeight', e.target.value)}
            className="form-input"
            placeholder="Enter target weight"
          />
        </div>
        <div className="form-group">
          <label className="form-label">Timeline (weeks)</label>
          <input
            type="number"
            value={formData.timeline}
            onChange={(e) => handleInputChange('timeline', e.target.value)}
            className="form-input"
            placeholder="Enter timeline"
          />
        </div>
      </div>
    </div>
  );

  const renderStep2 = () => (
    <div className="space-y-6">
      <div>
        <label className="form-label mb-3">Activity Level</label>
        <div className="activity-options">
          {activityLevels.map(level => (
            <button
              key={level.value}
              onClick={() => handleInputChange('activityLevel', level.value)}
              className={`activity-btn ${formData.activityLevel === level.value ? 'selected' : ''}`}
            >
              {level.label}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="form-label mb-3">Pre-existing Conditions</label>
        <div className="condition-grid">
          {conditions.map(condition => (
            <button
              key={condition}
              onClick={() => toggleArray('conditions', condition)}
              className={`condition-btn ${formData.conditions.includes(condition) ? 'selected-condition' : ''}`}
            >
              {condition}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="form-label mb-3">Allergies</label>
        <div className="condition-grid">
          {allergies.map(allergy => (
            <button
              key={allergy}
              onClick={() => toggleArray('allergies', allergy)}
              className={`condition-btn ${formData.allergies.includes(allergy) ? 'selected-allergy' : ''}`}
            >
              {allergy}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="form-label mb-3">Diet Preference</label>
        <div className="diet-grid">
          {['none', 'vegetarian', 'vegan', 'keto'].map(pref => (
            <button
              key={pref}
              onClick={() => handleInputChange('dietPreference', pref)}
              className={`diet-btn ${formData.dietPreference === pref ? 'selected' : ''}`}
            >
              {pref.charAt(0).toUpperCase() + pref.slice(1)}
            </button>
          ))}
        </div>
      </div>
    </div>
  );

  const renderResults = () => {
    if (!results) return null;

    return (
      <div className="results-section">
        <div className="stats-card">
          <h3>Your Personalized Plan</h3>
          <div className="stats-grid">
            <div className="stat-item">
              <div className="stat-value emerald">{results.target_calories}</div>
              <div className="stat-label">Daily Calories</div>
            </div>
            <div className="stat-item">
              <div className="stat-value blue">{results.macros.protein}g</div>
              <div className="stat-label">Protein</div>
            </div>
            <div className="stat-item">
              <div className="stat-value orange">{results.macros.carbs}g</div>
              <div className="stat-label">Carbs</div>
            </div>
            <div className="stat-item">
              <div className="stat-value purple">{results.macros.fats}g</div>
              <div className="stat-label">Fats</div>
            </div>
          </div>
        </div>

        <div className="meal-card">
          <div className="meal-card-header">
            <Utensils className="icon" />
            <h3>Meal Plan</h3>
          </div>
          <div className="meal-list">
            {results.meal_plan.map((meal, idx) => (
              <div key={idx} className="meal-item">
                <div className="meal-header">
                  <h4 className="meal-name">{meal.meal}</h4>
                  <span className="meal-calories">{meal.calories} cal</span>
                </div>
                <ul className="meal-options">
                  {meal.options.map((option, i) => (
                    <li key={i} className="meal-option">• {option}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <div className="exercise-card">
          <div className="exercise-card-header">
            <Activity className="icon" />
            <h3>Exercise Plan</h3>
          </div>
          <div className="exercise-list">
            {results.exercise_plan.map((exercise, idx) => (
              <div key={idx} className="exercise-item">
                <div>
                  <div className="exercise-day">{exercise.day}</div>
                  <div className="exercise-activity">{exercise.activity}</div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div className="exercise-duration">{exercise.duration}</div>
                  <div className={`exercise-intensity ${
                    exercise.intensity === 'High' ? 'intensity-high' :
                    exercise.intensity === 'Moderate' ? 'intensity-moderate' :
                    'intensity-light'
                  }`}>
                    {exercise.intensity}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="warning-box">
          <p className="warning-text">
            <strong>Important:</strong> This is a general guideline. Please consult with a healthcare professional or registered dietitian before starting any new diet or exercise program, especially if you have pre-existing conditions.
          </p>
        </div>
      </div>
    );
  };

  return (
    <div className="nutrition-app">
      <div className="nutrition-container">
        <div className="nutrition-card">
          <div className="nutrition-header">
            <div className="nutrition-header-content">
              <Heart className="icon-large" />
              <h1>Nutritional Assistant</h1>
            </div>
            <p>Your personalized path to health and wellness</p>
          </div>

          {step < 3 && (
            <div className="progress-bar">
              <div className="progress-steps">
                <div className={`progress-step ${step >= 1 ? 'active' : 'inactive'}`}>
                  <div className={`step-circle ${step >= 1 ? 'active' : 'inactive'}`}>1</div>
                  <span>Basic Info</span>
                </div>
                <ChevronRight className="progress-arrow" />
                <div className={`progress-step ${step >= 2 ? 'active' : 'inactive'}`}>
                  <div className={`step-circle ${step >= 2 ? 'active' : 'inactive'}`}>2</div>
                  <span>Lifestyle & Health</span>
                </div>
                <ChevronRight className="progress-arrow" />
                <div className={`progress-step ${step >= 3 ? 'active' : 'inactive'}`}>
                  <div className={`step-circle ${step >= 3 ? 'active' : 'inactive'}`}>3</div>
                  <span>Your Plan</span>
                </div>
              </div>
            </div>
          )}

          <div className="form-content">
            {step === 1 && renderStep1()}
            {step === 2 && renderStep2()}
            {step === 3 && renderResults()}
          </div>

          <div className="form-footer">
            <div className="footer-left">
              {step > 1 && step < 3 && (
                <button
                  onClick={() => setStep(step - 1)}
                  className="btn btn-secondary"
                >
                  Back
                </button>
              )}
            </div>
            <div className="footer-right">
              {step < 2 && (
                <button
                  onClick={() => setStep(2)}
                  disabled={!canProceed()}
                  className="btn btn-primary"
                >
                  Next Step
                </button>
              )}
              {step === 2 && (
                <button
                  onClick={generatePlan}
                  disabled={!canProceed() || loading}
                  className="btn btn-primary"
                >
                  {loading && <Loader2 className="spinner" size={16} />}
                  {loading ? 'Generating...' : 'Generate My Plan'}
                </button>
              )}
              {step === 3 && (
                <button
                  onClick={() => {
                    setStep(1);
                    setResults(null);
                  }}
                  className="btn btn-primary"
                >
                  Start Over
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}