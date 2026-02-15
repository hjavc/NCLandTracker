import { useState } from 'react'

const CATEGORIES = [
  'GRANT', 'PROJECT', 'INFRASTRUCTURE', 'PLANNING', 'BUSINESS_EXPANSION', 'OTHER'
]

function AddEventModal({ onSave, onClose }) {
  const [form, setForm] = useState({
    title: '',
    summary: '',
    category: 'OTHER',
    amount_usd: '',
    jobs: '',
    location_name: '',
    county: '',
    event_date: new Date().toISOString().slice(0, 10),
    source_name: 'Manual',
    source_url: '',
    tags: '',
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  const set = (key) => (e) => setForm(f => ({ ...f, [key]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.title.trim() || !form.location_name.trim()) {
      setError('Title and Location are required.')
      return
    }
    setSaving(true)
    setError(null)
    try {
      const data = {
        ...form,
        amount_usd: form.amount_usd ? parseInt(form.amount_usd, 10) : null,
        jobs: form.jobs ? parseInt(form.jobs, 10) : null,
        tags: form.tags ? form.tags.split(',').map(t => t.trim()).filter(Boolean) : [],
        source_type: 'MANUAL',
      }
      await onSave(data)
    } catch (err) {
      setError(err.message)
      setSaving(false)
    }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <h2>Add Event</h2>
        {error && <div className="error-msg">{error}</div>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Title *</label>
            <input type="text" value={form.title} onChange={set('title')} required />
          </div>
          <div className="form-group">
            <label>Summary</label>
            <textarea value={form.summary} onChange={set('summary')} />
          </div>
          <div className="form-row">
            <div className="form-group">
              <label>Category</label>
              <select value={form.category} onChange={set('category')}>
                {CATEGORIES.map(c => (
                  <option key={c} value={c}>{c.replace('_', ' ')}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>Event Date</label>
              <input type="date" value={form.event_date} onChange={set('event_date')} />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label>Location *</label>
              <input type="text" value={form.location_name} onChange={set('location_name')}
                placeholder="e.g. Pittsboro" required />
            </div>
            <div className="form-group">
              <label>County</label>
              <input type="text" value={form.county} onChange={set('county')}
                placeholder="e.g. Chatham" />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label>Amount (USD)</label>
              <input type="number" value={form.amount_usd} onChange={set('amount_usd')}
                placeholder="e.g. 5000000" />
            </div>
            <div className="form-group">
              <label>Jobs</label>
              <input type="number" value={form.jobs} onChange={set('jobs')}
                placeholder="e.g. 500" />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label>Source Name</label>
              <input type="text" value={form.source_name} onChange={set('source_name')} />
            </div>
            <div className="form-group">
              <label>Source URL</label>
              <input type="url" value={form.source_url} onChange={set('source_url')}
                placeholder="https://..." />
            </div>
          </div>
          <div className="form-group">
            <label>Tags (comma separated)</label>
            <input type="text" value={form.tags} onChange={set('tags')}
              placeholder="e.g. manufacturing, mega-project" />
          </div>
          <div className="form-actions">
            <button type="button" onClick={onClose}>Cancel</button>
            <button type="submit" className="primary" disabled={saving}>
              {saving ? 'Saving...' : 'Save Event'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default AddEventModal
