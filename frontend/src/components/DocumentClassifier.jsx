import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Layers, Send, Loader2, AlertCircle, RefreshCw, Clock, Trash2 } from 'lucide-react';
import { PieChart, Pie, Cell, ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { TASK2_API } from '../config';

export default function DocumentClassifier() {
  const [text, setText] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [selectedHistory, setSelectedHistory] = useState(null);
  const [copied, setCopied] = useState(false);

  const [modelInfo, setModelInfo] = useState(null);
  const [pcaData, setPcaData] = useState([]);
  const [history, setHistory] = useState([]);
  const [cmData, setCmData] = useState(null);

  const COLORS = {
    'Economics': '#0ea5e9',    // secondary
    'Entertainment': '#f59e0b', // warning
    'Politics': '#10b981'      // success
  };

  const fetchData = async () => {
    try {
      const [histRes, infoRes, pcaRes, cmRes] = await Promise.all([
        axios.get(`${TASK2_API}/api/classification-history?limit=10`),
        axios.get(`${TASK2_API}/api/model_info`),
        axios.get(`${TASK2_API}/api/pca`),
        axios.get(`${TASK2_API}/api/confusion_matrix`).catch(() => ({ data: null }))
      ]);
      setHistory(histRes.data.history);
      setModelInfo(infoRes.data);
      setPcaData(pcaRes.data.points);
      if (cmRes && cmRes.data) {
        setCmData(cmRes.data);
      }
    } catch (err) {
      console.error("Error fetching data:", err);
    }
  };

  const fetchHistory = async () => {
    try {
      const res = await axios.get(`${TASK2_API}/api/classification-history?limit=10`);
      setHistory(res.data.history);
    } catch (err) {
      console.error("Error fetching history:", err);
    }
  };

  const handleDelete = async (e, id) => {
    e.stopPropagation();
    try {
      // Optimistic update for instant feedback
      setHistory(prev => prev.filter(h => h._id !== id));
      await axios.delete(`${TASK2_API}/api/classification-history/${id}`);
    } catch (err) {
      console.error("Error deleting item:", err);
      fetchHistory(); // Revert on failure
    }
  };

  const handleClearAll = async () => {
    if (!window.confirm("Are you sure you want to delete all history?")) return;
    try {
      // Optimistic update
      setHistory([]);
      await axios.delete(`${TASK2_API}/api/classification-history`);
    } catch (err) {
      console.error("Error clearing history:", err);
      fetchHistory(); // Revert on failure
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleClassify = async () => {
    if (!text.trim()) return;

    setLoading(true);
    setError('');

    try {
      const response = await axios.post(`${TASK2_API}/api/classify`, { text });
      setResult(response.data);
      fetchHistory(); // Only update history, no need to re-fetch PCA models
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to classify document. Please check the backend connection.');
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = () => {
    if (selectedHistory) {
      navigator.clipboard.writeText(selectedHistory.input_text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  // Format Donut data
  const donutData = modelInfo ? Object.entries(modelInfo.distribution).map(([key, val]) => ({ name: key, value: val })) : [];

  // Format Scatter data
  const scatterEconomics = pcaData.filter(d => d.category === 'Economics' && d.type === 'document');
  const scatterEntertainment = pcaData.filter(d => d.category === 'Entertainment' && d.type === 'document');
  const scatterPolitics = pcaData.filter(d => d.category === 'Politics' && d.type === 'document');
  const centroids = pcaData.filter(d => d.type === 'centroid');

  return (
    <div className="animate-fade-in">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h2 className="page-title">Document Classifier</h2>
          <p className="page-subtitle">Automatically categorize news articles using K-Means Clustering</p>
        </div>
        {modelInfo && (
          <div className="glass-panel" style={{ padding: '0.75rem', display: 'flex', gap: '1rem', alignItems: 'center' }}>
            <div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Model Trained</div>
              <div style={{ fontWeight: 600 }}>{modelInfo.trained_date}</div>
            </div>
            <div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Accuracy</div>
              <div style={{ fontWeight: 600 }}>{modelInfo.accuracy}</div>
            </div>
          </div>
        )}
      </div>



      <div className="classifier-grid" style={{ marginBottom: '1.5rem' }}>
        <div className="glass-panel" style={{ padding: '1.5rem' }}>
          <label style={{ display: 'block', marginBottom: '1rem', fontWeight: 600, color: 'var(--text-main)' }}>
            Input Document Content
          </label>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste raw text from a news article or document here..."
            style={{ marginBottom: '1rem', minHeight: '120px', fontSize: '1.1rem', lineHeight: '1.6', padding: '1rem' }}
          />

          {error && (
            <div style={{ color: '#ef4444', display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem' }}>
              <AlertCircle size={16} /> {error}
            </div>
          )}

          <button onClick={handleClassify} className="btn-primary" disabled={loading || !text.trim()}>
            {loading ? <Loader2 className="spinner" size={20} /> : <Send size={20} />}
            Run Classification
          </button>
        </div>

        <div>
          {result ? (
            <div className="glass-panel prediction-box animate-fade-in">
              <Layers size={48} color={COLORS[result.predicted_category]} style={{ margin: '0 auto' }} />
              <div className="prediction-category" style={{ color: COLORS[result.predicted_category] }}>{result.predicted_category}</div>
              <p style={{ color: 'var(--text-main)', fontWeight: 500 }}>Assigned to Cluster {result.cluster_id}</p>
            </div>
          ) : (
            <div className="glass-panel" style={{ height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', padding: '1.5rem', textAlign: 'center' }}>
              <Layers size={64} style={{ marginBottom: '1rem', opacity: 0.5 }} />
              <h3>Awaiting Input</h3>
              <p style={{ marginTop: '0.5rem' }}>Paste your document text and click Run Classification to see the K-Means prediction.</p>
            </div>
          )}
        </div>
      </div>

      {/* Confusion Matrix Section */}
      {cmData && (
        <div className="glass-panel" style={{ padding: '1rem', marginBottom: '1.5rem' }}>
          <h4 style={{ marginBottom: '1rem' }}>Clustering Evaluation (Confusion Matrix)</h4>

          <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap' }}>
            {/* Heatmap */}
            <div style={{ flex: '1 1 500px' }}>
              <h5 style={{ color: 'var(--text-muted)', marginBottom: '1rem', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Matrix Visualization</h5>
              <div style={{ display: 'grid', gridTemplateColumns: `auto repeat(${cmData.labels.length}, 1fr)`, gap: '4px', overflowX: 'auto' }}>
                {/* Header row */}
                <div></div>
                {cmData.labels.map(l => (
                  <div key={l} style={{ textAlign: 'center', fontSize: '0.8rem', padding: '0.5rem', color: COLORS[l] || 'var(--text-main)', fontWeight: 600 }}>
                    {l} (Pred)
                  </div>
                ))}

                {/* Data rows */}
                {cmData.matrix.map((row, i) => (
                  <React.Fragment key={i}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', padding: '0.5rem', fontSize: '0.8rem', fontWeight: 600, color: COLORS[cmData.labels[i]] || 'var(--text-main)' }}>
                      {cmData.labels[i]} (True)
                    </div>
                    {row.map((cell, j) => {
                      const isDiagonal = i === j;
                      const maxVal = Math.max(...cmData.matrix.flat());
                      const intensity = cell / (maxVal || 1);
                      // Use primary color for diagonal (correct), secondary/muted for off-diagonal
                      const bg = isDiagonal
                        ? `rgba(16, 185, 129, ${Math.max(0.2, intensity)})` // Green tint for correct
                        : `rgba(239, 68, 68, ${Math.max(0.1, intensity)})`; // Red tint for incorrect

                      return (
                        <div key={`${i}-${j}`} style={{
                          background: bg,
                          color: '#fff',
                          padding: '0.75rem',
                          textAlign: 'center',
                          borderRadius: '4px',
                          fontWeight: cell > 0 ? 600 : 400,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          minHeight: '60px',
                          border: isDiagonal ? '1px solid rgba(16, 185, 129, 0.5)' : '1px solid rgba(255,255,255,0.05)'
                        }}>
                          {cell}
                        </div>
                      );
                    })}
                  </React.Fragment>
                ))}
              </div>
            </div>

            {/* Metrics Table */}
            <div style={{ flex: '1 1 400px' }}>
              <h5 style={{ color: 'var(--text-muted)', marginBottom: '1rem', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Performance Metrics</h5>
              <div style={{ background: 'rgba(0,0,0,0.2)', borderRadius: '8px', overflow: 'hidden', border: '1px solid rgba(255,255,255,0.05)' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ background: 'rgba(255,255,255,0.05)' }}>
                      <th style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Category</th>
                      <th style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Precision</th>
                      <th style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>Recall</th>
                      <th style={{ padding: '0.75rem', fontWeight: 600, color: 'var(--text-muted)' }}>F1-Score</th>
                    </tr>
                  </thead>
                  <tbody>
                    {cmData.metrics.map((m, idx) => (
                      <tr key={idx} style={{ borderTop: '1px solid rgba(255,255,255,0.05)' }}>
                        <td style={{ padding: '0.75rem', color: COLORS[m.category] || 'var(--text-main)', fontWeight: 500 }}>{m.category}</td>
                        <td style={{ padding: '0.75rem' }}>{(m.precision * 100).toFixed(1)}%</td>
                        <td style={{ padding: '0.75rem' }}>{(m.recall * 100).toFixed(1)}%</td>
                        <td style={{ padding: '0.75rem', fontWeight: 600 }}>{(m.f1 * 100).toFixed(1)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '8fr 9fr 8fr', gap: '1rem', marginBottom: '1.5rem' }}>
        {/* Donut Chart */}
        <div className="glass-panel" style={{ padding: '1rem' }}>
          <h4 style={{ marginBottom: '1rem' }}>Cluster Distribution</h4>
          <div style={{ height: '300px' }}>
            {modelInfo && donutData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={donutData}
                    cx="50%"
                    cy="45%"
                    innerRadius={70}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                    stroke="none"
                  >
                    {donutData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[entry.name]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ background: 'var(--surface)', border: '1px solid var(--surface-border)', borderRadius: '8px', color: '#fff' }}
                    itemStyle={{ color: '#fff' }}
                  />
                  <Legend verticalAlign="bottom" height={36} iconType="circle" />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
                <Loader2 className="spinner" size={24} />
              </div>
            )}
          </div>
        </div>

        {/* Scatter Chart */}
        <div className="glass-panel" style={{ padding: '1rem' }}>
          <h4 style={{ marginBottom: '1rem' }}>K-Means 2D Projection (PCA)</h4>
          <div style={{ height: '300px' }}>
            {pcaData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <ScatterChart margin={{ top: 20, right: 30, bottom: 20, left: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                  <XAxis
                    type="number"
                    dataKey="x"
                    name="Principal Component 1"
                    stroke="rgba(255,255,255,0.4)"
                    tick={{ fill: 'rgba(255,255,255,0.6)', fontSize: 12 }}
                    tickLine={false}
                    axisLine={{ stroke: 'rgba(255,255,255,0.2)' }}
                  />
                  <YAxis
                    type="number"
                    dataKey="y"
                    name="Principal Component 2"
                    stroke="rgba(255,255,255,0.4)"
                    tick={{ fill: 'rgba(255,255,255,0.6)', fontSize: 12 }}
                    tickLine={false}
                    axisLine={{ stroke: 'rgba(255,255,255,0.2)' }}
                  />
                  <Tooltip
                    cursor={{ strokeDasharray: '3 3', stroke: 'rgba(255,255,255,0.2)' }}
                    contentStyle={{ background: 'var(--surface)', border: '1px solid var(--surface-border)', borderRadius: '8px', color: '#fff' }}
                  />
                  <Scatter name="Economics" data={scatterEconomics} fill={COLORS['Economics']} opacity={0.7} />
                  <Scatter name="Entertainment" data={scatterEntertainment} fill={COLORS['Entertainment']} opacity={0.7} />
                  <Scatter name="Politics" data={scatterPolitics} fill={COLORS['Politics']} opacity={0.7} />
                  <Scatter name="Cluster Centers" data={centroids} fill="#ffffff" shape="star" opacity={1} />
                </ScatterChart>
              </ResponsiveContainer>
            ) : (
              <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
                <Loader2 className="spinner" size={24} />
              </div>
            )}
          </div>
        </div>

        {/* History */}
        <div className="glass-panel" style={{ padding: '1rem', display: 'flex', flexDirection: 'column', height: '400px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexShrink: 0 }}>
            <h4 style={{ fontSize: '1.2rem', margin: 0 }}>Recent Classifications</h4>
            <button
              onClick={handleClearAll}
              style={{
                background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.2)', color: '#ef4444',
                fontSize: '0.85rem', fontWeight: 500, padding: '0.4rem 0.8rem', borderRadius: '6px', cursor: 'pointer',
                transition: 'all 0.2s ease', outline: 'none'
              }}
              onMouseOver={(e) => { e.currentTarget.style.background = 'rgba(239, 68, 68, 0.2)'; e.currentTarget.style.borderColor = 'rgba(239, 68, 68, 0.4)'; }}
              onMouseOut={(e) => { e.currentTarget.style.background = 'rgba(239, 68, 68, 0.1)'; e.currentTarget.style.borderColor = 'rgba(239, 68, 68, 0.2)'; }}
            >
              Clear All
            </button>
          </div>
          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1rem', paddingRight: '0.5rem' }}>
            {history.map((h, i) => (
              <div key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '0.75rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px', alignItems: 'center' }}>
                  <span style={{ color: COLORS[h.predicted_category], fontWeight: 600 }}>
                    {h.predicted_category}
                  </span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <Clock size={12} /> {new Date(h.timestamp).toLocaleTimeString()}
                    </span>
                    <Trash2
                      size={14}
                      style={{ cursor: 'pointer', color: 'var(--text-muted)', transition: 'color 0.2s' }}
                      onClick={(e) => handleDelete(e, h._id)}
                      onMouseOver={(e) => e.currentTarget.style.color = '#ef4444'}
                      onMouseOut={(e) => e.currentTarget.style.color = 'var(--text-muted)'}
                      title="Delete item"
                    />
                  </div>
                </div>
                <div
                  onClick={() => setSelectedHistory(h)}
                  style={{
                    fontSize: '0.95rem', color: 'var(--text-main)',
                    background: 'rgba(0,0,0,0.1)', padding: '0.75rem', borderRadius: '8px', marginTop: '0.5rem',
                    cursor: 'pointer', transition: 'background 0.2s', whiteSpace: 'pre-wrap', lineHeight: '1.5'
                  }}
                  onMouseOver={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.1)'}
                  onMouseOut={(e) => e.currentTarget.style.background = 'rgba(0,0,0,0.1)'}
                  title="Click to view in modal"
                >
                  {h.input_text}
                </div>
              </div>
            ))}
            {history.length === 0 && (
              <div style={{ color: 'var(--text-muted)', textAlign: 'center', marginTop: '2rem' }}>No recent history</div>
            )}
          </div>
        </div>
      </div>



      {/* Modal for viewing full text */}
      {selectedHistory && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(4px)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 9999, padding: '1.5rem'
        }} onClick={() => setSelectedHistory(null)}>
          <div className="glass-panel" style={{
            width: '100%', maxWidth: '700px', maxHeight: '80vh',
            display: 'flex', flexDirection: 'column',
            padding: '1.5rem', position: 'relative'
          }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <h3 style={{ margin: 0 }}>Document Text</h3>
                <span className="badge" style={{ background: 'rgba(255,255,255,0.1)', color: COLORS[selectedHistory.predicted_category], border: 'none' }}>
                  {selectedHistory.predicted_category}
                </span>
              </div>
              <button
                onClick={() => setSelectedHistory(null)}
                style={{ background: 'transparent', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', fontSize: '1.5rem', lineHeight: 1 }}
              >
                &times;
              </button>
            </div>

            <div style={{
              flex: 1, overflowY: 'auto', background: 'rgba(0,0,0,0.2)',
              padding: '1rem', borderRadius: '8px', fontSize: '1.05rem',
              lineHeight: 1.6, color: 'var(--text-main)', whiteSpace: 'pre-wrap'
            }}>
              {selectedHistory.input_text}
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1.5rem' }}>
              <button onClick={handleCopy} className="btn-primary" style={{ padding: '0.75rem 1.5rem', background: copied ? 'var(--success)' : '' }}>
                {copied ? 'Copied!' : 'Copy Text'}
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
