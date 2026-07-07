from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import pickle
import json
import numpy as np
import os
import psycopg2
import psycopg2.extras
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from dotenv import load_dotenv

load_dotenv()  

app = Flask(__name__)
app.secret_key = 'career_ai_secret_key_2024'


DATABASE_URL = os.getenv('DATABASE_URL')  

def get_db():
    conn = psycopg2.connect(DATABASE_URL)
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id       SERIAL PRIMARY KEY,
            name     TEXT    NOT NULL,
            email    TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL,
            created  TIMESTAMP DEFAULT NOW()
        )
    ''')
    conn.commit()
    cur.close()
    conn.close()

init_db()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

BASE = os.path.dirname(__file__)

with open(os.path.join(BASE, 'model/rf_model.pkl'), 'rb') as f:
    model = pickle.load(f)
with open(os.path.join(BASE, 'model/mlb_skills.pkl'), 'rb') as f:
    mlb_skills = pickle.load(f)
with open(os.path.join(BASE, 'model/mlb_interests.pkl'), 'rb') as f:
    mlb_interests = pickle.load(f)
with open(os.path.join(BASE, 'model/le_career.pkl'), 'rb') as f:
    le_career = pickle.load(f)
with open(os.path.join(BASE, 'model/edu_map.pkl'), 'rb') as f:
    edu_map = pickle.load(f)
with open(os.path.join(BASE, 'model/metadata.json'), 'r') as f:
    metadata = json.load(f)

CAREER_INFO = {
    "Data Scientist": {"icon":"📊","desc":"Analyze complex data to extract insights using statistics and ML.","roadmap":["Python & Statistics","Pandas & NumPy","Machine Learning (Scikit-learn)","Data Visualization","SQL & Databases","Deep Learning Basics"]},
    "Software Engineer": {"icon":"💻","desc":"Design and build software systems and applications.","roadmap":["Data Structures & Algorithms","OOP Concepts","Version Control (Git)","System Design","APIs & Frameworks","Testing & CI/CD"]},
    "Machine Learning Engineer": {"icon":"🤖","desc":"Build, deploy, and scale ML models in production.","roadmap":["Python & Math","ML Algorithms","TensorFlow / PyTorch","MLOps & Deployment","Cloud Platforms","Model Optimization"]},
    "AI Researcher": {"icon":"🔬","desc":"Advance the field of AI through theoretical and experimental research.","roadmap":["Linear Algebra & Calculus","Deep Learning Theory","Research Paper Reading","Python & PyTorch","NLP / CV","Publishing Research"]},
    "UX Designer": {"icon":"🎨","desc":"Design intuitive and beautiful user interfaces and experiences.","roadmap":["Design Principles","Figma / Adobe XD","User Research Methods","Wireframing & Prototyping","Usability Testing","HTML/CSS Basics"]},
    "Cybersecurity Analyst": {"icon":"🔐","desc":"Protect systems and networks from cyber threats.","roadmap":["Networking Fundamentals","Operating Systems","Security Protocols","Ethical Hacking","SIEM Tools","Certifications (CompTIA, CEH)"]},
    "Full Stack Developer": {"icon":"🌐","desc":"Build both frontend and backend of web applications.","roadmap":["HTML/CSS/JavaScript","React or Vue","Node.js or Django","Databases (SQL/NoSQL)","REST APIs","Deployment & DevOps"]},
    "Data Analyst": {"icon":"📈","desc":"Interpret data to help businesses make better decisions.","roadmap":["Excel & SQL","Python (Pandas)","Data Visualization (Tableau/Power BI)","Statistics","Business Intelligence","Reporting Dashboards"]},
    "DevOps Engineer": {"icon":"⚙️","desc":"Bridge development and operations for fast, reliable software delivery.","roadmap":["Linux & Shell Scripting","Docker & Kubernetes","CI/CD Pipelines","Cloud (AWS/GCP/Azure)","Infrastructure as Code","Monitoring Tools"]},
    "Cloud Engineer": {"icon":"☁️","desc":"Design and manage cloud infrastructure and services.","roadmap":["Networking Basics","Cloud Platform (AWS/Azure/GCP)","Virtualization","Security in Cloud","DevOps Practices","Cloud Certifications"]},
}

DEFAULT_CAREER_INFO = {"icon":"🎯","desc":"A specialized career path matched to your unique skills and interests.","roadmap":["Core Domain Knowledge","Industry Tools & Technologies","Practical Projects","Certifications","Professional Networking","Continuous Learning"]}


def predict_career(age, education, skills_list, interests_list):
    edu_enc = edu_map.get(education, 0)
    skills_vec = mlb_skills.transform([skills_list])
    interests_vec = mlb_interests.transform([interests_list])
    X = np.hstack([[age, edu_enc], skills_vec[0], interests_vec[0]]).reshape(1, -1)
    probs = model.predict_proba(X)[0]
    top3_idx = np.argsort(probs)[::-1][:3]
    results = []
    for idx in top3_idx:
        career = le_career.classes_[idx]
        info = CAREER_INFO.get(career, DEFAULT_CAREER_INFO)
        results.append({"career": career, "score": round(float(probs[idx]) * 100, 1), "icon": info["icon"], "desc": info["desc"], "roadmap": info["roadmap"]})
    return results




@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm', '')

        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('register.html')
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute('SELECT id FROM users WHERE email=%s', (email,))
        existing = cur.fetchone()

        if existing:
            cur.close(); conn.close()
            flash('An account with this email already exists.', 'danger')
            return render_template('register.html')

        hashed = generate_password_hash(password)
        cur.execute('INSERT INTO users (name, email, password) VALUES (%s,%s,%s) RETURNING *', (name, email, hashed))
        user = cur.fetchone()
        conn.commit()
        cur.close(); conn.close()

        session['user_id']    = user['id']
        session['user_name']  = user['name']
        session['user_email'] = user['email']
        flash(f'Welcome, {name}! Your account has been created.', 'success')
        return redirect(url_for('index'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute('SELECT * FROM users WHERE email=%s', (email,))
        user = cur.fetchone()
        cur.close(); conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id']    = user['id']
            session['user_name']  = user['name']
            session['user_email'] = user['email']
            flash(f'Welcome back, {user["name"]}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))



@app.route('/')
def index():
    return render_template('index.html')


@app.route('/assess')
@login_required
def assess():
    return render_template('assess.html',
                           all_skills=sorted(metadata['all_skills']),
                           all_interests=sorted(metadata['all_interests']))


@app.route('/predict', methods=['POST'])
@login_required
def predict():
    data      = request.get_json()
    age       = int(data.get('age', 22))
    education = data.get('education', "Bachelor's")
    skills    = data.get('skills', [])
    interests = data.get('interests', [])

    if not skills or not interests:
        return jsonify({"error": "Please select at least one skill and one interest."}), 400

    results = predict_career(age, education, skills, interests)
    session['last_result']  = results
    session['user_profile'] = {'age': age, 'education': education, 'skills': skills, 'interests': interests}
    return jsonify({"results": results})


@app.route('/result')
@login_required
def result():
    results = session.get('last_result')
    profile = session.get('user_profile')
    if not results:
        return redirect(url_for('assess'))
    return render_template('result.html', results=results, profile=profile)


@app.route('/api/model-info')
def model_info():
    return jsonify({"accuracy": f"{metadata['accuracy']*100:.1f}%", "total_careers": len(metadata['all_careers']), "total_skills": len(metadata['all_skills']), "total_interests": len(metadata['all_interests']), "algorithm": "Random Forest (200 trees)", "dataset_size": 2000})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
