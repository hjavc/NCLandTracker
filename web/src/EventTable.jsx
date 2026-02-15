function EventTable({ events, onSelect, sort, onSort }) {
  if (events.length === 0) {
    return <div className="loading">No events found. Try adjusting filters or run ingestion.</div>
  }

  const fmtMoney = (n) => {
    if (!n) return '--'
    if (n >= 1e9) return '$' + (n / 1e9).toFixed(1) + 'B'
    if (n >= 1e6) return '$' + (n / 1e6).toFixed(1) + 'M'
    if (n >= 1e3) return '$' + (n / 1e3).toFixed(0) + 'K'
    return '$' + n.toLocaleString()
  }

  const cols = [
    { key: 'newest', label: 'Date' },
    { key: null, label: 'Title' },
    { key: null, label: 'Category' },
    { key: null, label: 'Location' },
    { key: 'amount', label: 'Amount' },
    { key: 'jobs', label: 'Jobs' },
    { key: 'score', label: 'Score' },
    { key: null, label: 'Source' },
  ]

  return (
    <table className="events-table">
      <thead>
        <tr>
          {cols.map((c, i) => (
            <th
              key={i}
              onClick={() => c.key && onSort(c.key)}
              style={c.key ? {} : { cursor: 'default' }}
            >
              {c.label} {c.key === sort ? ' \u25BC' : ''}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {events.map(ev => (
          <tr key={ev.id} onClick={() => onSelect(ev)}>
            <td style={{whiteSpace:'nowrap'}}>{ev.event_date}</td>
            <td>
              <strong>{ev.title.length > 80 ? ev.title.slice(0, 80) + '...' : ev.title}</strong>
              {ev.summary && (
                <div style={{fontSize:'0.8rem', color:'var(--text-muted)', marginTop:2}}>
                  {ev.summary.slice(0, 100)}{ev.summary.length > 100 ? '...' : ''}
                </div>
              )}
            </td>
            <td><span className={`badge badge-${ev.category}`}>{ev.category.replace('_', ' ')}</span></td>
            <td>
              {ev.location_name}
              {ev.distance_miles != null && (
                <div style={{fontSize:'0.75rem', color:'var(--text-muted)'}}>
                  {ev.distance_miles} mi
                </div>
              )}
            </td>
            <td style={{whiteSpace:'nowrap'}}>{fmtMoney(ev.amount_usd)}</td>
            <td>{ev.jobs ? ev.jobs.toLocaleString() : '--'}</td>
            <td>
              {ev.event_score != null && (
                <div className="score-bar">
                  <div className="score-bar-fill" style={{width: Math.max(4, ev.event_score * 0.6) + 'px'}} />
                  <span className="score-bar-label">{ev.event_score}</span>
                </div>
              )}
            </td>
            <td>
              {ev.source_url ? (
                <a href={ev.source_url} target="_blank" rel="noopener noreferrer"
                  onClick={e => e.stopPropagation()}>
                  {ev.source_name}
                </a>
              ) : ev.source_name}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export default EventTable
