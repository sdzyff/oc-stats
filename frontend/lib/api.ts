/**
 * API client — fetches data from the Python backend.
 * In development (next dev), requests go to localhost:7823 via proxy.
 * In production (static build), requests go to the same origin.
 */

export interface Summary {
  total_cost: number
  total_cost_prev: number
  total_tokens: number
  total_tokens_prev: number
  sessions: number
  active_days: number
  tokens_input: number
  tokens_output: number
  tokens_cache_read: number
  tokens_cache_write: number
}

export interface TrendPoint {
  date: string
  cost: number
  tokens: number
}

export interface Provider {
  name: string
  cost: number
  percentage: number
  color: string
}

export interface ModelUsage {
  name: string
  tokens: number
}

export interface AgentStats {
  cost: number
  tokens: number
}

export interface ToolUsage {
  name: string
  count: number
}

export interface Session {
  id: string
  title: string
  project: string
  project_path: string
  provider: string
  cost: number
  tokens: number
  tokens_fmt: string
  duration_minutes: number
  duration_fmt: string
  time_created: number
  time_ago: string
}

export interface ModelTokenUsage {
  name: string
  input: number
  output: number
  cacheRead: number
  cacheWrite: number
  cost: number
}

export interface LangChange {
  name: string
  color: string
  additions: number
  deletions: number
}

export interface StatsResponse {
  summary: Summary
  trend: TrendPoint[]
  providers: Provider[]
  models: ModelUsage[]
  agents: { main: AgentStats; sub: AgentStats }
  tools: ToolUsage[]
  token_usage_by_model: ModelTokenUsage[]
  code_changes: LangChange[]
  sessions: Session[]
}

export interface ProjectsResponse {
  projects: string[]
}

const BASE =
  process.env.NODE_ENV === "development"
    ? "http://127.0.0.1:7823"
    : ""

export async function fetchStats(params: {
  project?: string
  since?: string
  agent?: string
  provider?: string
  model?: string
}): Promise<StatsResponse> {
  const qs = new URLSearchParams()
  if (params.project && params.project !== "all") qs.set("project", params.project)
  if (params.since) qs.set("since", params.since)
  if (params.agent) qs.set("agent", params.agent)
  if (params.provider) qs.set("provider", params.provider)
  if (params.model) qs.set("model", params.model)

  const res = await fetch(`${BASE}/api/stats?${qs}`)
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

export async function fetchProjects(): Promise<string[]> {
  const res = await fetch(`${BASE}/api/projects`)
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  const data: ProjectsResponse = await res.json()
  return data.projects
}
