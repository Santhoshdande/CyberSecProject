import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { assessQuestionnaire } from '../services/api';

function Questionnaire() {
  const navigate = useNavigate();
  const [currentSection, setCurrentSection] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const [responses, setResponses] = useState({
    vendor_name: '',
    // Data Portability
    data_export: '',
    data_format: '',
    api_access: '',
    post_termination_access: '',
    // Pricing Terms
    price_lock: '',
    price_increase: '',
    price_increase_cap: '',
    price_notice: '',
    // Support Obligations
    support_sla: '',
    support_hours: '',
    feature_changes: '',
    // Termination/Exit
    termination_flexibility: '',
    termination_fee: '',
    auto_renewal: '',
    renewal_notice: '',
    // Service Level
    sla_exists: '',
    uptime_percentage: '',
    sla_credits: '',
    liability_cap: ''
  });

  const sections = [
    {
      title: 'Vendor Information',
      questions: [
        {
          id: 'vendor_name',
          label: 'Vendor/Service Name',
          type: 'text',
          placeholder: 'e.g., Acme SaaS Inc.'
        }
      ]
    },
    {
      title: 'Data Portability',
      questions: [
        {
          id: 'data_export',
          label: 'Does the contract guarantee your right to export your data?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'data_format',
          label: 'Does the vendor commit to providing data in a standard, usable format?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'api_access',
          label: 'Does the vendor provide API access for data extraction?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'post_termination_access',
          label: 'Is there guaranteed access to your data after contract termination?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        }
      ]
    },
    {
      title: 'Pricing Terms',
      questions: [
        {
          id: 'price_lock',
          label: 'Are prices locked for a specific period?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'price_increase',
          label: 'Can the vendor increase prices during the contract term?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'price_increase_cap',
          label: 'If prices can increase, is there a cap on the increase?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'price_notice',
          label: 'How many days notice for price changes? (enter number)',
          type: 'number',
          placeholder: 'e.g., 30'
        }
      ]
    },
    {
      title: 'Support Obligations',
      questions: [
        {
          id: 'support_sla',
          label: 'Does the contract include a support SLA (Service Level Agreement)?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'support_hours',
          label: 'What are the support hours?',
          type: 'select',
          options: ['24/7', 'Business hours', 'Best-effort', 'Unclear']
        },
        {
          id: 'feature_changes',
          label: 'Can the vendor remove features you depend on?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        }
      ]
    },
    {
      title: 'Termination & Exit',
      questions: [
        {
          id: 'termination_flexibility',
          label: 'Can you terminate the contract before the end of the term?',
          type: 'select',
          options: ['Yes', 'No', 'Only-for-cause', 'Unclear']
        },
        {
          id: 'termination_fee',
          label: 'Are there early termination fees?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'auto_renewal',
          label: 'Does the contract auto-renew?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'renewal_notice',
          label: 'If auto-renewal applies, how many days notice required to cancel? (enter number)',
          type: 'number',
          placeholder: 'e.g., 30'
        }
      ]
    },
    {
      title: 'Service Level Agreements',
      questions: [
        {
          id: 'sla_exists',
          label: 'Does the contract include uptime/availability SLAs?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'uptime_percentage',
          label: 'If yes, what is the guaranteed uptime percentage? (enter number)',
          type: 'number',
          placeholder: 'e.g., 99.9',
          step: '0.1'
        },
        {
          id: 'sla_credits',
          label: 'Are service credits provided for SLA breaches?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        },
        {
          id: 'liability_cap',
          label: 'Is the vendor\'s liability capped (limited)?',
          type: 'select',
          options: ['Yes', 'No', 'Unclear']
        }
      ]
    }
  ];

  const handleInputChange = (field, value) => {
    setResponses({ ...responses, [field]: value });
    setError('');
  };

  const validateSection = () => {
    const section = sections[currentSection];
    for (const question of section.questions) {
      if (question.type === 'text' && !responses[question.id]) {
        setError(`Please answer: ${question.label}`);
        return false;
      }
    }
    return true;
  };

  const handleNext = () => {
    if (validateSection()) {
      if (currentSection < sections.length - 1) {
        setCurrentSection(currentSection + 1);
        window.scrollTo(0, 0);
      }
    }
  };

  const handlePrevious = () => {
    if (currentSection > 0) {
      setCurrentSection(currentSection - 1);
      window.scrollTo(0, 0);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateSection()) {
      return;
    }

    setLoading(true);
    setError('');

    try {
      const data = await assessQuestionnaire(responses);

      if (data.success) {
        navigate('/results', {
          state: {
            assessment: data.assessment,
            recommendations: data.recommendations
          }
        });
      } else {
        setError(data.error || 'Failed to assess contract');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Error submitting questionnaire. Please try again.');
      console.error('Questionnaire error:', err);
    } finally {
      setLoading(false);
    }
  };

  const section = sections[currentSection];
  const progress = ((currentSection + 1) / sections.length) * 100;

  return (
    <div className="questionnaire-page">
      <h1 className="page-title">Contract Questionnaire</h1>
      <p className="page-subtitle">
        Answer these questions about your vendor contract to get a risk assessment
      </p>

      <div className="card">
        <div style={{ marginBottom: '2rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.9rem', color: '#666' }}>
              Section {currentSection + 1} of {sections.length}: {section.title}
            </span>
            <span style={{ fontSize: '0.9rem', color: '#666' }}>
              {progress.toFixed(0)}% Complete
            </span>
          </div>
          <div style={{ background: '#e9ecef', height: '8px', borderRadius: '4px', overflow: 'hidden' }}>
            <div
              style={{
                height: '100%',
                background: '#007bff',
                width: `${progress}%`,
                transition: 'width 0.3s'
              }}
            />
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <div style={{ marginBottom: '2rem' }}>
            <h2 style={{ marginBottom: '1.5rem' }}>{section.title}</h2>

            {section.questions.map((question) => (
              <div key={question.id} className="form-group" style={{ marginBottom: '1.5rem' }}>
                <label className="form-label">{question.label}</label>

                {question.type === 'text' && (
                  <input
                    type="text"
                    className="form-input"
                    value={responses[question.id]}
                    onChange={(e) => handleInputChange(question.id, e.target.value)}
                    placeholder={question.placeholder}
                  />
                )}

                {question.type === 'number' && (
                  <input
                    type="number"
                    className="form-input"
                    value={responses[question.id]}
                    onChange={(e) => handleInputChange(question.id, e.target.value)}
                    placeholder={question.placeholder}
                    step={question.step || '1'}
                  />
                )}

                {question.type === 'select' && (
                  <select
                    className="form-input"
                    value={responses[question.id]}
                    onChange={(e) => handleInputChange(question.id, e.target.value)}
                  >
                    <option value="">-- Select an option --</option>
                    {question.options.map((option) => (
                      <option key={option} value={option}>
                        {option}
                      </option>
                    ))}
                  </select>
                )}
              </div>
            ))}
          </div>

          {error && (
            <div className="error" style={{ marginBottom: '1rem' }}>
              {error}
            </div>
          )}

          <div style={{ display: 'flex', gap: '1rem', justifyContent: 'space-between' }}>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handlePrevious}
              disabled={currentSection === 0}
              style={{ flex: 1 }}
            >
              Previous
            </button>

            {currentSection < sections.length - 1 ? (
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleNext}
                style={{ flex: 1 }}
              >
                Next Section
              </button>
            ) : (
              <button
                type="submit"
                className="btn btn-primary"
                disabled={loading}
                style={{ flex: 1 }}
              >
                {loading ? 'Analyzing...' : 'Get Risk Assessment'}
              </button>
            )}
          </div>
        </form>

        {loading && (
          <div className="loading" style={{ marginTop: '2rem' }}>
            <div className="spinner"></div>
            <p style={{ marginTop: '1rem', color: '#666' }}>
              Analyzing your responses... This may take a few seconds.
            </p>
          </div>
        )}
      </div>

      <div className="card" style={{ background: '#e7f3ff', borderLeft: '4px solid #007bff' }}>
        <h3>How to Answer</h3>
        <ul style={{ paddingLeft: '1.5rem' }}>
          <li>Answer based on your actual contract language</li>
          <li>Select "Unclear" if the contract doesn't explicitly address the topic</li>
          <li>Select "No" if rights/protections are explicitly denied or not mentioned</li>
          <li>You can skip optional fields if not applicable</li>
          <li>The assessment is based on standard SaaS best practices</li>
        </ul>
      </div>
    </div>
  );
}

export default Questionnaire;
