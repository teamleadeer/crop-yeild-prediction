# app.py - Full code with all delta districts, more seasons & crops

import os
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# ---------- ngrok ----------
NGROK_AUTH_TOKEN = "3ABqD5WnwOtXyE6fQgGOeL2jmq2_6odqmLiT98kiSR4B9dJak"   # <-- இதை மாற்றவும்

try:
    from pyngrok import ngrok
    ngrok.set_auth_token(NGROK_AUTH_TOKEN)
    ngrok.kill()
    public_url = ngrok.connect(5000).public_url
    print(f"\n✅ ngrok public URL: {public_url}\n")
except Exception as e:
    print(f"⚠️ ngrok error: {e}. App will run only locally.")
    public_url = None

# ---------- Flask app ----------
app = Flask(__name__)

# ---------- மாடல் பயிற்சி (செயற்கைத் தரவு) ----------
np.random.seed(42)
n_samples = 1000

# அனைத்து டெல்டா மாவட்டங்கள்
districts = [
    'தஞ்சாவூர்',
    'திருவாரூர்',
    'நாகப்பட்டினம்',
    'மயிலாடுதுறை',
    'கடலூர்',
    'புதுக்கோட்டை',
    'திருச்சிராப்பள்ளி'
]

# புதிய பருவங்கள்
seasons = [
    'குறுவை',
    'சம்பா',
    'நவரை',
    'பிசனம்',
    'பின்பட்டம்',
    'கார்'
]

# புதிய பயிர் ரகங்கள்
crops = [
    'பொன்னி',
    'பிபிஆர்',
    'ஏடிடி',
    'சிஆர்1009',
    'கிச்சடி சம்பா',
    'இராஜதுரை',
    'மாப்பிள்ளை சம்பா'
]

data = {
    'district': np.random.choice(districts, n_samples),
    'season': np.random.choice(seasons, n_samples),
    'crop': np.random.choice(crops, n_samples),
    'temperature': np.random.uniform(25, 38, n_samples),
    'rainfall': np.random.uniform(200, 1500, n_samples),
    'humidity': np.random.uniform(30, 85, n_samples),
    'fertilizer': np.random.uniform(50, 200, n_samples),
    'irrigation_days': np.random.randint(10, 45, n_samples),
    'pest_attack': np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
}
df = pd.DataFrame(data)
df['yield_kg'] = (
    df['temperature'] * 15 + df['rainfall'] * 0.3 + df['humidity'] * 8 +
    df['fertilizer'] * 2.5 + df['irrigation_days'] * 10 - df['pest_attack'] * 200 +
    np.random.normal(0, 150, n_samples)
)
df['yield_kg'] = df['yield_kg'].clip(lower=500)

le_district = LabelEncoder()
le_season = LabelEncoder()
le_crop = LabelEncoder()
df['district_enc'] = le_district.fit_transform(df['district'])
df['season_enc'] = le_season.fit_transform(df['season'])
df['crop_enc'] = le_crop.fit_transform(df['crop'])

features = ['district_enc', 'season_enc', 'crop_enc', 'temperature', 'rainfall',
            'humidity', 'fertilizer', 'irrigation_days', 'pest_attack']
X = df[features]
y = df['yield_kg']
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)
print(f"✅ Model trained successfully with {len(districts)} districts, {len(seasons)} seasons, {len(crops)} crops!")

# ---------- Routes ----------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        district_enc = le_district.transform([data['district']])[0]
        season_enc = le_season.transform([data['season']])[0]
        crop_enc = le_crop.transform([data['crop']])[0]
        features = [[district_enc, season_enc, crop_enc,
                     data['temperature'], data['rainfall'], data['humidity'],
                     data['fertilizer'], data['irrigation_days'], data['pest_attack']]]
        pred = model.predict(features)[0]

        recommendations = []
        if pred < 1800:
            recommendations.append("⚠️ எதிர்பார்க்கப்படும் விளைச்சல் குறைவு. உர அளவை அதிகரிக்கவும்.")
            if data['temperature'] > 35:
                recommendations.append("🌡️ வெப்பநிலை அதிகம். தழைக்கூளம் பயன்படுத்தவும்.")
            if data['rainfall'] < 500:
                recommendations.append("💧 மழைப்பொழிவு குறைவு. சொட்டு நீர் பாசனம் மேற்கொள்ளவும்.")
        else:
            recommendations.append("✅ விளைச்சல் நன்றாக இருக்கும். தொடர்ந்து இதே முறையில் பயிரிடவும்.")
            recommendations.append("👍 மகசூல் அறுவடைக்கு தயாராகுங்கள்.")

        return jsonify({'yield': round(pred, 2), 'recommendations': recommendations})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)