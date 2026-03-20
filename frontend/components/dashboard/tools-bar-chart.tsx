"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { useTranslations } from "@/components/locale-provider"

interface ToolsBarChartProps {
  data: { name: string; count: number }[]
  loading?: boolean
}

export function ToolsBarChart({ data, loading }: ToolsBarChartProps) {
  const t = useTranslations()
  const maxCount = Math.max(...data.map((d) => d.count), 1)
  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-medium text-foreground">{t.topToolsUsage}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex flex-col gap-2">
          {data.map((item, index) => (
            <div key={item.name} className="flex items-center gap-3">
              <span className="text-xs text-muted-foreground w-16 truncate font-mono">{item.name}</span>
              <div className="flex-1 h-4 bg-secondary rounded-sm overflow-hidden">
                <div
                  className="h-full rounded-sm transition-all"
                  style={{
                    width: `${(item.count / maxCount) * 100}%`,
                    backgroundColor: index === 0 ? "#00d4a0" : "#00b388",
                    opacity: 1 - index * 0.08,
                  }}
                />
              </div>
              <span className="text-xs font-mono text-foreground w-10 text-right">{item.count}</span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
