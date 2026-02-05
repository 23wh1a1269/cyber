import React from 'react';
import './RiskMeter.css';

function RiskMeter({ score, verdict, category }) {
  const getColor = () => {
    if (score >= 70) return '#e74c3c';
    if (score >= 40) return '#f39c12';
    return '#27ae60';
  };

  const getIcon = () => {
    if (score >= 70) return '🚨';
    if (score >= 40) return '⚠️';
    return '✅';
  };

  return (
    <div className="risk-meter">
      <div className="risk-header">
        <h2>Risk Assessment</h2>
      </div>

      <div className="risk-score-container">
        <div className="risk-icon">{getIcon()}</div>
        <div className="risk-score" style={{ color: getColor() }}>
          {score}
        </div>
        <div className="risk-label">Risk Score</div>
      </div>

      <div className="risk-bar-container">
        <div
          className="risk-bar"
          style={{
            width: `${score}%`,
            background: getColor()
          }}
        />
      </div>

      <div className="risk-details">
        <div className="verdict" style={{ color: getColor() }}>
          <strong>Verdict:</strong> {verdict}
        </div>
        <div className="category">
          <strong>Category:</strong> {category}
        </div>
      </div>
    </div>
  );
}

export default RiskMeter;
