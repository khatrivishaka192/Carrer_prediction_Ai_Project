# 🎯 AI-Driven Career Recommender — Flask + Scikit-learn

**SZABIST University | Department of Computer Science**  
Instructor: Usama Khalid | Qamber Ali

---

## 📁 Project Structure

```
career_ai_app/
│
├── app.py                  ← Flask web application (main entry point)
├── train_model.py          ← Standalone AI model training script
├── requirements.txt        ← Python dependencies
│
├── data/
│   └── career_data.csv     ← Dataset (2,000 career profiles)
│
├── model/                  ← Auto-generated after running train_model.py
│   ├── rf_model.pkl        ← Trained Random Forest model
│   ├── mlb_skills.pkl      ← Skills multi-label binarizer
│   ├── mlb_interests.pkl   ← Interests multi-label binarizer
│   ├── le_career.pkl       ← Career label encoder
│   ├── edu_map.pkl         ← Education mapping
│   └── metadata.json       ← Model info & accuracy
│
├── templates/
│   ├── index.html          ← Landing page
│   ├── assess.html         ← 3-step assessment form
│   └── result.html         ← AI results + roadmap
│
└── static/
    ├── css/style.css       ← Dark theme stylesheet
    └── js/assess.js        ← Assessment form logic
```

---

## ⚙️ Setup in VS Code (Step by Step)

### Step 1 — Clone / Open Project
Open the `career_ai_app/` folder in VS Code:
```
File → Open Folder → Select career_ai_app/
```

### Step 2 — Create Virtual Environment
Open the VS Code terminal (`Ctrl + `` ` ``):
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- `flask` — web framework
- `scikit-learn` — Random Forest, LabelEncoder, MultiLabelBinarizer, train_test_split, accuracy_score
- `pandas` — CSV loading & data processing
- `numpy` — feature matrix operations

### Step 4 — Train the AI Model
```bash
python train_model.py
```

Output example:
```
[1/5] Loading dataset...     ✅ Loaded 2000 records
[2/5] Engineering features... ✅ Feature matrix: (2000, 169)
[3/5] Splitting dataset...   ✅ Train: 1600 | Test: 400
[4/5] Training Random Forest (200 trees)...
      ✅ Test Accuracy: 93.50%
[5/5] Saving model artifacts...
      ✅ model/rf_model.pkl
      ✅ model/metadata.json
      ...
```

### Step 5 — Run the Flask App
```bash


```

Open your browser: **http://127.0.0.1:5000**

---

## 🤖 AI / ML Details

| Component | Detail |
|-----------|--------|
| Algorithm | Random Forest Classifier |
| Trees | 200 estimators |
| Accuracy | **93.5%** on test set |
| Dataset | 2,000 career profiles |
| Features | 169 (age + education + 126 skills + 41 interests) |
| Target | 32 career categories |
| Train/Test Split | 80% / 20% (stratified) |
| Libraries | scikit-learn, pandas, numpy |

### Feature Engineering
- **Age** — raw integer
- **Education** — ordinal encoding: Bachelor's=0, Master's=1, PhD=2
- **Skills** — MultiLabelBinarizer (126 binary columns)
- **Interests** — MultiLabelBinarizer (41 binary columns)

### Output
Top 3 career predictions with:
- Confidence % score
- Career description
- 6-step personalized learning roadmap

---

## 🌐 Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Landing page |
| `/assess` | GET | 3-step assessment form |
| `/predict` | POST | AI prediction (JSON API) |
| `/result` | GET | Results page |
| `/api/model-info` | GET | Model accuracy & stats |

---

## 🔗 Technologies Used

| Layer | Technology |
|-------|-----------|
| Backend | Python Flask |
| AI/ML | Scikit-learn (Random Forest) |
| Data | Pandas, NumPy |
| Frontend | HTML5, CSS3, Bootstrap 5 |
| Scripting | Vanilla JavaScript (Fetch API) |

---

## 📋 Careers Covered (32 total)

Data Scientist, Software Engineer, Machine Learning Engineer, AI Researcher,  
UX Designer, Cybersecurity Analyst, Full Stack Developer, Data Analyst,  
DevOps Engineer, Cloud Engineer, NLP Engineer, Deep Learning Engineer,  
Backend Developer, Front-end Developer, Mobile Developer, Data Engineer,  
Business Analyst, Financial Analyst, Research Scientist, AI Specialist,  
Automation Engineer, Embedded Systems Engineer, Graphic Designer,  
Content Strategist, Digital Marketer, Marketing Manager, Project Manager,  
Research Analyst, UX Researcher, Cybersecurity Specialist, Biostatistician

---

## 👥 Team

- Vishaka Bai (2312223)
- Maheen Arshad (2312404)  
- Vandna (231222)
- Soam (231217)
