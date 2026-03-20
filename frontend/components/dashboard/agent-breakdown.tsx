"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { useTranslations } from "@/components/locale-provider"

function formatTokens(tokens: number) {
  if (tokens >= 1000000) return `${(tokens / 1000000).toFixed(1)}M`
  return `${(tokens / 1000).toFixed(0)}K`
}

interface AgentBreakdownProps {
  data: { main: { cost: number; tokens: number }; sub: { cost: number; tokens: number } } | null
  loading?: boolean
}

export function AgentBreakdown({ data, loading }: AgentBreakdownProps) {
  const t = useTranslations()
  const items = [
    { name: t.mainAgent, cost: data?.main.cost ?? 0, tokens: data?.main.tokens ?? 0, color: "#00d4a0" },
    { name: t.subAgents, cost: data?.sub.cost ?? 0, tokens: data?.sub.tokens ?? 0, color: "#888888" },
  ]
  const maxCost = Math.max(...items.map((d) => d.cost), 1)
  const maxTokens = Math.max(...items.map((d) => d.tokens), 1)
  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-medium text-foreground">{t.agentBreakdown}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-6">
          {/* Cost comparison */}
          <div>
            <p className="text-xs text-muted-foreground mb-3">{t.cost}</p>
            <div className="flex flex-col gap-3">
              {items.map((item) => (
                <div key={`cost-${item.name}`} className="flex flex-col gap-1">
                  <div className="flex justify-between items-center">
                    <span className="text-xs text-muted-foreground">{item.name}</span>
                    <span className="text-xs font-mono text-foreground">${item.cost.toFixed(2)}</span>
                  </div>
                  <div className="h-2 bg-secondary rounded-sm overflow-hidden">
                    <div
                      className="h-full rounded-sm transition-all"
                      style={{
                        width: `${(item.cost / maxCost) * 100}%`,
                        backgroundColor: item.color,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
          {/* Token comparison */}
          <div>
            <p className="text-xs text-muted-foreground mb-3">{t.tokens}</p>
            <div className="flex flex-col gap-3">
              {items.map((item) => (
                <div key={`tokens-${item.name}`} className="flex flex-col gap-1">
                  <div className="flex justify-between items-center">
                    <span className="text-xs text-muted-foreground">{item.name}</span>
                    <span className="text-xs font-mono text-foreground">{formatTokens(item.tokens)}</span>
                  </div>
                  <div className="h-2 bg-secondary rounded-sm overflow-hidden">
                    <div
                      className="h-full rounded-sm transition-all"
                      style={{
                        width: `${(item.tokens / maxTokens) * 100}%`,
                        backgroundColor: item.color,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
