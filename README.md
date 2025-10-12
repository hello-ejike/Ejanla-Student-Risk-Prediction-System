# Ejanla Student Risk Prediction System

## 📖 Overview

The Ejanla Student Risk Prediction System is an intelligent machine learning solution designed to identify students at academic risk and provide actionable intervention recommendations. By analyzing academic performance, attendance patterns, and study behaviors, the system helps educators proactively support struggling students before they fail.

## 🎯 Key Features

- **Predictive Analytics**: Machine learning model predicting student risk categories (Safe, At-Risk, Failing)
- **Multi-Factor Analysis**: Evaluates academic scores, attendance, study habits, and performance trends
- **Intelligent Recommendations**: Generates personalized intervention strategies based on identified issues
- **Subject-Specific Guidance**: Tailored advice for Mathematics, English, Science, and Social Studies
- **Priority-Based Reporting**: Categorizes interventions by urgency (High, Medium, Low)
- **Timeline Management**: Automated follow-up schedules based on student risk level
- **CLI Interface**: Interactive command-line tool for quick student risk assessments

## 🏗️ System Architecture

### Core Components

```
├── main.py                    # Model training pipeline
├── cli.py                     # Interactive prediction interface
├── database.py                # MySQL database connection handler
├── feature_engineering.py     # Data preprocessing and feature creation
├── mod.py                     # Model training and evaluation (ModelTrainer)
├── predictor.py               # Risk prediction engine (RiskPredictor)
└── recommender.py             # Intervention recommendation engine (Recommender)
```

### Data Flow

1. **Data Collection**: Student data retrieved from MySQL database (demographics, academics, attendance)
2. **Feature Engineering**: Raw data transformed into meaningful features
3. **Model Training**: Gradient Boosting Classifier trained with SMOTE for class balance
4. **Prediction**: Trained model predicts risk categories for students
5. **Recommendations**: Intelligent system generates intervention strategies
6. **Reporting**: Comprehensive reports exported for educators

## 🔧 Technical Stack

- **Language**: Python 3.12+
- **ML Framework**: scikit-learn (Gradient Boosting Classifier)
- **Data Processing**: pandas, numpy
- **Database**: MySQL (mysql-connector-python)
- **Class Balancing**: imbalanced-learn (SMOTE)
- **Model Persistence**: joblib
- **Configuration**: python-dotenv

## 📊 Machine Learning Model

### Algorithm
- **Model**: Gradient Boosting Classifier
- **Parameters**:
  - n_estimators: 200
  - learning_rate: 0.1
  - max_depth: 6
  - subsample: 0.8

### Class Imbalance Handling
- **Technique**: SMOTE (Synthetic Minority Over-sampling Technique)
- **Purpose**: Ensures balanced representation of all risk categories during training

### Risk Categories
- **Failing**: Final score < 40%
- **At-Risk**: Final score 40-50%
- **Safe**: Final score ≥ 50%

### Key Features
- Age
- Gender
- Subject name
- Current class
- Attendance percentage
- Term and exam year
- Cramming index (exam score vs. continuous assessment discrepancy)

## 🚀 Setup Instructions

### Prerequisites

1. **Python 3.12 or higher**
2. **MySQL Database** with the following tables:
   - `Students` (demographics)
   - `Exam_Record` (academic records)
   - `Term_Attendance` (attendance data)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/hello-ejike/Ejanla-Student-Risk-Prediction-System.git
cd Ejanla-Student-Risk-Prediction-System
```

2. **Install dependencies**
```bash
pip install pandas numpy scikit-learn mysql-connector-python python-dotenv imbalanced-learn joblib
```

3. **Configure database connection**

Create a `.env` file in the project root:
```env
DB_HOST=localhost
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=your_database_name
DB_PORT=3306
```

4. **Database Schema Requirements**

Ensure your MySQL database has the following tables:

**Students Table**:
- student_id (INT, PRIMARY KEY)
- first_name (VARCHAR)
- last_name (VARCHAR)
- date_of_birth (DATE)
- gender (VARCHAR)
- enrollment_date (DATE)

**Exam_Record Table**:
- id (INT, PRIMARY KEY)
- student_id (INT, FOREIGN KEY)
- subject_name (VARCHAR)
- CA_score (DECIMAL)
- Exam_Score (DECIMAL)
- current_class (VARCHAR)
- term (VARCHAR)
- exam_year (INT)

**Term_Attendance Table**:
- id (INT, PRIMARY KEY)
- student_id (INT, FOREIGN KEY)
- term (VARCHAR)
- attendance_percentage (DECIMAL)

## 💻 Usage

### Training the Model

Run the main pipeline to fetch data, engineer features, and train the model:

```bash
python main.py
```

This will:
1. Connect to the database
2. Fetch all student data
3. Perform feature engineering
4. Train the machine learning model with SMOTE
5. Evaluate model performance
6. Save the trained model to `student_risk_model.joblib`
7. Display sample predictions

### Making Predictions (CLI)

Use the interactive CLI for individual student predictions:

```bash
python cli.py
```

The CLI will:
1. Prompt you to enter a student ID
2. Fetch the student's latest term records
3. Generate risk predictions for all subjects
4. Display a comprehensive intervention report
5. Export recommendations to a timestamped text file

**Example Output**:
```
================================================================================
INTERVENTION REPORT FOR: IFEANYI OGUNDIPE (2)
CLASS: JSS 3 | TERM: Third Term, 2025
================================================================================

HIGH PRIORITY INTERVENTIONS
---------------------------

Student: Ifeanyi Ogundipe (ID: 2)
Subject: Mathematics
Prediction: At-Risk (Confidence: 0.58)
Issues: Poor Performance, Poor Study Habits, Critical Attendance

Recommendations:
  • URGENT: Attendance is critically low (69.6%). Immediate parent conference required.
  • Performance below expectations (average: 42.0%) in Mathematics.
  • Inconsistent study patterns detected (cramming index: 0.38).

Subject-Specific Advice: Focus on fundamental concepts using visual aids...

Timeline:
  • Immediate Action Deadline: 2025-08-19
  • First Review: 2025-08-24
  • Progress Check: 2025-08-31
  • Major Review: 2025-09-14
```

## 📈 Recommendation Engine

### Urgency Levels

**High Priority**:
- Immediate actions within 48 hours
- Daily check-ins with guidance counselor
- Emergency parent-teacher conference
- Individualized learning plan (ILP)

**Medium Priority**:
- Parent notification within one week
- Weekly progress monitoring
- Bi-weekly tutoring sessions
- Study skills workshop enrollment

**Low Priority / Enrichment**:
- Monthly progress review
- Optional enrichment activities
- Peer tutoring opportunities (as tutor)
- Advanced project assignments

### Issue Detection

The system identifies:
- **Attendance Issues**: Critical (<70%), Low (<80%), Moderate (<90%)
- **Performance Issues**: Severe (<40%), Poor (<60%), Below Average (<70%)
- **Study Habit Issues**: Severe cramming (>0.5 index), Poor habits (>0.3 index)
- **Declining Trends**: Rapid decline (>-10 points), Declining (>-5 points)
- **CA Performance**: Poor (<40%), Low (<60%)

### Subject-Specific Strategies

**Mathematics**:
- Visual aids and step-by-step problem solving
- Daily practice (15-20 minutes)
- Spaced repetition for formulas

**English**:
- Daily reading (20 minutes)
- Vocabulary building
- Regular writing practice

**Science**:
- Hands-on experiments
- Concept mapping
- Real-world applications

**Social Studies**:
- Multimedia resources
- Timeline creation
- Current events connections

## 📁 Output Files

### Model File
- `student_risk_model.joblib`: Trained model with encoder, scaler, and feature list

### Recommendation Reports
- `student_recommendations_YYYYMMDD_HHMMSS.txt`: Timestamped intervention reports

## 🔍 Model Evaluation Metrics

The system provides:
- **Test Accuracy**: Overall prediction accuracy
- **Classification Report**: Precision, recall, F1-score per class
- **Confusion Matrix**: Detailed prediction breakdown
- **Feature Importance**: Top contributing features to predictions

## 🛡️ Data Privacy & Security

- Database credentials stored securely in `.env` file (not tracked in git)
- SSL can be enabled/disabled for database connections
- No sensitive student data in output logs
- Model predictions are confidence-scored for transparency

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:
1. Fork the repository
2. Create a feature branch
3. Make your changes with clear commit messages
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is intended for educational purposes. Please ensure compliance with local data privacy regulations when handling student data.

## 👥 Authors

- **Ejike** - Initial work and development

## 🙏 Acknowledgments

- Built using scikit-learn and imbalanced-learn
- Inspired by the need for proactive student intervention systems
- Designed to support educators in identifying at-risk students early

## 📞 Support

For issues, questions, or suggestions:
- Open an issue in the GitHub repository
- Contact the development team

---

**Note**: Always ensure you have proper authorization and comply with educational data privacy regulations (e.g., FERPA, GDPR) when deploying this system in production environments.
