import { useState, useEffect, useRef } from 'react'
import { api, InspectionResult, Profile } from '../services/api'
import './RunView.css'

export default function RunView() {
  const [profiles, setProfiles] = useState<Profile[]>([])
  const [selectedSku, setSelectedSku] = useState<string>('')
  const [ocrEnabled, setOcrEnabled] = useState(false)
  const [autoTrigger, setAutoTrigger] = useState(false)
  const [inspecting, setInspecting] = useState(false)
  const [result, setResult] = useState<InspectionResult | null>(null)
  const [results, setResults] = useState<InspectionResult[]>([])
  const [previewUrl, setPreviewUrl] = useState<string>('')
  const [overlayUrl, setOverlayUrl] = useState<string>('')
  const wsRef = useRef<WebSocket | null>(null)
  const timerRef = useRef<number | null>(null)

  useEffect(() => {
    loadProfiles()
    connectWebSocket()

    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
      if (timerRef.current) {
        clearInterval(timerRef.current)
      }
    }
  }, [])

  useEffect(() => {
    if (autoTrigger) {
      timerRef.current = window.setInterval(() => {
        handleInspect()
      }, 3000)
    } else {
      if (timerRef.current) {
        clearInterval(timerRef.current)
        timerRef.current = null
      }
    }
  }, [autoTrigger])

  const loadProfiles = async () => {
    try {
      const data = await api.getProfiles()
      setProfiles(data)
    } catch (error) {
      console.error('Failed to load profiles:', error)
    }
  }

  const connectWebSocket = () => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/api/ws/preview`

    const ws = new WebSocket(wsUrl)

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      if (data.type === 'frame') {
        setPreviewUrl(`data:image/jpeg;base64,${data.data}`)
      }
    }

    ws.onerror = () => {
      console.error('WebSocket error')
    }

    ws.onclose = () => {
      // Reconnect after delay
      setTimeout(connectWebSocket, 5000)
    }

    wsRef.current = ws
  }

  const handleInspect = async () => {
    if (inspecting) return

    setInspecting(true)
    try {
      const params: any = {
        capture: true,
      }

      if (!ocrEnabled && selectedSku) {
        params.sku = selectedSku
      }

      const data = await api.inspect(params)
      setResult(data)

      // Load overlay
      if (data.overlay_path) {
        const overlayPath = data.overlay_path.replace('apps/edge/', '/')
        setOverlayUrl(overlayPath)
      }

      // Add to results
      setResults((prev) => [data, ...prev].slice(0, 100))
    } catch (error) {
      console.error('Inspection failed:', error)
    } finally {
      setInspecting(false)
    }
  }

  return (
    <div className="run-view">
      <div className="left-panel">
        <div className="preview-section">
          <h3>Live Preview</h3>
          <div className="preview-container">
            {overlayUrl ? (
              <img src={overlayUrl} alt="Overlay" className="preview-image" />
            ) : previewUrl ? (
              <img src={previewUrl} alt="Preview" className="preview-image" />
            ) : (
              <div className="preview-placeholder">No preview</div>
            )}
          </div>
        </div>

        <div className="controls-section">
          <h3>Controls</h3>

          <div className="control-row">
            <label>SKU:</label>
            <select
              value={selectedSku}
              onChange={(e) => setSelectedSku(e.target.value)}
              disabled={ocrEnabled}
            >
              <option value="">Auto-detect</option>
              <option value="215/60R16">215/60R16</option>
              <option value="225/55R17">225/55R17</option>
              <option value="235/45R18">235/45R18</option>
              <option value="195/65R15">195/65R15</option>
              <option value="205/55R16">205/55R16</option>
            </select>
          </div>

          <div className="control-row">
            <label>
              <input
                type="checkbox"
                checked={ocrEnabled}
                onChange={(e) => setOcrEnabled(e.target.checked)}
              />
              Enable OCR
            </label>
          </div>

          <div className="control-row">
            <label>
              <input
                type="checkbox"
                checked={autoTrigger}
                onChange={(e) => setAutoTrigger(e.target.checked)}
              />
              Auto Trigger (3s)
            </label>
          </div>

          <button
            className="btn-primary"
            onClick={handleInspect}
            disabled={inspecting || autoTrigger}
          >
            {inspecting ? 'Inspecting...' : 'Inspect Now'}
          </button>
        </div>
      </div>

      <div className="right-panel">
        {result && (
          <div className="result-section">
            <h3>Result</h3>
            <div className={`result-badge ${result.result.toLowerCase()}`}>
              {result.result}
            </div>
            <div className="result-details">
              <div className="detail-row">
                <span>SKU:</span>
                <span>{result.sku || 'N/A'}</span>
              </div>
              <div className="detail-row">
                <span>Profile:</span>
                <span>{result.profile_id || 'N/A'}</span>
              </div>
              <div className="detail-row">
                <span>Marks Found:</span>
                <span>{result.mark_count}</span>
              </div>
              <div className="detail-row">
                <span>Latency:</span>
                <span>{result.latency_ms.toFixed(1)} ms</span>
              </div>
              {result.reasons.length > 0 && (
                <div className="reasons">
                  <strong>Reasons:</strong>
                  <ul>
                    {result.reasons.map((r, i) => (
                      <li key={i}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}

        <div className="history-section">
          <h3>Recent Results ({results.length})</h3>
          <div className="history-table">
            <table>
              <thead>
                <tr>
                  <th>Time</th>
                  <th>SKU</th>
                  <th>Result</th>
                  <th>Marks</th>
                  <th>Latency</th>
                </tr>
              </thead>
              <tbody>
                {results.map((r, i) => (
                  <tr key={i}>
                    <td>{new Date(r.ts).toLocaleTimeString()}</td>
                    <td>{r.sku || '-'}</td>
                    <td>
                      <span className={`badge ${r.result.toLowerCase()}`}>
                        {r.result}
                      </span>
                    </td>
                    <td>{r.mark_count}</td>
                    <td>{r.latency_ms.toFixed(0)}ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}
