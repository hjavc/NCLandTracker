import { useState } from 'react'

function EventDetail({ event, onClose }) {
  const [showRaw, setShowRaw] = useState(false)
  const ev = event

  const fmtMoney = (n) => {
    if (!n) return '--'
    return '$' + n.toLocaleString()
  }

  return (
    <>
      <div className="detail-overlay" onClick={onClose} />
      <div className="detail-panel">
        <button className="detail-close" onClick={onClose}>&times;</button>
        <h2>{ev.title}</h2>

        <div className="detail-field">
          <label>Category</label>
          <span className={`badge badge-${ev.category}`}>{ev.category.replace('_', ' ')}</span>
        </div>

        {ev.summary && (
          <div className="detail-field">
            <label>Summary</label>
            <div className="value">{ev.summary}</div>
          </div>
        )}

        <div className="detail-row">
          <div className="detail-field">
            <label>Amount</label>
            <div className="value">{fmtMoney(ev.amount_usd)}</div>
          </div>
          <div className="detail-field">
            <label>Jobs</label>
            <div className="value">{ev.jobs ? ev.jobs.toLocaleString() : '--'}</div>
          </div>
        </div>

        <div className="detail-row">
          <div className="detail-field">
            <label>Location</label>
            <div className="value">
              {ev.location_name}
              {ev.county && `, ${ev.county} County`}
              {ev.state && `, ${ev.state}`}
            </div>
          </div>
          <div className="detail-field">
            <label>Distance from Liberty</label>
            <div className="value">
              {ev.distance_miles != null ? `${ev.distance_miles} miles` : 'Unknown'}
            </div>
          </div>
        </div>

        {ev.lat && ev.lon && (
          <div className="detail-field">
            <label>Coordinates</label>
            <div className="value">{ev.lat.toFixed(4)}, {ev.lon.toFixed(4)}</div>
          </div>
        )}

        <div className="detail-row">
          <div className="detail-field">
            <label>Event Date</label>
            <div className="value">{ev.event_date}</div>
          </div>
          <div className="detail-field">
            <label>Discovered</label>
            <div className="value">{new Date(ev.discovered_at).toLocaleDateString()}</div>
          </div>
        </div>

        <div className="detail-row">
          <div className="detail-field">
            <label>Score</label>
            <div className="value">
              {ev.event_score != null && (
                <div className="score-bar">
                  <div className="score-bar-fill" style={{width: Math.max(4, ev.event_score) + 'px'}} />
                  <span className="score-bar-label">{ev.event_score} / 100</span>
                </div>
              )}
            </div>
          </div>
          <div className="detail-field">
            <label>Confidence</label>
            <div className="value">{(ev.confidence * 100).toFixed(0)}%</div>
          </div>
        </div>

        <div className="detail-field">
          <label>Source</label>
          <div className="value">
            {ev.source_url ? (
              <a href={ev.source_url} target="_blank" rel="noopener noreferrer">
                {ev.source_name} &rarr;
              </a>
            ) : ev.source_name}
            <div style={{fontSize:'0.8rem', color:'var(--text-muted)'}}>{ev.source_type}</div>
          </div>
        </div>

        {ev.tags && ev.tags.length > 0 && (
          <div className="detail-field">
            <label>Tags</label>
            <div className="value">
              {ev.tags.map((t, i) => (
                <span key={i} style={{
                  display: 'inline-block',
                  background: 'var(--bg)',
                  padding: '2px 8px',
                  borderRadius: '12px',
                  fontSize: '0.8rem',
                  marginRight: '4px',
                  marginBottom: '4px',
                }}>{t}</span>
              ))}
            </div>
          </div>
        )}

        <div className="raw-toggle">
          <button onClick={() => setShowRaw(!showRaw)}>
            {showRaw ? 'Hide' : 'Show'} Raw Data
          </button>
          {showRaw && (
            <pre className="raw-json">
              {JSON.stringify(ev.raw_json || {}, null, 2)}
            </pre>
          )}
        </div>
      </div>
    </>
  )
}

export default EventDetail
