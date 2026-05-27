import React, { useState } from 'react';
import './App.css';

function App() {
  const [url, setUrl] = useState('');
  const [report, setReport] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleScan = async () => {
    setLoading(true);
    setError('');
    let scanUrl = url.trim();
    if (!/^https?:\/\//i.test(scanUrl)) {
      scanUrl = 'http://' + scanUrl;
    }
    try {
      const res = await fetch('http://localhost:8000/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ target_url: scanUrl }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Unknown error');
      setReport(data);
    } catch (e) {
      setError(e.message);
    }
    setLoading(false);
  };

  return (
    <div className="App">
      <h1>AI-Powered Vulnerability Scanner</h1>
      <input
        type="text"
        placeholder="Enter website URL"
        value={url}
        onChange={e => setUrl(e.target.value)}
      />
      <button onClick={handleScan} disabled={loading||!url}>
        {loading ? 'Scanning...' : 'Scan'}
      </button>
      {error && <div className="error">{error}</div>}
      {report && (
        <div className="report">
          <h2>Findings</h2>
          <ul>
            {report.findings.map((f, i) => (
              <li key={i}>
                <strong>{f.name}</strong> ({f.risk})
                <p>{f.analysis}</p>
              </li>
            ))}
          </ul>
          <a href={`file://${report.report_url}`} target="_blank" rel="noopener noreferrer">
            Download PDF Report
          </a>
        </div>
      )}
    </div>
  );
}

export default App;
