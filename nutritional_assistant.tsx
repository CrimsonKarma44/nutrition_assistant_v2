import React, { useState } from 'react';
import { Activity, Heart, Target, TrendingDown, TrendingUp, Utensils, ChevronRight, Loader2 } from 'lucide-react';

export default function NutritionalAssistant() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    age: '',
    gender: '',
    height: '',
    weight: '',
    targetWeight: '',
    activityLevel: '',
    goalType: '',
    timeline: '',
    conditions: [],
    allergies: [],
    dietPreference: ''
  });
  const [results, setResults] = useState(null);

  const conditions = ['Diabetes', 'Hypertension', 'Heart Disease', 'PCOS', 'Thyroid', 'None'];
  const allergies = ['Dairy', 'Gluten', 'Nuts', 'Soy', 'Eggs', 'Shellfish', 'None'];
  const activityLevels = [
    { value: '1.2', label: 'Sedentary (little to no exercise)' },
    { value: '1.375', label: 'Lightly Active (1-3 days/week)' },
    { value: '1.55', label: 'Moderately Active (3-5 days/week)' },
    { value: '1.725', label: 'Very Active (6-7 days/week)' },
    { value: '1.9', label: 'Extremely Active (athlete)' }
  ];

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const toggleArray = (field, value) => {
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
      // This would be your Flask API endpoint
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
      // For demo purposes, show a message
      alert('Flask backend not connected. Please see the Python code below to set up the backend.');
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
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Age</label>
          <input
            type="number"
            value={formData.age}
            onChange={(e) => handleInputChange('age', e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
            placeholder="Enter your age"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Gender</label>
          <div className="flex gap-4">
            {['male', 'female'].map(gender => (
              <button
                key={gender}
                onClick={() => handleInputChange('gender', gender)}
                className={`flex-1 py-2 px-4 rounded-lg font-medium transition-colors ${
                  formData.gender === gender
                    ? 'bg-emerald-500 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {gender.charAt(0).toUpperCase() + gender.slice(1)}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Height (cm)</label>
          <input
            type="number"
            value={formData.height}
            onChange={(e) => handleInputChange('height', e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
            placeholder="Enter your height"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Current Weight (kg)</label>
          <input
            type="number"
            value={formData.weight}
            onChange={(e) => handleInputChange('weight', e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
            placeholder="Enter your weight"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Target Weight (kg)</label>
          <input
            type="number"
            value={formData.targetWeight}
            onChange={(e) => handleInputChange('targetWeight', e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
            placeholder="Enter target weight"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Timeline (weeks)</label>
          <input
            type="number"
            value={formData.timeline}
            onChange={(e) => handleInputChange('timeline', e.target.value)}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
            placeholder="Enter timeline"
          />
        </div>
      </div>
    </div>
  );

  const renderStep2 = () => (
    <div className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-3">Activity Level</label>
        <div className="space-y-2">
          {activityLevels.map(level => (
            <button
              key={level.value}
              onClick={() => handleInputChange('activityLevel', level.value)}
              className={`w-full text-left py-3 px-4 rounded-lg font-medium transition-colors ${
                formData.activityLevel === level.value
                  ? 'bg-emerald-500 text-white'
                  : 'bg-gray-50 text-gray-700 hover:bg-gray-100 border border-gray-200'
              }`}
            >
              {level.label}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-3">Pre-existing Conditions</label>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
          {conditions.map(condition => (
            <button
              key={condition}
              onClick={() => toggleArray('conditions', condition)}
              className={`py-2 px-3 rounded-lg text-sm font-medium transition-colors ${
                formData.conditions.includes(condition)
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-50 text-gray-700 hover:bg-gray-100 border border-gray-200'
              }`}
            >
              {condition}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-3">Allergies</label>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
          {allergies.map(allergy => (
            <button
              key={allergy}
              onClick={() => toggleArray('allergies', allergy)}
              className={`py-2 px-3 rounded-lg text-sm font-medium transition-colors ${
                formData.allergies.includes(allergy)
                  ? 'bg-red-500 text-white'
                  : 'bg-gray-50 text-gray-700 hover:bg-gray-100 border border-gray-200'
              }`}
            >
              {allergy}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-3">Diet Preference</label>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
          {['none', 'vegetarian', 'vegan', 'keto'].map(pref => (
            <button
              key={pref}
              onClick={() => handleInputChange('dietPreference', pref)}
              className={`py-2 px-3 rounded-lg text-sm font-medium transition-colors ${
                formData.dietPreference === pref
                  ? 'bg-emerald-500 text-white'
                  : 'bg-gray-50 text-gray-700 hover:bg-gray-100 border border-gray-200'
              }`}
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
      <div className="space-y-6">
        <div className="bg-gradient-to-r from-emerald-50 to-teal-50 rounded-xl p-6 border border-emerald-200">
          <h3 className="text-xl font-bold text-gray-800 mb-4">Your Personalized Plan</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-3xl font-bold text-emerald-600">{results.target_calories}</div>
              <div className="text-sm text-gray-600">Daily Calories</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600">{results.macros.protein}g</div>
              <div className="text-sm text-gray-600">Protein</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-orange-600">{results.macros.carbs}g</div>
              <div className="text-sm text-gray-600">Carbs</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-purple-600">{results.macros.fats}g</div>
              <div className="text-sm text-gray-600">Fats</div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="flex items-center gap-2 mb-4">
            <Utensils className="text-emerald-500" />
            <h3 className="text-lg font-bold text-gray-800">Meal Plan</h3>
          </div>
          <div className="space-y-4">
            {results.meal_plan.map((meal, idx) => (
              <div key={idx} className="border-l-4 border-emerald-500 pl-4">
                <div className="flex justify-between items-center mb-2">
                  <h4 className="font-semibold text-gray-800">{meal.meal}</h4>
                  <span className="text-sm text-gray-600">{meal.calories} cal</span>
                </div>
                <ul className="space-y-1">
                  {meal.options.map((option, i) => (
                    <li key={i} className="text-sm text-gray-600">• {option}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 border border-gray-200">
          <div className="flex items-center gap-2 mb-4">
            <Activity className="text-blue-500" />
            <h3 className="text-lg font-bold text-gray-800">Exercise Plan</h3>
          </div>
          <div className="space-y-3">
            {results.exercise_plan.map((exercise, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <div className="font-semibold text-gray-800">{exercise.day}</div>
                  <div className="text-sm text-gray-600">{exercise.activity}</div>
                </div>
                <div className="text-right">
                  <div className="text-sm font-medium text-gray-800">{exercise.duration}</div>
                  <div className={`text-xs ${
                    exercise.intensity === 'High' ? 'text-red-600' :
                    exercise.intensity === 'Moderate' ? 'text-orange-600' :
                    'text-green-600'
                  }`}>
                    {exercise.intensity}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
          <p className="text-sm text-amber-800">
            <strong>Important:</strong> This is a general guideline. Please consult with a healthcare professional or registered dietitian before starting any new diet or exercise program, especially if you have pre-existing conditions.
          </p>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-teal-50 to-cyan-50 p-4">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
          <div className="bg-gradient-to-r from-emerald-600 to-teal-600 text-white p-8">
            <div className="flex items-center gap-3 mb-2">
              <Heart className="w-10 h-10" />
              <h1 className="text-3xl font-bold">Nutritional Assistant</h1>
            </div>
            <p className="text-emerald-100">Your personalized path to health and wellness</p>
          </div>

          {step < 3 && (
            <div className="bg-gray-50 px-8 py-4 border-b border-gray-200">
              <div className="flex items-center gap-4">
                <div className={`flex items-center gap-2 ${step >= 1 ? 'text-emerald-600' : 'text-gray-400'}`}>
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 1 ? 'bg-emerald-600 text-white' : 'bg-gray-300'}`}>
                    1
                  </div>
                  <span className="font-medium">Basic Info</span>
                </div>
                <ChevronRight className="text-gray-400" />
                <div className={`flex items-center gap-2 ${step >= 2 ? 'text-emerald-600' : 'text-gray-400'}`}>
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 2 ? 'bg-emerald-600 text-white' : 'bg-gray-300'}`}>
                    2
                  </div>
                  <span className="font-medium">Lifestyle & Health</span>
                </div>
                <ChevronRight className="text-gray-400" />
                <div className={`flex items-center gap-2 ${step >= 3 ? 'text-emerald-600' : 'text-gray-400'}`}>
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 3 ? 'bg-emerald-600 text-white' : 'bg-gray-300'}`}>
                    3
                  </div>
                  <span className="font-medium">Your Plan</span>
                </div>
              </div>
            </div>
          )}

          <div className="p-8">
            {step === 1 && renderStep1()}
            {step === 2 && renderStep2()}
            {step === 3 && renderResults()}
          </div>

          <div className="bg-gray-50 px-8 py-4 flex justify-between border-t border-gray-200">
            {step > 1 && step < 3 && (
              <button
                onClick={() => setStep(step - 1)}
                className="px-6 py-2 text-gray-700 font-medium hover:text-gray-900 transition-colors"
              >
                Back
              </button>
            )}
            <div className={step === 1 ? 'w-full' : ''}>
              {step < 2 && (
                <button
                  onClick={() => setStep(2)}
                  disabled={!canProceed()}
                  className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                    canProceed()
                      ? 'bg-emerald-600 text-white hover:bg-emerald-700 ml-auto block'
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed ml-auto block'
                  }`}
                >
                  Next Step
                </button>
              )}
              {step === 2 && (
                <button
                  onClick={generatePlan}
                  disabled={!canProceed() || loading}
                  className={`px-6 py-2 rounded-lg font-medium transition-colors flex items-center gap-2 ${
                    canProceed() && !loading
                      ? 'bg-emerald-600 text-white hover:bg-emerald-700 ml-auto'
                      : 'bg-gray-300 text-gray-500 cursor-not-allowed ml-auto'
                  }`}
                >
                  {loading && <Loader2 className="w-4 h-4 animate-spin" />}
                  {loading ? 'Generating...' : 'Generate My Plan'}
                </button>
              )}
              {step === 3 && (
                <button
                  onClick={() => {
                    setStep(1);
                    setResults(null);
                  }}
                  className="px-6 py-2 bg-emerald-600 text-white rounded-lg font-medium hover:bg-emerald-700 transition-colors ml-auto block"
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