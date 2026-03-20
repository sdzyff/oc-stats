"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

function formatTokens(tokens: number) {
  if (tokens >= 1000000) return `${(tokens / 1000000).toFixed(1)}M`
  return `${(tokens / 1000).toFixed(0)}K`
}

import { useTranslations } from "@/components/locale-provider"

interface ModelBarChartProps {
  data: { name: string; tokens: number }[]
  loading?: boolean
}

export function ModelBarChart({ data, loading }: ModelBarChartProps) {
  const t = useTranslations()
  const maxTokens = Math.max(...data.map((d) => d.tokens), 1)
  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-medium text-foreground">{t.modelTokenUsage}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex flex-col gap-3">
          {data.length === 0 && !loading && (
            <p className="text-xs text-muted-foreground">{t.noData}</p>
          )}
          {data.map((item) => (
            <div key={item.name} className="flex items-center gap-3">
              <span className="text-xs text-muted-foreground w-32 truncate">{item.name}</span>
              <div className="flex-1 h-5 bg-secondary rounded-sm overflow-hidden">
                <div
                  className="h-full bg-primary rounded-sm transition-all"
                  style={{ width: `${(item.tokens / maxTokens) * 100}%` }}
                />
              </div>
              <span className="text-xs font-mono text-foreground w-12 text-right">
                {formatTokens(item.tokens)}
              </span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
