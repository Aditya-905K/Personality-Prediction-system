# 🧠 Personality Type Prediction using Logistic Regression

A machine learning project that predicts whether a person is an **Introvert**, **Extrovert**, or **Ambivert** from 26 behavioral and social trait scores. It includes a full training notebook and an interactive **Streamlit** web app.

Website URL : https://aditya-905k-personality-prediction-system-app-nnfowc.streamlit.app/

> ⚠️ **Read this first:** the dataset is **synthetic**, and the model scores ~99.6% accuracy because the labels were generated from the features. This is a learning project, **not** a validated psychological tool. See [Limitations](#-limitations).

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Project Structure](#-project-structure)
- [Dataset](#-dataset)
- [Methodology](#-methodology)
- [Results](#-results)
- [Installation](#-installation)
- [Running the App](#-running-the-app)
- [Using the Model in Code](#-using-the-model-in-code)
- [Limitations](#-limitations)
- [Future Improvements](#-future-improvements)
- [Tech Stack](#-tech-stack)

---

## 🔍 Overview

| Item | Details |
|---|---|
| **Task** | Multi-class classification (3 classes) |
| **Algorithm** | Logistic Regression (scikit-learn, multinomial / lbfgs) |
| **Input** | 26 numeric trait scores |
| **Output** | Introvert / Extrovert / Ambivert + class probabilities |
| **Interface** | Streamlit web app with 1–10 sliders |

---

## 📁 Project Structure

```
├── personality_prediction.ipynb   # EDA, training, evaluation, model export
├── app.py                         # Streamlit web application
├── personality_model.pkl          # Trained Logistic Regression model
├── scaler.pkl                     # Fitted StandardScaler
├── features.pkl                   # Ordered list of the 26 input features
└── README.md
```

---

## 📊 Dataset

- **Size:** 20,000 rows × 30 columns (29 numeric features + 1 target)
- **Target:** `personality_type` → Introvert, Extrovert, Ambivert
- **Missing values:** none · **Feature range:** 0–10
- **Source:** synthetic personality dataset (`personality_synthetic_dataset.csv`)

### Features used (26)

| Category | Features |
|---|---|
| **Social** | `social_energy`, `alone_time_preference`, `talkativeness`, `group_comfort`, `party_liking`, `public_speaking_comfort`, `friendliness`, `online_social_usage`, `work_style_collaborative` |
| **Cognitive** | `deep_reflection`, `listening_skill`, `empathy`, `curiosity`, `reading_habit` |
| **Behavioral** | `leadership`, `risk_taking`, `excitement_seeking`, `adventurousness`, `spontaneity`, `decision_speed` |
| **Lifestyle** | `organization`, `routine_preference`, `planning`, `sports_interest`, `travel_desire`, `gadget_usage` |

### Features dropped (3)

`emotional_stability`, `stress_handling`, and `creativity` were removed. A one-way **ANOVA (F-test)** showed they do **not** differ significantly across personality types (p = 0.16, 0.45, 0.97).

The strongest separating features were `party_liking`, `alone_time_preference`, `public_speaking_comfort`, `talkativeness`, `excitement_seeking`, and `social_energy`.

---

<<<<<<< HEAD
## ⚙️ Methodology
=======
## 🔧 Methodology
>>>>>>> a91e0152c6de5a795d069107a6ec15e808476d02

1. **EDA**: null/duplicate checks, class balance (count plot), distribution plots, pair plots
2. **Feature selection**: ANOVA F-test per feature against the target
3. **Encoding**: `LabelEncoder` on the target

   | Label | Class |
   |---|---|
   | 0 | Ambivert |
   | 1 | Extrovert |
   | 2 | Introvert |

4. **Scaling**: `StandardScaler` (fit on the features, saved to `scaler.pkl`)
5. **Split**: 80% train / 20% test (`random_state=42`)
6. **Model**: `LogisticRegression()` with default parameters (`C=1.0`, `penalty='l2'`, `solver='lbfgs'`, `max_iter=100`)
7. **Evaluation**: accuracy, confusion matrix, classification report
8. **Export**: model, scaler, and feature list saved with `pickle`

---

## 📈 Results

Evaluated on the 4,000-row held-out test set:

| Metric | Value |
|---|---|
| **Accuracy** | **99.6%** |
| Precision / Recall / F1 (all classes) | ≈ 0.99 – 1.00 |

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Ambivert (0) | 0.99 | 1.00 | 0.99 | 1261 |
| Extrovert (1) | 1.00 | 1.00 | 1.00 | 1426 |
| Introvert (2) | 1.00 | 1.00 | 1.00 | 1313 |

Near-perfect scores on synthetic data mean the classes are almost linearly separable by construction. They say very little about how this would perform on real people.

---

## 🛠 Installation

```bash
git clone <your-repo-url>
cd <your-repo-folder>

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install streamlit pandas numpy scikit-learn matplotlib seaborn scipy
```

> **Tip:** the pickles were created with **scikit-learn 1.6.1**. Pin that version (`pip install scikit-learn==1.6.1`) to avoid `InconsistentVersionWarning` and possible incompatibilities.

---

## 🚀 Running the App

```bash
streamlit run app.py
```

Set each slider (1–10) to describe yourself, click **Predict My Personality**, and the app shows:

- the predicted personality type
- a probability bar chart and table for all three classes

---

## 💻 Using the Model in Code

```python
import pickle
import pandas as pd

model    = pickle.load(open("personality_model.pkl", "rb"))
features = pickle.load(open("features.pkl", "rb"))

sample = pd.DataFrame([{f: 5 for f in features}], columns=features)
sample["social_energy"] = 9
sample["party_liking"] = 9
sample["alone_time_preference"] = 2

labels = {0: "Ambivert", 1: "Extrovert", 2: "Introvert"}
print(labels[model.predict(sample)[0]])
```
<img width="4032" height="2908" alt="aditya-905k-personality-prediction-system-diagram" src="https://github.com/user-attachments/assets/1722923b-46e8-42f7-898c-5f85247f3050" />

---

<<<<<<< HEAD
## ⚠️ Limitations
=======
## 🚧 Limitations
>>>>>>> a91e0152c6de5a795d069107a6ec15e808476d02

- **Synthetic data.** Labels were generated from the features, so ~99.6% accuracy reflects the data-generation rule, not real-world predictive power.
- **Not psychology.** Introvert/Ambivert/Extrovert is a simplification. This is not a clinical or scientifically validated assessment.
- **Self-report bias.** Real users rate themselves inconsistently, and the model has never seen noisy human input.
- **Slider range.** The app uses 1–10 while training data spans 0–10.
- **Pickle portability.** Pickles are tied to the scikit-learn version, and should only be loaded from trusted sources.

---

## 🔮 Future Improvements

- Retrain using a scikit-learn `Pipeline` (scaler + model in one object)
- Add `stratify=y`, cross-validation, and a `max_iter` that converges
- Compare with Random Forest / Gradient Boosting / SVM
- Inspect coefficients to explain which traits drive each class
- Evaluate on a real, human-labelled dataset
- Deploy on Streamlit Community Cloud

---

## 🧰 Tech Stack

Python · Pandas · NumPy · scikit-learn · SciPy · Matplotlib · Seaborn · Streamlit

---

## 👤 Author

**Aditya Kumar**: B.Tech student, learning machine learning and building projects with Python.
