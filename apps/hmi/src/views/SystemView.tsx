import { useState, useEffect } from 'react'
import { api, HealthResponse, StatsResponse } from '../services/api'
import './SystemView.css'

export default function SystemView() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [stats, setStats] = useState<StatsResponse | null>(null)

  useEffect(() => {
    loadHealth()
    loadStats()
  }, [])

  const loadHealth = async () => {
    try {
      const data = await api.getHealth()
      setHealth(data)
    } catch (error) {
      console.error('Failed to load health:', error)
    }
  }

  const loadStats = async () => {
    try {
      const data = await api.getStats()
      setStats(data)
    } catch (error) {
      console.error('Failed to load stats:', error)
    }
  }

  return (
    <div className="system-view">
      <div className="system-grid">
        <div className="system-card">
          <h3>System Health</h3>
          {health ? (
            <div className="health-info">
              <div className="health-item">
                <span className="status-indicator healthy" />
                <span>Status: {health.status}</span>
              </div>
              <div className="health-item">
                <label>Camera:</label>
                <span>{health.camera}</span>
              </div>
              <div className="health-item">
                <label>Profiles Loaded:</label>
                <span>{health.profiles_loaded}</span>
              </div>
              <div className="health-item">
                <label>Config Hash:</label>
                <span className="monospace">{health.config_hash.substring(0, 12)}...</span>
              </div>
            </div>
          ) : (
            <p>Loading...</p>
          )}
        </div>

        <div className="system-card">
          <h3>Statistics</h3>
          {stats ? (
            <div className="stats-info">
              <div className="stat-row">
                <label>Total Inspections:</label>
                <span className="stat-value">{stats.total}</span>
              </div>
              <div className="stat-row">
                <label>Pass Rate:</label>
                <span className="stat-value pass">
                  {stats.total > 0
                    ? ((stats.pass_count / stats.total) * 100).toFixed(1)
                    : 0}
                  %
                </span>
              </div>
              <div className="stat-row">
                <label>Fail Count:</label>
                <span className="stat-value fail">{stats.fail_count}</span>
              </div>
              <div className="stat-row">
                <label>Avg Latency:</label>
                <span className="stat-value">{stats.avg_latency_ms.toFixed(1)} ms</span>
              </div>
            </div>
          ) : (
            <p>Loading...</p>
          )}
        </div>

        <div className="system-card full-width">
          <h3>Top Failure Reasons</h3>
          {stats && stats.top_reasons.length > 0 ? (
            <div className="reasons-chart">
              {stats.top_reasons.map(([reason, count]) => (
                <div key={reason} className="reason-bar">
                  <span className="reason-label">{reason}</span>
                  <div className="bar-container">
                    <div
                      className="bar-fill"
                      style={{
                        width: `${(count / stats.top_reasons[0][1]) * 100}%`,
                      }}
                    />
                  </div>
                  <span className="reason-count">{count}</span>
                </div>
              ))}
            </div>
          ) : (
            <p>No data</p>
          )}
        </div>

        <div className="system-card full-width">
          <h3>Quick Links</h3>
          <div className="links">
            <a href="/api/docs" target="_blank" rel="noopener noreferrer">
              API Documentation (Swagger)
            </a>
            <a href="https://github.com/dotmark-qa/dotmark-qa" target="_blank" rel="noopener noreferrer">
              GitHub Repository
            </a>
          </div>
        </div>
      </div>
    </div>
  )
}
