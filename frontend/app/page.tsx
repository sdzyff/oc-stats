"use client"

import { useState, useEffect, useCallback } from "react"
import { Navbar } from "@/components/dashboard/navbar"
import { MetricCard } from "@/components/dashboard/metric-card"
import { CostTokenChart } from "@/components/dashboard/cost-token-chart"
import { ProviderPieChart } from "@/components/dashboard/provider-pie-chart"
import { ModelBarChart } from "@/components/dashboard/model-bar-chart"
import { AgentBreakdown } from "@/components/dashboard/agent-breakdown"
import { ToolsBarChart } from "@/components/dashboard/tools-bar-chart"
import { TokenUsageByModel } from "@/components/dashboard/token-usage-by-model"
import { CodeChangesByLanguage } from "@/components/dashboard/code-changes-by-language"
import { SessionsTable } from "@/components/dashboard/sessions-table"
import { fetchStats, fetchProjects, type StatsResponse } from "@/lib/api"
import { useTranslations } from "@/components/locale-provider"

function formatTokens(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`
  if (n >= 1_000) return `${(n / 1_000).toFixed(0)}K`
  return String(n)
}

function trendPct(current: number, prev: number) {
  if (!prev) return undefined
  const pct = Math.round(((current - prev) / prev) * 100)
  return { value: Math.abs(pct), isPositive: pct >= 0 }
}

export default function Dashboard() {
  const [project, setProject] = useState("all")
  const [timeRange, setTimeRange] = useState("7d")
  const [projects, setProjects] = useState<string[]>([])
  const [stats, setStats] = useState<StatsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchProjects().then(setProjects).catch(() => {})
  }, [])

  const load = useCallback(() => {
    setLoading(true)
    setError(null)
    fetchStats({ project: project === "all" ? undefined : project, since: timeRange })
      .then((data) => { setStats(data); setLoading(false) })
      .catch((e) => { setError(e.message); setLoading(false) })
  }, [project, timeRange])

  useEffect(() => { load() }, [load])

  const t = useTranslations()
  const s = stats?.summary

  return (
    <div className="min-h-screen bg-background">
      <Navbar
        project={project}
        setProject={setProject}
        timeRange={timeRange}
        setTimeRange={setTimeRange}
        onRefresh={load}
        projects={projects}
      />

      <main className="container mx-auto px-4 py-6">
        {error && (
          <div className="mb-4 p-4 rounded-lg bg-red-900/20 border border-red-800 text-red-400 text-sm">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <MetricCard title={t.totalCost} value={s ? `$${s.total_cost.toFixed(2)}` : "—"} trend={s ? trendPct(s.total_cost, s.total_cost_prev) : undefined} loading={loading} />
          <MetricCard title={t.totalTokens} value={s ? formatTokens(s.total_tokens) : "—"} trend={s ? trendPct(s.total_tokens, s.total_tokens_prev) : undefined} loading={loading} />
          <MetricCard title={t.sessions} value={s ? String(s.sessions) : "—"} loading={loading} />
          <MetricCard title={t.activeDays} value={s ? String(s.active_days) : "—"} loading={loading} />
        </div>

        <div className="mb-6">
          <CostTokenChart data={stats?.trend ?? []} loading={loading} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
          <ProviderPieChart data={stats?.providers ?? []} loading={loading} />
          <ModelBarChart data={stats?.models ?? []} loading={loading} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
          <AgentBreakdown data={stats?.agents ?? null} loading={loading} />
          <ToolsBarChart data={stats?.tools ?? []} loading={loading} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
          <TokenUsageByModel data={stats?.token_usage_by_model ?? []} loading={loading} />
          <CodeChangesByLanguage data={stats?.code_changes ?? []} loading={loading} />
        </div>

        <div>
          <SessionsTable data={stats?.sessions ?? []} loading={loading} />
        </div>
      </main>
    </div>
  )
}
