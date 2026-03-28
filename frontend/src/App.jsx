import React, { useState, useEffect, useMemo } from 'react';
import { Activity, Zap, Circle, BarChart2 } from 'lucide-react';

const App = () => {
  const [data, setData] = useState([]);
  
  // Calculate Stats
  const totalProcessed = useMemo(() => data.length, [data]);
  const highValueCount = useMemo(() => 
    data.filter(item => item.prediction_score > 0.70).length, [data]);

  useEffect(() => {
    // Connect to FastAPI WebSocket
    const ws = new WebSocket('ws://127.0.0.1:8000/ws');
    
    ws.onmessage = (event) => {
      const newRecord = JSON.parse(event.data);
      setData((prevData) => [newRecord, ...prevData].slice(0, 100)); // Keep last 100
    };

    return () => ws.close();
  }, []);

  const getScoreColor = (score) => {
    if (score > 0.7) return 'score-green';
    if (score < 0.3) return 'score-red';
    return 'score-white';
  };

  const getStatusLabel = (score) => {
    if (score > 0.7) return '(High Value)';
    if (score < 0.3) return '(Low Value)';
    return '(Average)';
  };

  return (
    <div className="dashboard">
      <header className="header">
        <div className="title-container">
          <h1>Echo-Ad Dashboard</h1>
        </div>
        
        <div className="badges-container">
          <div className="badge-live">
            <span className="dot dot-pulse"></span>
            Live Streaming
          </div>
          <div className="badge-live">
            <span className="dot" style={{ backgroundColor: '#22c55e' }}></span>
            Pipeline Active
          </div>
        </div>
      </header>

      <section className="stats-container">
        <div className="stat-card">
          <div className="stat-label">Total Ads Processed</div>
          <div className="stat-value">{totalProcessed.toLocaleString()}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">High Value Ads (&gt;0.70)</div>
          <div className="stat-value green">{highValueCount.toLocaleString()}</div>
        </div>
      </section>

      <main>
        <div className="feed-header">
          <span className="dot dot-red dot-pulse"></span>
          <h2>Live Ad Auction Feed</h2>
        </div>
        
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Ad ID</th>
                <th>Category</th>
                <th>Device</th>
                <th>Prediction Score</th>
              </tr>
            </thead>
            <tbody>
              {data.length === 0 ? (
                <tr>
                  <td colSpan="5" style={{ textAlign: 'center', padding: '4rem', color: '#64748b' }}>
                    <Activity size={32} className="dot-pulse" style={{ marginBottom: '1rem', opacity: 0.5 }} />
                    <p>Initializing Pipeline...</p>
                  </td>
                </tr>
              ) : (
                data.map((record, index) => (
                  <tr key={index}>
                    <td>{record.timestamp}</td>
                    <td style={{ color: '#38bdf8', fontWeight: 600 }}>{record.ad_id}</td>
                    <td style={{ textTransform: 'capitalize' }}>{record.site_category}</td>
                    <td style={{ textTransform: 'capitalize' }}>{record.device_type}</td>
                    <td className={`score-cell ${getScoreColor(record.prediction_score)}`}>
                      <span className={`dot dot-score`} style={{ 
                        backgroundColor: record.prediction_score > 0.7 ? '#22c55e' : 
                                         record.prediction_score < 0.3 ? '#ef4444' : '#f8fafc',
                        boxShadow: `0 0 8px ${record.prediction_score > 0.7 ? '#22c55e' : 
                                               record.prediction_score < 0.3 ? '#ef4444' : '#f8fafc'}`
                      }}></span>
                      {record.prediction_score.toFixed(2)}
                      <span className="status-label"> {getStatusLabel(record.prediction_score)}</span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </main>
    </div>
  );
};

export default App;
