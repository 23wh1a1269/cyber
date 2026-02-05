import React, { useState } from 'react';
import axios from 'axios';
import InputBox from '../components/InputBox';
import RiskMeter from '../components/RiskMeter';
import Explanation from '../components/Explanation';
import './Dashboard.css';

const API_URL = 'http://localhost:8000/api';

function Dashboard() {
  const [analysisType, setAnalysisType] = useState('text');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async (input) => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const endpoint = analysisType === 'text' ? '/analyze-text' : '/analyze-url';
      const payload = analysisType === 'text' ? { text: input } : { url: input };

      const response = await axios.post(`${API_URL}${endpoint}`, payload);
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>🛡️ PhishGuard AI</h1>
        <p>Real-Time Phishing & Social Engineering Detection</p>
      </header>

      <div className="dashboard-content">
        <div className="type-selector">
          <button
            className={analysisType === 'text' ? 'active' : ''}
            onClick={() => setAnalysisType('text')}
          >
            📧 Text Message
          </button>
          <button
            className={analysisType === 'url' ? 'active' : ''}
            onClick={() => setAnalysisType('url')}
          >
            🔗 URL
          </button>
        </div>

        <InputBox
          type={analysisType}
          onAnalyze={handleAnalyze}
          loading={loading}
        />

        {error && (
          <div className="error-message">
            ⚠️ {error}
          </div>
        )}

        {result && (
          <div className="results">
            <RiskMeter
              score={result.risk_score}
              verdict={result.verdict}
              category={result.scam_category}
            />
            <Explanation explanations={result.explanations} />
          </div>
        )}
      </div>

      <footer className="dashboard-footer">
        <p>Built with AI-powered threat detection | Hackathon 2026</p>
      </footer>
    </div>
  );
}

export default Dashboard;
