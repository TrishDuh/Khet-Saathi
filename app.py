from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configuration - Fix the database path
basedir = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(basedir, 'data', 'database.db')

def ensure_data_directory():
    """Ensure the data directory exists"""
    data_dir = os.path.join(basedir, 'data')
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"Created data directory: {data_dir}")

def init_db():
    """Initialize the database with sample data"""
    ensure_data_directory()  # Create directory first
    
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        # Create tables
        c.execute('''CREATE TABLE IF NOT EXISTS farms
                     (id INTEGER PRIMARY KEY, user_id TEXT, state TEXT, 
                      district TEXT, soil_type TEXT, ph REAL, area REAL)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS recommendations
                     (id INTEGER PRIMARY KEY, input_data TEXT, output_data TEXT, 
                      timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS suppliers
                     (id INTEGER PRIMARY KEY, name TEXT, type TEXT, 
                      phone TEXT, city TEXT, state TEXT)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS labour
                     (id INTEGER PRIMARY KEY, name TEXT, skill TEXT, 
                      phone TEXT, village TEXT, district TEXT)''')
        
        # Insert sample data for suppliers
        sample_suppliers = [
            ("Agri Seeds Hub", "Seeds", "900000001", "Pune", "Maharashtra"),
            ("GreenGrow Fert", "Fertilizers", "900000002", "Aurangabad", "Maharashtra"),
            ("Shield Pest Care", "Pesticides", "900000003", "Ahmedabad", "Gujarat"),
            ("Agro Machines Co", "Machinery", "900000004", "Surat", "Gujarat"),
        ]
        
        c.executemany("INSERT OR IGNORE INTO suppliers (name, type, phone, city, state) VALUES (?, ?, ?, ?, ?)", 
                      sample_suppliers)
        
        conn.commit()
        conn.close()
        print(f"Database initialized successfully at: {DATABASE}")
        
    except Exception as e:
        print(f"Database initialization error: {e}")
        raise

# Test database connection
def test_db_connection():
    """Test if we can connect to the database"""
    try:
        conn = sqlite3.connect(DATABASE)
        conn.close()
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

# Initialize database on startup
with app.app_context():
    init_db()
    test_db_connection()

# Your existing routes here...
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend')
def recommend_page():
    return render_template('recommend.html')

# ... rest of your routes
@app.route('/weather')
def weather_page():
    return render_template('weather.html')

@app.route('/mandi')
def mandi_page():
    return render_template('mandi.html')



@app.route('/suppliers')
def suppliers_page():
    return render_template('suppliers.html')

@app.route('/labour')
def labour_page():
    return render_template('labour.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/signup')
def signup_page():
    return render_template('signup.html')

@app.route('/feedback')
def feedback_page():
    return render_template('feedback.html')

@app.route('/api/recommendations', methods=['POST'])
def get_recommendations():
    """Get crop recommendations based on input parameters"""
    try:
        data = request.get_json()
        
        # Extract input parameters
        state = data.get('state')
        soil = data.get('soil')
        ph = data.get('ph', 6.5)
        area = data.get('area', 1.0)
        rain = data.get('rain', 120)
        temp = data.get('temp', 28)
        
        # Simple ML logic (replace with actual ML model)
        crops_data = [
            {"name": "Wheat", "score": 85, "yield": 18.5, "price": 2200, "risk": "Low", "water": "Medium"},
            {"name": "Rice", "score": 78, "yield": 16.0, "price": 2400, "risk": "Medium", "water": "High"},
            {"name": "Cotton", "score": 71, "yield": 14.5, "price": 6200, "risk": "Medium", "water": "Low"},
            {"name": "Tur", "score": 64, "yield": 12.0, "price": 7200, "risk": "Low", "water": "Low"},
            {"name": "Soybean", "score": 57, "yield": 10.5, "price": 5100, "risk": "High", "water": "Medium"}
        ]
        
        # Add some logic based on input parameters
        for crop in crops_data:
            if soil == "Black" and crop["name"] in ["Cotton", "Tur"]:
                crop["score"] += 5
            if ph > 7.0 and crop["name"] == "Wheat":
                crop["score"] += 3
        
        # Sort by score
        crops_data.sort(key=lambda x: x["score"], reverse=True)
        
        for i, crop in enumerate(crops_data):
            crop["why"] = ["Soil match", "Climate suitable", "Market demand"][0:2 + (i % 2)]
        
        # Store recommendation in database
        try:
            input_str = json.dumps(data)
            output_str = json.dumps(crops_data)
            
            conn = sqlite3.connect(DATABASE)
            c = conn.cursor()
            c.execute("INSERT INTO recommendations (input_data, output_data) VALUES (?, ?)",
                      (input_str, output_str))
            conn.commit()
            conn.close()
        except Exception as db_error:
            print(f"Database write error: {db_error}")
            # Continue anyway, don't fail the API call
        
        return jsonify({"success": True, "crops": crops_data})
        
    except Exception as e:
        print(f"Recommendation error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/health')
def health_check():
    db_status = test_db_connection()
    return jsonify({
        "status": "OK" if db_status else "ERROR",
        "message": "KhetSaathi API is running",
        "database": "Connected" if db_status else "Connection failed",
        "database_path": DATABASE
    })

if __name__ == '__main__':
    print(f"Starting Flask app...")
    print(f"Database will be at: {DATABASE}")
    app.run(debug=True, host='0.0.0.0', port=5000)
