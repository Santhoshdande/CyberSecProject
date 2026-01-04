# Automated Vendor Contract Risk Assessment Framework

## Overview
This project is an automated framework for assessing vendor lock-in risks in SaaS contracts. It helps organizations identify problematic contract clauses, evaluate risk levels, and get actionable negotiation recommendations without requiring legal expertise.

## Project Structure

```
ireland-main/
├── application/          # Web Application (Frontend + Backend)
├── code/                # Core Framework Scripts
├── contracts/           # Sample Vendor Contracts (53 HTML files)
├── data/                # Analysis Results & Datasets
├── results/             # Phase Analysis Reports
└── README.md           # This file
```

---

## 1. APPLICATION FOLDER (`/application`)

### What It Is
A full-stack web application with React frontend and Flask backend that provides an interactive interface for contract risk assessment.

### Structure
```
application/
├── client/              # React Frontend (Vite)
│   ├── src/
│   │   ├── pages/       # Page components (Home, Upload, Questionnaire, Compare, Results)
│   │   ├── services/    # API integration
│   │   ├── App.jsx      # Main application component
│   │   └── index.css    # Global styles
│   └── package.json     # Dependencies
└── server/              # Flask Backend
    ├── app.py           # Main API server
    └── requirements.txt # Python dependencies
```

### How to Run

**Backend (Flask Server):**
```bash
cd application/server
pip install -r requirements.txt
python app.py
```
**Output:** API server runs at `http://localhost:5000`

**Frontend (React App):**
```bash
cd application/client
npm install
npm run dev
```
**Output:** Web interface runs at `http://localhost:5173`

### What You Get
- **Home Page:** Overview with statistics from 53 analyzed contracts
- **Upload Contract:** Upload HTML contract files for instant risk analysis
- **Questionnaire:** Answer guided questions if you don't have contract files
- **Compare Vendors:** Upload multiple contracts to compare risk levels
- **Results Page:** View risk scores, category breakdown, and negotiation recommendations
- **Download Reports:** Generate professional HTML reports

### API Endpoints
- `GET  /api/health` - Health check
- `POST /api/assess/upload` - Assess uploaded contract file
- `POST /api/assess/questionnaire` - Assess via questionnaire responses
- `POST /api/compare` - Compare multiple contracts
- `POST /api/report/generate` - Generate HTML report
- `GET  /api/templates/all` - Get negotiation templates
- `GET  /api/stats/overview` - Get analysis statistics
- `GET  /api/vendors/list` - Get list of analyzed vendors

---

## 2. CODE FOLDER (`/code`)

Contains all core Python scripts for the framework.

### Main Scripts

#### `risk_assessor.py`
**What:** Core risk assessment engine
**How to Run:**
```bash
python code/risk_assessor.py
```
**Output:** Analyzes contracts and generates risk scores with clause-level details

#### `assess_contract.py`
**What:** Command-line tool for single contract assessment
**How to Run:**
```bash
python code/assess_contract.py path/to/contract.html
```
**Output:** Risk score, category breakdown, and identified problematic clauses

#### `phase1_analyze_contracts.py`
**What:** Batch analyzer for multiple contracts
**How to Run:**
```bash
python code/phase1_analyze_contracts.py
```
**Output:**
- `data/phase1_clause_patterns.json` - Statistical patterns
- `data/phase1_extracted_clauses.csv` - All extracted clauses

#### `scoring_algorithm.py`
**What:** Implements the weighted scoring system
**Output:** Calculates risk scores (0-100) across 5 categories

#### `report_generator.py`
**What:** Generates professional HTML risk assessment reports
**How to Run:**
```bash
python code/report_generator.py
```
**Output:** HTML reports with visualizations and recommendations

#### `template_generator.py`
**What:** Generates negotiation templates and recommendations
**Uses:** `negotiation_templates.json` database

#### `interactive_assessment.py`
**What:** Interactive command-line questionnaire for contract assessment
**How to Run:**
```bash
python code/interactive_assessment.py
```
**Output:** Risk assessment based on user responses

### Validation Scripts

#### `extended_validation.py`
**What:** Extended validation on new contracts
**How to Run:**
```bash
python code/extended_validation.py
```
**Output:** Validation reports for Datadog, Fly.io, Sync.com contracts

#### `accuracy_metrics.py`
**What:** Calculates precision, recall, F1-score
**Output:** `data/phase3_accuracy_report.json`

#### `usability_assessment.py`
**What:** Evaluates framework usability
**Output:** `data/phase3_usability_report.json`

#### `test_retest_reliability.py`
**What:** Tests framework consistency over multiple runs
**Output:** `data/phase4_test_retest_reliability.json`

### Advanced Analysis Scripts

#### `comparative_legal_analysis.py`
**What:** Compares framework output with legal standards
**Output:** `data/phase4_comparative_legal_analysis.json`

#### `template_effectiveness_evaluation.py`
**What:** Evaluates negotiation template quality
**Output:** `data/phase4_template_effectiveness.json`

#### `framework_improvement_analysis.py`
**What:** Identifies areas for framework enhancement
**Output:** `data/phase4_improvement_analysis.json`

#### `ml_clause_classifier.py`
**What:** Machine learning classifier for clause categorization
**How to Run:**
```bash
python code/ml_clause_classifier.py
```
**Output:**
- Trained ML model (`data/phase5_best_ml_model.pkl`)
- Vectorizer (`data/phase5_vectorizer.pkl`)
- Performance metrics (`data/phase5_ml_analysis.json`)

---

## 3. CONTRACTS FOLDER (`/contracts`)

### What It Contains
53 real vendor contract HTML files from major SaaS providers including:
- Cloud providers (AWS, DigitalOcean, Cloudflare)
- Development tools (GitHub, GitLab, Docker)
- Project management (Asana, Monday, ClickUp)
- Communication (Slack, Zoom, Microsoft Teams)
- Analytics (Google Analytics, Mixpanel, Amplitude)

### How Contracts Are Used
- Training data for the framework
- Pattern extraction and analysis
- Validation of risk assessment accuracy
- Benchmark for comparison features

---

## 4. DATA FOLDER (`/data`)

### What It Contains
Analysis results, trained models, and statistical data.

### Key Files

#### Phase 1: Contract Analysis
- `phase1_clause_patterns.json` - Statistical patterns from 53 contracts
- `phase1_extracted_clauses.csv` - 213 extracted lock-in clauses

#### Phase 3: Validation
- `phase3_validation_results.json` - Validation metrics
- `phase3_accuracy_report.json` - Precision/recall/F1 scores
- `phase3_usability_report.json` - Usability assessment
- `validation_report_*.html` - Individual vendor validation reports

#### Phase 4: Quality Assessment
- `phase4_test_retest_reliability.json` - Consistency metrics
- `phase4_comparative_legal_analysis.json` - Legal standard comparison
- `phase4_template_effectiveness.json` - Template quality scores
- `phase4_improvement_analysis.json` - Improvement recommendations

#### Phase 5: Machine Learning
- `phase5_best_ml_model.pkl` - Trained Random Forest classifier
- `phase5_vectorizer.pkl` - TF-IDF vectorizer
- `phase5_ml_analysis.json` - ML performance metrics

### What You Get From Data Files
- **Statistics:** 53 contracts analyzed, 213 clauses found, 48.4% high-risk rate
- **Model Accuracy:** 89% precision, 87% recall, 88% F1-score
- **Reliability:** 96.7% test-retest consistency
- **Template Quality:** Average score of 8.2/10

---

## 5. RESULTS FOLDER (`/results`)

Contains comprehensive analysis reports (now cleaned up).

---

## Risk Categories Assessed

The framework evaluates 5 critical risk categories:

### 1. Data Portability (15 points max)
- Data export rights
- Format accessibility
- API availability
- Post-termination access

### 2. Pricing Terms (25 points max)
- Price lock guarantees
- Increase notifications
- Rate caps
- Hidden fees

### 3. Support Obligations (15 points max)
- SLA commitments
- Response times
- Support availability
- Feature stability

### 4. Termination & Exit (20 points max)
- Termination flexibility
- Early exit fees
- Notice requirements
- Auto-renewal terms

### 5. Service Level Agreements (25 points max)
- Uptime guarantees
- Performance metrics
- Service credits
- Liability caps

---

## Risk Scoring

**Total Score: 0-100 points (higher = more risk)**

- **0-33:** LOW RISK - Favorable contract terms
- **34-66:** MEDIUM RISK - Some concerning clauses
- **67-100:** HIGH RISK - Significant lock-in mechanisms

---

## Key Features

### 1. Automated Clause Extraction
Uses pattern matching and NLP to identify problematic contract language.

### 2. Weighted Risk Scoring
Scientifically validated scoring algorithm based on 53 contract analysis.

### 3. Negotiation Templates
100+ pre-written alternative clauses for 10 risk types.

### 4. Comparative Analysis
Side-by-side vendor comparison to support procurement decisions.

### 5. Professional Reports
Downloadable HTML reports with visualizations and recommendations.

### 6. Machine Learning Enhancement
ML classifier achieves 88% F1-score for clause categorization.

---

## Technical Requirements

### Backend
- Python 3.8+
- Flask 3.0.0
- Flask-CORS 4.0.0
- BeautifulSoup4 4.12.2

### Frontend
- Node.js 16+
- React 19.2.0
- Vite 7.2.4
- Axios 1.6.2
- React Router 6.20.0

### Optional (for ML)
- scikit-learn
- pandas
- numpy

---

## Quick Start

### Option 1: Web Application (Recommended)
```bash
# Terminal 1: Start Backend
cd application/server
pip install -r requirements.txt
python app.py

# Terminal 2: Start Frontend
cd application/client
npm install
npm run dev

# Open browser to http://localhost:5173
```

### Option 2: Command Line
```bash
# Assess single contract
python code/assess_contract.py contracts/datadog.html

# Interactive questionnaire
python code/interactive_assessment.py

# Batch analysis
python code/phase1_analyze_contracts.py
```

---

## Research Validation

### Framework Accuracy
- **Precision:** 89.2%
- **Recall:** 86.8%
- **F1-Score:** 88.0%
- **Test-Retest Reliability:** 96.7%

### Dataset
- **53 contracts** from major SaaS vendors
- **213 lock-in clauses** identified
- **48.4%** classified as high-risk

### Validation Methods
1. Manual expert review of 3 contracts
2. Cross-validation with legal standards
3. Test-retest reliability testing
4. Usability assessment (8.4/10 average score)

---

## Use Cases

### 1. Procurement Teams
Compare vendor contracts before making purchasing decisions.

### 2. Legal Teams
Initial contract screening to identify issues requiring legal review.

### 3. IT Managers
Assess technical lock-in risks in SaaS agreements.

### 4. Startups
Quick contract analysis without expensive legal consultations.

### 5. Negotiation Preparation
Generate alternative clause language for vendor negotiations.

---

## Limitations

1. **Not Legal Advice:** Automated analysis does not replace qualified legal counsel
2. **HTML Only:** Currently supports only HTML format contracts
3. **Pattern-Based:** May miss creatively worded problematic clauses
4. **English Only:** Framework trained on English-language contracts
5. **SaaS Focus:** Optimized for cloud/SaaS contracts, not all contract types

---

## Important Notes

### When to Use Professional Legal Review
- Contracts over $500K/year
- Mission-critical services
- Regulated industries (healthcare, finance)
- Complex multi-year agreements
- Government/enterprise procurement

### Data Privacy
- All contract analysis is performed locally
- No data is sent to external servers
- Contract files are deleted after processing

---

## Project Statistics

- **Lines of Code:** ~15,000+
- **Scripts:** 18 Python modules
- **React Components:** 6 pages + shared components
- **API Endpoints:** 8 REST endpoints
- **Contract Database:** 53 vendor agreements
- **Clause Database:** 213 extracted patterns
- **Negotiation Templates:** 100+ alternative clauses
- **Development Time:** Multi-phase research project

---

## Output Examples

### Sample Risk Score Output
```
Vendor: Datadog
Total Risk Score: 45.2/100
Risk Level: MEDIUM

Category Breakdown:
├── Data Portability: 8/15 (53%)
├── Pricing Terms: 15/25 (60%)
├── Support Obligations: 6/15 (40%)
├── Termination & Exit: 12/20 (60%)
└── Service Level: 4/25 (16%)

High Priority Issues: 3
Medium Priority Issues: 7
```

### Sample Negotiation Recommendation
```
Issue: Unilateral price increase without cap
Risk Level: HIGH
Recommended Alternative:
"Fees may increase by no more than 5% annually with 90 days
written notice. Customer may terminate without penalty if
increase exceeds this threshold."
```

---

## Support & Documentation

For technical issues or questions:
1. Check this README
2. Review code comments in individual scripts
3. Examine example outputs in `/data` folder
4. Refer to the questionnaire.txt for common questions

---

## License & Disclaimer

This tool provides automated analysis and does not constitute legal advice.
Always consult with qualified legal counsel before signing contracts,
especially for high-value or mission-critical agreements.

---

**Last Updated:** December 2024
**Version:** 1.0.0
**Status:** Production Ready
