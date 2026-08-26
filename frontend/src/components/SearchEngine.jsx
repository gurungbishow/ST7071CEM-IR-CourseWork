import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Search, Calendar, BarChart2, BookOpen, ChevronLeft, ChevronRight, ExternalLink, Activity, Users, Clock } from 'lucide-react';
import { TASK1_API } from '../config';

export default function SearchEngine() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);

  const [stats, setStats] = useState(null);
  const [suggestions, setSuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [evalData, setEvalData] = useState(null);

  const limit = 10;

  useEffect(() => {
    // Fetch stats on load
    axios.get(`${TASK1_API}/api/stats`).then(res => setStats(res.data)).catch(console.error);
  }, []);

  const handleQueryChange = async (e) => {
    const val = e.target.value;
    setQuery(val);

    if (val.trim().length >= 2) {
      try {
        const res = await axios.get(`${TASK1_API}/api/suggest`, { params: { q: val } });
        setSuggestions(res.data);
        setShowSuggestions(res.data.length > 0);
      } catch (err) {
        console.error("Error fetching suggestions", err);
      }
    } else {
      setShowSuggestions(false);
    }
  };

  const selectSuggestion = (term) => {
    setQuery(term);
    setShowSuggestions(false);
    handleSearch(null, 1, term);
  };

  const formatDate = (dateStr) => {
    if (!dateStr) return 'Unknown Date';
    if (typeof dateStr === 'string' && dateStr.includes('GMT')) {
      const parts = dateStr.split(' 00:00:00');
      return `Published At: ${parts[0]}`;
    }
    return `Published At: ${dateStr}`;
  };

  const handleSearch = async (e, targetPage = 1, overrideQuery = null) => {
    if (e) e.preventDefault();
    const searchStr = overrideQuery !== null ? overrideQuery : query;
    if (!searchStr.trim()) return;

    setLoading(true);
    setHasSearched(true);
    setPage(targetPage);

    try {
      const [searchRes, evalRes] = await Promise.all([
        axios.get(`${TASK1_API}/api/search`, {
          params: { q: searchStr, page: targetPage, limit }
        }),
        axios.get(`${TASK1_API}/api/evaluation`, {
          params: { q: searchStr }
        }).catch(() => ({ data: null }))
      ]);

      setResults(searchRes.data.results);
      setTotal(searchRes.data.total);

      if (evalRes && evalRes.data) {
        setEvalData(evalRes.data);
      } else {
        setEvalData(null);
      }
    } catch (error) {
      console.error("Error fetching results", error);
    } finally {
      setLoading(false);
    }
  };



  const totalPages = Math.ceil(total / limit);

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', minHeight: hasSearched ? 'auto' : '85vh', justifyContent: hasSearched ? 'flex-start' : 'center' }}>
      <div style={{ textAlign: hasSearched ? 'left' : 'center', marginBottom: hasSearched ? '0' : '2rem' }}>
        <h2 className="page-title">Vertical Search Engine</h2>
        <p className="page-subtitle">Search Research Outputs using Vector Space Model (TF-IDF & Cosine Similarity)</p>
      </div>

      {stats && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '2.5rem' }}>
          <div className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{ padding: '0.75rem', background: 'rgba(16, 185, 129, 0.1)', borderRadius: '12px', color: 'var(--success)' }}><Activity size={24} /></div>
            <div>
              <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>{stats.research_publications}</div>
              <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Research Publications</div>
            </div>
          </div>
          <div className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{ padding: '0.75rem', background: 'rgba(14, 165, 233, 0.1)', borderRadius: '12px', color: 'var(--secondary)' }}><Users size={24} /></div>
            <div>
              <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>{stats.profiles_indexed}</div>
              <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Profile Index Count</div>
            </div>
          </div>
          <div className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{ padding: '0.75rem', background: 'rgba(245, 158, 11, 0.1)', borderRadius: '12px', color: 'var(--warning)' }}><Clock size={24} /></div>
            <div>
              <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>{stats.crawl_interval_months} Months</div>
              <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Crawling Interval</div>
            </div>
          </div>
          <div className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{ padding: '0.75rem', background: 'rgba(168, 85, 247, 0.1)', borderRadius: '12px', color: '#a855f7' }}><Calendar size={24} /></div>
            <div>
              <div style={{ fontSize: '1.1rem', fontWeight: 700 }}>{stats.last_crawled || 'Never'}</div>
              <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Last Crawled</div>
            </div>
          </div>
        </div>
      )}

      <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '3rem', position: 'relative', zIndex: 100 }}>
        <form onSubmit={(e) => { setShowSuggestions(false); handleSearch(e, 1); }} style={{ display: 'flex', gap: '1rem', position: 'relative', zIndex: 100 }}>
          <div style={{ flex: 1, position: 'relative' }}>
            <input
              type="text"
              placeholder="Search authors, keywords, or topics..."
              value={query}
              onChange={handleQueryChange}
              onFocus={() => { if (suggestions.length > 0) setShowSuggestions(true); }}
              onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
            />
            {showSuggestions && (
              <div className="glass-panel" style={{ position: 'absolute', top: '100%', left: 0, right: 0, marginTop: '8px', zIndex: 50, padding: '0.5rem', maxHeight: '200px', overflowY: 'auto' }}>
                {suggestions.map((term, i) => (
                  <div
                    key={i}
                    onMouseDown={(e) => { e.preventDefault(); selectSuggestion(term); }}
                    style={{ padding: '0.75rem 1rem', cursor: 'pointer', borderRadius: '8px', transition: 'background 0.2s' }}
                    onMouseOver={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.1)'}
                    onMouseOut={(e) => e.target.style.background = 'transparent'}
                  >
                    <Search size={14} style={{ marginRight: '8px', display: 'inline', color: 'var(--text-muted)' }} />
                    {term}
                  </div>
                ))}
              </div>
            )}
          </div>
          <button type="submit" className="btn-primary" style={{ padding: '1rem 2.5rem', fontSize: '1.1rem' }} disabled={loading}>
            {loading ? <Search className="spinner" size={20} /> : <Search size={20} />}
            Search
          </button>

        </form>
      </div>

      {hasSearched && !loading && (
        <div style={{ marginBottom: '1rem', color: 'var(--text-muted)' }}>
          {`Found ${total} results for "${query}" (Page ${page} of ${totalPages || 1})`}
        </div>
      )}

      {loading ? (
        <div style={{ textAlign: 'center', padding: '4rem 0' }}>
          <Search className="spinner" size={48} color="var(--primary)" />
          <p style={{ marginTop: '1rem', color: 'var(--text-muted)' }}>Computing Cosine Similarity...</p>
        </div>
      ) : hasSearched && results.length === 0 ? (
        <div className="glass-panel" style={{ textAlign: 'center', padding: '4rem 2rem' }}>
          <BookOpen size={48} color="var(--text-muted)" style={{ marginBottom: '1rem' }} />
          <h3>No research outputs found</h3>
          <p style={{ color: 'var(--text-muted)' }}>Try adjusting your search terms.</p>
        </div>
      ) : (
        <div>
          {evalData && evalData.confusion_matrix && (
            <div className="glass-panel" style={{ padding: '1rem', marginBottom: '1.5rem' }}>
              <h4 style={{ marginBottom: '1rem' }}>Search Evaluation (IR Confusion Matrix)</h4>

              <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap' }}>
                {/* 2x2 Confusion Matrix */}
                <div style={{ flex: '1 1 300px' }}>
                  <h5 style={{ color: 'var(--text-muted)', marginBottom: '1rem', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Relevance vs Retrieval</h5>

                  <div style={{ display: 'grid', gridTemplateColumns: 'auto 1fr 1fr', gap: '4px' }}>
                    <div></div>
                    <div style={{ textAlign: 'center', fontSize: '0.85rem', color: 'var(--text-muted)', padding: '0.5rem', fontWeight: 600 }}>Predicted: Relevant<br />(Retrieved)</div>
                    <div style={{ textAlign: 'center', fontSize: '0.85rem', color: 'var(--text-muted)', padding: '0.5rem', fontWeight: 600 }}>Predicted: Not Relevant<br />(Not Retrieved)</div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', padding: '0.5rem', fontSize: '0.85rem', color: 'var(--text-muted)', fontWeight: 600 }}>Actual:<br />Relevant</div>
                    <div style={{ background: 'rgba(16, 185, 129, 0.15)', border: '1px solid rgba(16, 185, 129, 0.5)', padding: '1rem', textAlign: 'center', borderRadius: '4px' }}>
                      <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--success)' }}>{evalData.confusion_matrix.tp}</div>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>True Positives</div>
                    </div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.15)', border: '1px solid rgba(255, 255, 255, 0.05)', padding: '1rem', textAlign: 'center', borderRadius: '4px' }}>
                      <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--error, #ef4444)' }}>{evalData.confusion_matrix.fn}</div>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>False Negatives</div>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'flex-end', padding: '0.5rem', fontSize: '0.85rem', color: 'var(--text-muted)', fontWeight: 600 }}>Actual:<br />Not Relevant</div>
                    <div style={{ background: 'rgba(239, 68, 68, 0.15)', border: '1px solid rgba(255, 255, 255, 0.05)', padding: '1rem', textAlign: 'center', borderRadius: '4px' }}>
                      <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--error, #ef4444)' }}>{evalData.confusion_matrix.fp}</div>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>False Positives</div>
                    </div>
                    <div style={{ background: 'rgba(16, 185, 129, 0.15)', border: '1px solid rgba(16, 185, 129, 0.5)', padding: '1rem', textAlign: 'center', borderRadius: '4px' }}>
                      <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--success)' }}>{evalData.confusion_matrix.tn}</div>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>True Negatives</div>
                    </div>
                  </div>
                </div>

                {/* Metrics */}
                <div style={{ flex: '1 1 300px' }}>
                  <h5 style={{ color: 'var(--text-muted)', marginBottom: '1rem', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>IR Metrics</h5>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div style={{ background: 'rgba(0,0,0,0.2)', padding: '0.75rem', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.05)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span style={{ color: 'var(--text-muted)' }}>Precision</span>
                      <span style={{ fontSize: '1.25rem', fontWeight: 600 }}>{(evalData.metrics.precision * 100).toFixed(1)}%</span>
                    </div>
                    <div style={{ background: 'rgba(0,0,0,0.2)', padding: '0.75rem', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.05)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span style={{ color: 'var(--text-muted)' }}>Recall</span>
                      <span style={{ fontSize: '1.25rem', fontWeight: 600 }}>{(evalData.metrics.recall * 100).toFixed(1)}%</span>
                    </div>
                    <div style={{ background: 'rgba(0,0,0,0.2)', padding: '0.75rem', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.05)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span style={{ color: 'var(--text-muted)' }}>F1-Score</span>
                      <span style={{ fontSize: '1.25rem', fontWeight: 600, color: 'var(--secondary)' }}>{(evalData.metrics.f1 * 100).toFixed(1)}%</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {results.map((item, idx) => (
            <div key={idx} className="glass-panel result-card">
              <h3 className="result-title">
                <a href={item.document_url || '#'} target="_blank" rel="noopener noreferrer">
                  {item.title} <ExternalLink size={16} style={{ display: 'inline', marginLeft: '6px' }} />
                </a>
              </h3>
              <div className="result-authors" style={{ margin: '0.75rem 0', color: 'var(--text-muted)' }}>
                {item.authors.map((author, i) => (
                  <React.Fragment key={i}>
                    {item.profile_urls && item.profile_urls[i] ? (
                      <a href={item.profile_urls[i]} target="_blank" rel="noopener noreferrer" className="author-link" style={{ fontWeight: 500, color: 'var(--primary)' }}>
                        {author}
                      </a>
                    ) : (
                      <span style={{ fontWeight: 500, color: 'var(--text)' }}>{author}</span>
                    )}
                    {i < item.authors.length - 1 && ' • '}
                  </React.Fragment>
                ))}
              </div>
              <div className="meta-info">
                <div className="meta-item" style={{ color: 'var(--text-muted)' }}>
                  <Calendar size={16} />
                  <span>{formatDate(item.publication_date)}</span>
                </div>
                <div className="meta-item badge">
                  <BarChart2 size={14} />
                  Score: {item.cosine_similarity?.toFixed(4)}
                </div>
              </div>
            </div>
          ))}

          {totalPages > 1 && !loading && (
            <div className="pagination">
              <button
                className="btn-icon"
                onClick={() => handleSearch(null, page - 1)}
                disabled={page === 1}
              >
                <ChevronLeft size={18} /> Prev
              </button>
              <span style={{ color: 'var(--text-main)', fontWeight: 600, fontSize: '1.1rem' }}>
                {page} / {totalPages}
              </span>
              <button
                className="btn-icon"
                onClick={() => handleSearch(null, page + 1)}
                disabled={page === totalPages}
              >
                Next <ChevronRight size={18} />
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
