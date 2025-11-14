import { useState, useEffect } from 'react'
import { api, Profile } from '../services/api'
import './TuningView.css'

export default function TuningView() {
  const [profiles, setProfiles] = useState<Profile[]>([])
  const [selectedProfile, setSelectedProfile] = useState<Profile | null>(null)

  useEffect(() => {
    loadProfiles()
  }, [])

  const loadProfiles = async () => {
    try {
      const data = await api.getProfiles()
      setProfiles(data)
      if (data.length > 0) {
        setSelectedProfile(data[0])
      }
    } catch (error) {
      console.error('Failed to load profiles:', error)
    }
  }

  return (
    <div className="tuning-view">
      <div className="tuning-header">
        <h2>Profile Tuning</h2>
        <select
          value={selectedProfile?.profile_id || ''}
          onChange={(e) => {
            const profile = profiles.find((p) => p.profile_id === e.target.value)
            setSelectedProfile(profile || null)
          }}
        >
          {profiles.map((p) => (
            <option key={p.profile_id} value={p.profile_id}>
              {p.profile_id} - {p.description}
            </option>
          ))}
        </select>
      </div>

      {selectedProfile && (
        <div className="profile-editor">
          <div className="editor-section">
            <h3>Profile Info</h3>
            <div className="info-grid">
              <div className="info-item">
                <label>ID:</label>
                <span>{selectedProfile.profile_id}</span>
              </div>
              <div className="info-item">
                <label>Description:</label>
                <span>{selectedProfile.description}</span>
              </div>
              <div className="info-item">
                <label>SKU Regex:</label>
                <span>{selectedProfile.sku_regex}</span>
              </div>
              <div className="info-item">
                <label>Colors:</label>
                <span>{selectedProfile.allowed_colors.join(', ')}</span>
              </div>
              <div className="info-item">
                <label>Shapes:</label>
                <span>{selectedProfile.shapes.join(', ')}</span>
              </div>
              <div className="info-item">
                <label>Count Range:</label>
                <span>
                  {selectedProfile.count_min} - {selectedProfile.count_max}
                  {selectedProfile.allow_zero && ' (allow zero)'}
                </span>
              </div>
            </div>
          </div>

          <div className="editor-section">
            <h3>Thresholds</h3>
            <pre className="threshold-json">
              {JSON.stringify(selectedProfile.thresholds, null, 2)}
            </pre>
            <p className="note">
              Note: Editing thresholds requires modifying the profiles.yaml file
              and restarting the service (hot-reload enabled).
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
