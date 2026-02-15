import { useState, useEffect, useCallback } from 'react'
import { fetchEvents, createEvent, triggerIngest } from './api'
import EventTable from './EventTable'
import EventDetail from './EventDetail'
import EventMap from './EventMap'
import AddEventModal from './AddEventModal'
import './App.css'

const CATEGORIES = [
  '', 'GRANT', 'PROJECT', 'INFRASTRUCTURE', 'PLANNING', 'BUSINESS_EXPANSION', 'OTHER'
]

function App() {
  const [events, setEvents] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Filters
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [days, setDays] = useState('')
  const [sort, setSort] = useState('newest')
  const [inScope, setInScope] = useState(false)

  // UI state
  const [view, setView] = useState('table')
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [showAddModal, setShowAddModal] = useState(false)
  const [ingestResult, setIngestResult] = useState(null)
  const [ingesting, setIngesting] = useState(false)

  const pageSize = 50

  const loadEvents = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const params = { page, page_size: pageSize, sort }
      if (search) params.search = search
      if (category) params.category = category
      if (days) params.days = days
      if (inScope) params.in_scope = true
      const data = await fetchEvents(params)
      setEvents(data.items)
      setTotal(data.total)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [page, search, category, days, sort, inScope])

  useEffect(() => { loadEvents() }, [loadEvents])

  // Debounce search
  const [searchInput, setSearchInput] = useState('')
  useEffect(() => {
    const t = setTimeout(() => { setSearch(searchInput); setPage(1) }, 300)
    return () => clearTimeout(t)
  }, [searchInput])

  const handleIngest = async () => {
    setIngesting(true)
    setIngestResult(null)
    try {
      const result = await triggerIngest()
      setIngestResult(result)
      loadEvents()
    } catch (err) {
      setError('Ingestion failed: ' + err.message)
    } finally {
      setIngesting(false)
    }
  }

  const handleAddEvent = async (data) => {
    await createEvent(data)
    setShowAddModal(false)
    loadEvents()
  }

  const totalPages = Math.ceil(total / pageSize)

  // Stats from current events
  const totalAmount = events.reduce((s, e) => s + (e.amount_usd || 0), 0)
  const totalJobs = events.reduce((s, e) => s + (e.jobs || 0), 0)
  const mapEvents = events.filter(e => e.lat && e.lon)

  return (
    <div className="app">
      <header className="header">
        <h1>Growth Radar</h1>
        <div className="header-actions">
          <button onClick={handleIngest} disabled={ingesting}>
            {ingesting ? 'Fetching...' : 'Run Ingestion'}
          </button>
          <button className="primary" onClick={() => setShowAddModal(true)}>
            + Add Event
          </button>
        </div>
      </header>

      <main className="main">
        {error && <div className="error-msg">{error}</div>}

        {ingestResult && (
          <div className="ingest-status">
            <h3>Ingestion Results</h3>
            {ingestResult.results.map((r, i) => (
              <div key={i}>
                <strong>{r.source}:</strong> {r.new_events} new, {r.skipped_dupes} skipped
                {r.errors.length > 0 && <span style={{color:'var(--danger)'}}> ({r.errors.length} errors)</span>}
              </div>
            ))}
          </div>
        )}

        <div className="stats-row">
          <div className="stat-card">
            <div className="stat-value">{total}</div>
            <div className="stat-label">Total Events</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{totalAmount ? '$' + formatCompact(totalAmount) : '--'}</div>
            <div className="stat-label">Total Investment</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{totalJobs ? totalJobs.toLocaleString() : '--'}</div>
            <div className="stat-label">Total Jobs</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{mapEvents.length}</div>
            <div className="stat-label">Mapped</div>
          </div>
        </div>

        <div className="filters">
          <input
            type="text"
            placeholder="Search title, summary, location..."
            value={searchInput}
            onChange={e => setSearchInput(e.target.value)}
          />
          <select value={category} onChange={e => { setCategory(e.target.value); setPage(1) }}>
            <option value="">All Categories</option>
            {CATEGORIES.filter(Boolean).map(c => (
              <option key={c} value={c}>{c.replace('_', ' ')}</option>
            ))}
          </select>
          <select value={days} onChange={e => { setDays(e.target.value); setPage(1) }}>
            <option value="">All Time</option>
            <option value="30">Last 30 days</option>
            <option value="90">Last 90 days</option>
            <option value="365">Last 12 months</option>
          </select>
          <select value={sort} onChange={e => { setSort(e.target.value); setPage(1) }}>
            <option value="newest">Newest</option>
            <option value="amount">Highest $</option>
            <option value="jobs">Most Jobs</option>
            <option value="score">Top Score</option>
          </select>
          <label style={{fontSize:'0.85rem', display:'flex', alignItems:'center', gap:4}}>
            <input type="checkbox" checked={inScope} onChange={e => { setInScope(e.target.checked); setPage(1) }} />
            In scope (75mi)
          </label>
        </div>

        <div className="view-toggle">
          <button className={view === 'table' ? 'active' : ''} onClick={() => setView('table')}>
            Table
          </button>
          <button className={view === 'map' ? 'active' : ''} onClick={() => setView('map')}>
            Map ({mapEvents.length})
          </button>
        </div>

        {loading && <div className="loading">Loading events...</div>}

        {!loading && view === 'table' && (
          <>
            <EventTable
              events={events}
              onSelect={setSelectedEvent}
              sort={sort}
              onSort={s => { setSort(s); setPage(1) }}
            />
            {totalPages > 1 && (
              <div className="pagination">
                <button disabled={page <= 1} onClick={() => setPage(p => p - 1)}>Prev</button>
                <span className="info">Page {page} of {totalPages} ({total} events)</span>
                <button disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>Next</button>
              </div>
            )}
          </>
        )}

        {!loading && view === 'map' && (
          <EventMap events={mapEvents} onSelect={setSelectedEvent} />
        )}
      </main>

      <footer className="footer">
        DISCLAIMER: Informational only. Verify with official sources.
      </footer>

      {selectedEvent && (
        <EventDetail event={selectedEvent} onClose={() => setSelectedEvent(null)} />
      )}

      {showAddModal && (
        <AddEventModal
          onSave={handleAddEvent}
          onClose={() => setShowAddModal(false)}
        />
      )}
    </div>
  )
}

function formatCompact(n) {
  if (n >= 1e9) return (n / 1e9).toFixed(1) + 'B'
  if (n >= 1e6) return (n / 1e6).toFixed(1) + 'M'
  if (n >= 1e3) return (n / 1e3).toFixed(0) + 'K'
  return n.toString()
}

export default App
