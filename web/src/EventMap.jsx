import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'

// Fix default marker icons in bundled builds
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

// Liberty, NC center
const CENTER = [35.8532, -79.5717]
const RADIUS_METERS = 75 * 1609.34 // 75 miles in meters

function EventMap({ events, onSelect }) {
  const fmtMoney = (n) => {
    if (!n) return ''
    if (n >= 1e9) return '$' + (n / 1e9).toFixed(1) + 'B'
    if (n >= 1e6) return '$' + (n / 1e6).toFixed(1) + 'M'
    if (n >= 1e3) return '$' + (n / 1e3).toFixed(0) + 'K'
    return '$' + n.toLocaleString()
  }

  return (
    <div className="map-container">
      <MapContainer
        center={CENTER}
        zoom={9}
        style={{ height: '100%', width: '100%' }}
        scrollWheelZoom={true}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {/* 75-mile radius circle */}
        <Circle
          center={CENTER}
          radius={RADIUS_METERS}
          pathOptions={{
            color: '#0d6efd',
            fillColor: '#0d6efd',
            fillOpacity: 0.05,
            weight: 1,
            dashArray: '5 5',
          }}
        />

        {/* Liberty marker */}
        <Marker position={CENTER}>
          <Popup>
            <strong>Liberty, NC</strong><br />
            Center point (75-mile radius)
          </Popup>
        </Marker>

        {events.map(ev => (
          <Marker key={ev.id} position={[ev.lat, ev.lon]}>
            <Popup>
              <div style={{ maxWidth: 250 }}>
                <strong>{ev.title.slice(0, 80)}</strong><br />
                <span className={`badge badge-${ev.category}`} style={{fontSize:'0.65rem'}}>
                  {ev.category.replace('_', ' ')}
                </span><br />
                {ev.amount_usd && <span>{fmtMoney(ev.amount_usd)}</span>}
                {ev.amount_usd && ev.jobs && <span> &middot; </span>}
                {ev.jobs && <span>{ev.jobs.toLocaleString()} jobs</span>}
                <br />
                <button
                  onClick={() => onSelect(ev)}
                  style={{ marginTop: 4, fontSize: '0.8rem' }}
                >
                  View Details
                </button>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  )
}

export default EventMap
