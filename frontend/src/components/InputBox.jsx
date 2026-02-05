import React, { useState } from 'react';
import './InputBox.css';

function InputBox({ type, onAnalyze, loading }) {
  const [input, setInput] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim()) {
      onAnalyze(input);
    }
  };

  const placeholder = type === 'text'
    ? 'Paste suspicious email, SMS, or WhatsApp message here...'
    : 'Enter URL to analyze (e.g., https://example.com)';

  const demoExamples = type === 'text' ? [
    "URGENT! Your account will be suspended. Click here immediately!",
    "Congratulations! You've won $1,000,000. Claim now!",
    "Hi, reminder about our meeting tomorrow at 3 PM."
  ] : [
    "http://bit.ly/suspicious-link",
    "https://secure-login-verify.tk/account",
    "https://www.google.com"
  ];

  return (
    <div className="input-box">
      <form onSubmit={handleSubmit}>
        {type === 'text' ? (
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={placeholder}
            rows="6"
            disabled={loading}
          />
        ) : (
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={placeholder}
            disabled={loading}
          />
        )}

        <button type="submit" disabled={loading || !input.trim()}>
          {loading ? '🔍 Analyzing...' : '🔍 Analyze'}
        </button>
      </form>

      <div className="demo-examples">
        <p>Try these examples:</p>
        {demoExamples.map((example, index) => (
          <button
            key={index}
            className="example-btn"
            onClick={() => setInput(example)}
            disabled={loading}
          >
            {example.substring(0, 60)}...
          </button>
        ))}
      </div>
    </div>
  );
}

export default InputBox;
