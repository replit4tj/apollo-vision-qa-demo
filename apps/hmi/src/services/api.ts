import axios from 'axios'

const API_BASE = '/api'

export interface MarkMetrics {
  color: 'yellow' | 'red'
  shape: 'dot' | 'donut'
  fill: number
  circ: number
  edge_cont: number
  overspray: number
  ring_cont?: number
  thickness_cov?: number
  bbox: number[]
}

export interface InspectionResult {
  ts: string
  sku?: string
  profile_id?: string
  result: 'PASS' | 'FAIL'
  reasons: string[]
  mark_count: number
  per_mark: MarkMetrics[]
  latency_ms: number
  image_path?: string
  overlay_path?: string
}

export interface Profile {
  profile_id: string
  sku_regex: string
  description: string
  allowed_colors: string[]
  shapes: string[]
  count_min: number
  count_max: number
  allow_zero: boolean
  thresholds: any
}

export interface HealthResponse {
  status: string
  camera: string
  profiles_loaded: number
  config_hash: string
}

export interface StatsResponse {
  total: number
  pass_count: number
  fail_count: number
  avg_latency_ms: number
  top_reasons: [string, number][]
}

export const api = {
  async inspect(params: {
    sku?: string
    profile_id?: string
    capture?: boolean
    image_b64?: string
  }): Promise<InspectionResult> {
    const res = await axios.post(`${API_BASE}/inspect`, params)
    return res.data
  },

  async getLast(): Promise<InspectionResult> {
    const res = await axios.get(`${API_BASE}/last`)
    return res.data
  },

  async getProfiles(): Promise<Profile[]> {
    const res = await axios.get(`${API_BASE}/profiles`)
    return res.data
  },

  async getProfile(id: string): Promise<Profile> {
    const res = await axios.get(`${API_BASE}/profiles/${id}`)
    return res.data
  },

  async getStats(params?: {
    from_ts?: string
    to_ts?: string
    sku?: string
    result?: string
  }): Promise<StatsResponse> {
    const res = await axios.get(`${API_BASE}/stats`, { params })
    return res.data
  },

  async getHealth(): Promise<HealthResponse> {
    const res = await axios.get(`${API_BASE}/health`)
    return res.data
  },
}
