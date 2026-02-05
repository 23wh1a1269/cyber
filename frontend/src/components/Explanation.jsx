import React from 'react';
import './Explanation.css';

function Explanation({ explanations }) {
  return (
    <div className="explanation">
      <h3>🔍 Detailed Analysis</h3>
      <p className="explanation-intro">
        Here's why we classified this message with the given risk score:
      </p>

      <ul className="explanation-list">
        {explanations.map((explanation, index) => (
          <li key={index} className="explanation-item">
            {explanation}
          </li>
        ))}
      </ul>

      <div className="explanation-footer">
        <p>
          <strong>💡 Tip:</strong> Always verify suspicious messages by contacting
          the organization directly through official channels.
        </p>
      </div>
    </div>
  );
}

export default Explanation;
