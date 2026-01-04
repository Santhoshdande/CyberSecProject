from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import sys
import os
import json
import tempfile
from pathlib import Path
from werkzeug.utils import secure_filename
import traceback

sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'code'))

from risk_assessor import RiskAssessmentEngine, ContractAnalyzer
from report_generator import ReportGenerator
from template_generator import NegotiationTemplateGenerator
from scoring_algorithm import ContractScorer
from interactive_assessment import InteractiveAssessment

try:
    import pickle
    from ml_clause_classifier import MLClauseClassifier
    ML_AVAILABLE = True
    try:
        model_path = Path(__file__).parent.parent.parent / 'data' / 'phase5_best_ml_model.pkl'

        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)

        if isinstance(model_data, dict):
            ml_model = model_data.get('model')
            ml_vectorizer = model_data.get('vectorizer')
            print(f"Loaded ML model from dict: {type(ml_model)}")
            print(f"Loaded vectorizer from dict: {type(ml_vectorizer)}")
        else:
            ml_model = model_data
            vectorizer_path = Path(__file__).parent.parent.parent / 'data' / 'phase5_vectorizer.pkl'
            with open(vectorizer_path, 'rb') as f:
                ml_vectorizer = pickle.load(f)
            print(f"Loaded ML model directly: {type(ml_model)}")
            print(f"Loaded vectorizer separately: {type(ml_vectorizer)}")

        # Verify the model has predict method
        if ml_model and ml_vectorizer:
            if not hasattr(ml_model, 'predict'):
                print(f"ERROR: ml_model is {type(ml_model)} and does not have predict method!")
                ML_MODEL_LOADED = False
            else:
                ML_MODEL_LOADED = True
                print("ML Model loaded successfully and ready for predictions")
        else:
            ML_MODEL_LOADED = False
            print("ML Model or vectorizer is None")
    except Exception as e:
        print(f"ML Model Loading Error: {e}")
        import traceback
        traceback.print_exc()
        ML_MODEL_LOADED = False
        ml_model = None
        ml_vectorizer = None
except Exception as e:
    print(f"ML imports failed: {e}")
    ML_AVAILABLE = False
    ML_MODEL_LOADED = False
    ml_model = None
    ml_vectorizer = None

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = '/tmp/contract_uploads'
ALLOWED_EXTENSIONS = {'html', 'htm'}
MAX_FILE_SIZE = 10 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

engine = RiskAssessmentEngine()
report_gen = ReportGenerator()
template_gen = NegotiationTemplateGenerator()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'Contract Risk Assessment API',
        'version': '1.0.0'
    })

@app.route('/api/assess/upload', methods=['POST'])
def assess_upload():
    try:
        if 'contract' not in request.files:
            return jsonify({'error': 'No contract file provided'}), 400

        file = request.files['contract']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Only HTML files are allowed'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        assessment = engine.assess_contract_file(filepath)

        os.remove(filepath)

        if 'error' in assessment:
            return jsonify({'error': assessment['error']}), 400

        recommendations = template_gen.generate_recommendations(assessment)

        return jsonify({
            'success': True,
            'assessment': assessment,
            'recommendations': recommendations
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/assess/questionnaire', methods=['POST'])
def assess_questionnaire():
    try:
        data = request.json
        responses = data.get('responses', {})

        if not responses:
            return jsonify({'error': 'No responses provided'}), 400

        assessment = calculate_risk_from_questionnaire(responses)

        recommendations = template_gen.generate_recommendations(assessment)

        return jsonify({
            'success': True,
            'assessment': assessment,
            'recommendations': recommendations
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

def calculate_risk_from_questionnaire(responses):

    category_scores = {
        'data_portability': 0,
        'pricing_terms': 0,
        'support_obligations': 0,
        'termination_exit': 0,
        'service_level': 0
    }

    max_points = {
        'data_portability': 15,
        'pricing_terms': 25,
        'support_obligations': 15,
        'termination_exit': 20,
        'service_level': 25
    }

    if responses.get('data_export', '').lower() in ['no', 'unclear']:
        category_scores['data_portability'] += 5
    if responses.get('data_format', '').lower() in ['no', 'unclear']:
        category_scores['data_portability'] += 4
    if responses.get('api_access', '').lower() in ['no', 'unclear']:
        category_scores['data_portability'] += 3
    if responses.get('post_termination_access', '').lower() in ['no', 'unclear']:
        category_scores['data_portability'] += 3

    if responses.get('price_lock', '').lower() in ['no', 'unclear']:
        category_scores['pricing_terms'] += 8
    if responses.get('price_increase', '').lower() == 'yes':
        category_scores['pricing_terms'] += 10
        if responses.get('price_increase_cap', '').lower() in ['no', 'unclear']:
            category_scores['pricing_terms'] += 5
        try:
            notice_days = int(responses.get('price_notice', '0'))
            if notice_days < 30:
                category_scores['pricing_terms'] += 2
        except:
            pass

    if responses.get('support_sla', '').lower() in ['no', 'unclear']:
        category_scores['support_obligations'] += 6
    if responses.get('support_hours', '').lower() == 'best-effort':
        category_scores['support_obligations'] += 5
    if responses.get('feature_changes', '').lower() == 'yes':
        category_scores['support_obligations'] += 4

    if responses.get('termination_flexibility', '').lower() in ['no', 'only-for-cause']:
        category_scores['termination_exit'] += 8
    if responses.get('termination_fee', '').lower() == 'yes':
        category_scores['termination_exit'] += 7
    if responses.get('auto_renewal', '').lower() == 'yes':
        try:
            renewal_notice = int(responses.get('renewal_notice', '0'))
            if renewal_notice > 60:
                category_scores['termination_exit'] += 5
            elif renewal_notice > 30:
                category_scores['termination_exit'] += 3
        except:
            category_scores['termination_exit'] += 4

    if responses.get('sla_exists', '').lower() in ['no', 'unclear']:
        category_scores['service_level'] += 15
    else:
        try:
            uptime = float(responses.get('uptime_percentage', '0'))
            if uptime < 99.0:
                category_scores['service_level'] += 8
            elif uptime < 99.5:
                category_scores['service_level'] += 5
            elif uptime < 99.9:
                category_scores['service_level'] += 3
        except:
            category_scores['service_level'] += 10

        if responses.get('sla_credits', '').lower() in ['no', 'unclear']:
            category_scores['service_level'] += 5

    if responses.get('liability_cap', '').lower() == 'yes':
        category_scores['service_level'] += 5

    total_score = sum(category_scores.values())

    if total_score <= 33:
        risk_level = "LOW"
    elif total_score <= 66:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"

    category_details = {}
    for category, score in category_scores.items():
        percentage = (score / max_points[category] * 100) if max_points[category] > 0 else 0
        category_details[category] = {
            'score': score,
            'max_points': max_points[category],
            'percentage': round(percentage, 1),
            'clause_count': 0,
            'high_risk_count': 0,
            'missing_coverage': False
        }

    return {
        'vendor_name': responses.get('vendor_name', 'Unknown Vendor'),
        'total_score': round(total_score, 2),
        'risk_level': risk_level,
        'category_scores': category_scores,
        'category_details': category_details,
        'total_clauses': 0,
        'questionnaire_responses': responses
    }

@app.route('/api/compare', methods=['POST'])
def compare_contracts():
    try:
        files = request.files.getlist('contracts[]')

        if not files or len(files) == 0:
            return jsonify({'error': 'No contract files provided'}), 400

        assessments = []

        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                file.save(filepath)

                assessment = engine.assess_contract_file(filepath)

                if 'error' not in assessment:
                    assessments.append(assessment)

                os.remove(filepath)

        if not assessments:
            return jsonify({'error': 'No valid contracts could be assessed'}), 400

        comparison = engine.generate_comparison_report(assessments)

        return jsonify({
            'success': True,
            'assessments': assessments,
            'comparison': comparison
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/report/generate', methods=['POST'])
def generate_report():
    try:
        data = request.json
        assessment = data.get('assessment')

        if not assessment:
            return jsonify({'error': 'No assessment data provided'}), 400

        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            report_file = f.name

        report_gen.generate_html_report(assessment, report_file)

        return send_file(
            report_file,
            mimetype='text/html',
            as_attachment=True,
            download_name=f"risk_report_{assessment.get('vendor_name', 'contract')}.html"
        )

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/templates/all', methods=['GET'])
def get_all_templates():
    try:
        template_path = Path(__file__).parent.parent.parent / 'code' / 'negotiation_templates.json'
        with open(template_path, 'r') as f:
            templates = json.load(f)

        return jsonify({
            'success': True,
            'templates': templates
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/templates/category/<category>', methods=['GET'])
def get_category_templates(category):
    try:
        templates = template_gen.get_category_templates(category)

        return jsonify({
            'success': True,
            'category': category,
            'templates': templates
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/overview', methods=['GET'])
def get_overview_stats():
    try:
        stats_file = Path(__file__).parent.parent.parent / 'data' / 'phase1_clause_patterns.json'

        with open(stats_file, 'r') as f:
            stats = json.load(f)

        return jsonify({
            'success': True,
            'stats': {
                'contracts_analyzed': stats.get('contracts_analyzed', 0),
                'total_clauses': stats.get('total_clauses', 0),
                'high_risk_percentage': stats.get('high_risk_percentage', 0),
                'category_statistics': stats.get('category_statistics', {}),
                'lock_in_mechanism_counts': stats.get('lock_in_mechanism_counts', {})
            }
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/vendors/list', methods=['GET'])
def get_vendor_list():
    try:
        contracts_dir = Path(__file__).parent.parent.parent / 'contracts'
        vendors = []

        for contract_file in contracts_dir.glob('*.html'):
            vendor_name = contract_file.stem.replace('_', ' ').replace('2', '').title()
            vendors.append({
                'name': vendor_name,
                'filename': contract_file.name
            })

        return jsonify({
            'success': True,
            'vendors': sorted(vendors, key=lambda x: x['name'])
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/assess/dual', methods=['POST'])
def assess_dual():
    try:
        if 'contract' not in request.files:
            return jsonify({'error': 'No contract file provided'}), 400

        file = request.files['contract']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Only HTML files are allowed'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        rules_assessment = engine.assess_contract_file(filepath)

        if 'error' in rules_assessment:
            os.remove(filepath)
            return jsonify({'error': rules_assessment['error']}), 400

        rules_recommendations = template_gen.generate_recommendations(rules_assessment)
        rules_assessment['method'] = 'rules'

        ml_assessment = None
        ml_recommendations = None

        if ML_MODEL_LOADED:
            try:
                from scipy.sparse import hstack, csr_matrix
                import numpy as np

                analyzer = ContractAnalyzer()
                clauses = analyzer.analyze_contract_file(filepath)

                # Category max points (same as rules-based)
                category_max_points = {
                    'service_level': 25,
                    'pricing_terms': 25,
                    'termination_exit': 20,
                    'data_portability': 15,
                    'support_obligations': 15
                }

                # Lock-in mechanism multipliers (same as rules-based)
                lock_in_multipliers = {
                    'no_compensation': 1.0,
                    'price_increase_risk': 1.0,
                    'data_restriction': 1.0,
                    'unilateral_pricing': 1.0,
                    'no_sla': 1.0,
                    'discontinuation_risk': 0.7,
                    'automatic_renewal': 0.7,
                    'limited_remedies': 0.7,
                    'no_commitment': 0.7,
                    'no_guarantee': 0.7,
                    'cancellation_penalty': 0.5,
                    'no_support_guarantee': 0.5,
                    'exit_fees': 0.5,
                    'no_notice_changes': 0.5,
                    'standard': 0.3
                }

                # Group clauses by category and calculate penalties
                ml_category_penalties = {cat: [] for cat in category_max_points.keys()}
                ml_category_clause_counts = {cat: 0 for cat in category_max_points.keys()}

                for clause in clauses:
                    clause_text = clause.get('clause_text', '')
                    if len(clause_text) > 20:
                        # Extract TF-IDF features
                        text_features = ml_vectorizer.transform([clause_text])

                        # Extract metadata features
                        clause_length = len(clause_text)
                        keyword_count = clause.get('keyword_matches', 0)
                        category = clause.get('clause_category', 'service_level')

                        category_features = [
                            1 if category == 'pricing_terms' else 0,
                            1 if category == 'service_level' else 0,
                            1 if category == 'termination_exit' else 0,
                            1 if category == 'data_portability' else 0,
                            1 if category == 'support_obligations' else 0
                        ]

                        metadata_features = np.array([[clause_length, keyword_count] + category_features])

                        # Combine features (500 TF-IDF + 7 metadata = 507 total)
                        combined_features = hstack([text_features, csr_matrix(metadata_features)])

                        # Make ML prediction
                        prediction = ml_model.predict(combined_features)[0]

                        # Get lock-in mechanism from original clause analysis
                        lock_in_type = clause.get('lock_in_mechanism', 'standard')
                        multiplier = lock_in_multipliers.get(lock_in_type, 0.3)

                        # Calculate penalty based on ML prediction and lock-in mechanism
                        if prediction == 'High':
                            penalty = multiplier
                        elif prediction == 'Medium':
                            penalty = multiplier * 0.5
                        else:  # Low
                            penalty = multiplier * 0.3

                        if category in ml_category_penalties:
                            ml_category_penalties[category].append(penalty)
                            ml_category_clause_counts[category] += 1

                # Calculate final scores using same logic as rules-based
                ml_category_scores = {}
                for category, max_points in category_max_points.items():
                    if ml_category_clause_counts[category] == 0:
                        # No clauses found - apply 50% penalty (same as rules-based)
                        ml_category_scores[category] = max_points * 0.5
                    else:
                        # Average penalty across clauses
                        avg_penalty = sum(ml_category_penalties[category]) / ml_category_clause_counts[category]
                        ml_category_scores[category] = round(max_points * avg_penalty, 2)

                ml_total_score = sum(ml_category_scores.values())
                ml_risk_level = "LOW" if ml_total_score <= 33 else "MEDIUM" if ml_total_score <= 66 else "HIGH"

                category_details = {}
                for category, score in ml_category_scores.items():
                    max_points = 25 if category in ['pricing_terms', 'service_level'] else 20 if category == 'termination_exit' else 15
                    percentage = (score / max_points * 100) if max_points > 0 else 0
                    category_details[category] = {
                        'score': score,
                        'max_points': max_points,
                        'percentage': round(percentage, 1),
                        'clause_count': sum(1 for c in clauses if c.get('category') == category),
                        'high_risk_count': sum(1 for c in clauses if c.get('category') == category and c.get('risk_level') == 'High'),
                        'missing_coverage': False
                    }

                ml_assessment = {
                    'vendor_name': rules_assessment.get('vendor_name', 'Unknown'),
                    'total_score': round(ml_total_score, 2),
                    'risk_level': ml_risk_level,
                    'category_scores': ml_category_scores,
                    'category_details': category_details,
                    'total_clauses': len(clauses),
                    'method': 'ml',
                    'ml_confidence': 'high' if ML_MODEL_LOADED else 'n/a'
                }

                ml_recommendations = template_gen.generate_recommendations(ml_assessment)

            except Exception as ml_error:
                print(f"ML Assessment Error: {ml_error}")
                ml_assessment = {
                    'error': 'ML assessment unavailable',
                    'method': 'ml',
                    'ml_confidence': 'n/a'
                }

        os.remove(filepath)

        return jsonify({
            'success': True,
            'rules_based': {
                'assessment': rules_assessment,
                'recommendations': rules_recommendations
            },
            'ml_based': {
                'assessment': ml_assessment,
                'recommendations': ml_recommendations
            } if ml_assessment else None,
            'comparison': {
                'rules_score': rules_assessment.get('total_score', 0),
                'ml_score': ml_assessment.get('total_score', 0) if ml_assessment else None,
                'score_difference': abs(rules_assessment.get('total_score', 0) - ml_assessment.get('total_score', 0)) if ml_assessment else None
            }
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/status', methods=['GET'])
def ml_status():
    return jsonify({
        'ml_available': ML_AVAILABLE,
        'model_loaded': ML_MODEL_LOADED,
        'status': 'ready' if ML_MODEL_LOADED else 'unavailable'
    })

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 10MB'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("=" * 70)
    print("  CONTRACT RISK ASSESSMENT API SERVER")
    print("=" * 70)
    print()
    print("Starting Flask server...")
    print("API will be available at: http://localhost:5000")
    print()
    print("Available endpoints:")
    print("  GET  /api/health                - Health check")
    print("  POST /api/assess/upload         - Assess contract from file")
    print("  POST /api/assess/questionnaire  - Assess from questionnaire")
    print("  POST /api/compare               - Compare multiple contracts")
    print("  POST /api/report/generate       - Generate HTML report")
    print("  GET  /api/templates/all         - Get all templates")
    print("  GET  /api/stats/overview        - Get overview statistics")
    print("  GET  /api/vendors/list          - Get vendor list")
    print()
    print("=" * 70)
    print()

    app.run(host='0.0.0.0', port=5000, debug=True)