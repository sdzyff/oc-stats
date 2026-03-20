"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { useTranslations } from "@/components/locale-provider"

interface ModelTokenUsage {
  name: string
  input: number
  output: number
  cacheRead: number
  cacheWrite: number
  cost: number
}

interface TokenUsageByModelProps {
  data: ModelTokenUsage[]
  loading?: boolean
}

const tokenColors = {
  input: "#00d4a0",
  output: "#8b5cf6",
  cacheRead: "#06b6d4",
  cacheWrite: "#f59e0b",
}

function formatTokens(tokens: number): string {
  if (tokens >= 1000000) {
    return `${(tokens / 1000000).toFixed(1)}M`
  }
  if (tokens >= 1000) {
    return `${(tokens / 1000).toFixed(1)}K`
  }
  return tokens.toString()
}

export function TokenUsageByModel({ data, loading }: TokenUsageByModelProps) {
  const t = useTranslations()
  const totals = data.reduce(
    (acc, model) => ({
      input: acc.input + model.input,
      output: acc.output + model.output,
      cacheRead: acc.cacheRead + model.cacheRead,
      cacheWrite: acc.cacheWrite + model.cacheWrite,
      cost: acc.cost + model.cost,
    }),
    { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, cost: 0 }
  )
  const maxTotal = Math.max(
    ...data.map((m) => m.input + m.output + m.cacheRead + m.cacheWrite),
    1
  )

  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-medium text-foreground">
          {t.tokenUsageByModel}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {data.map((model) => {
            const total = model.input + model.output + model.cacheRead + model.cacheWrite
            const widthPercent = (total / maxTotal) * 100

            const inputPercent = (model.input / total) * 100
            const outputPercent = (model.output / total) * 100
            const cacheReadPercent = (model.cacheRead / total) * 100
            const cacheWritePercent = (model.cacheWrite / total) * 100

            return (
              <div key={model.name} className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-sm text-foreground">
                    {model.name}
                  </span>
                  <div className="flex items-center gap-4">
                    <span className="font-mono text-sm text-[#f59e0b]">
                      ${model.cost}
                    </span>
                    <span className="font-mono text-sm text-muted-foreground w-16 text-right">
                      {formatTokens(total)}
                    </span>
                  </div>
                </div>
                <div
                  className="h-3 rounded-sm overflow-hidden flex"
                  style={{ width: `${widthPercent}%` }}
                >
                  <div
                    style={{
                      width: `${inputPercent}%`,
                      backgroundColor: tokenColors.input,
                    }}
                  />
                  <div
                    style={{
                      width: `${outputPercent}%`,
                      backgroundColor: tokenColors.output,
                    }}
                  />
                  <div
                    style={{
                      width: `${cacheReadPercent}%`,
                      backgroundColor: tokenColors.cacheRead,
                    }}
                  />
                  <div
                    style={{
                      width: `${cacheWritePercent}%`,
                      backgroundColor: tokenColors.cacheWrite,
                    }}
                  />
                </div>
              </div>
            )
          })}
        </div>

        {/* Legend */}
        <div className="flex items-center justify-center gap-6 mt-6 text-xs text-muted-foreground">
          <div className="flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: tokenColors.input }}
            />
            <span>{t.input}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: tokenColors.output }}
            />
            <span>{t.output}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: tokenColors.cacheRead }}
            />
            <span>{t.cacheRead}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: tokenColors.cacheWrite }}
            />
            <span>{t.cacheWrite}</span>
          </div>
        </div>

        {/* Summary */}
        <div className="grid grid-cols-4 gap-2 mt-4 pt-4 border-t border-border">
          <div className="text-center">
            <div className="text-xs text-muted-foreground mb-1">{t.totalInput}</div>
            <div className="font-mono text-sm text-foreground">
              {formatTokens(totals.input)}
            </div>
          </div>
          <div className="text-center">
            <div className="text-xs text-muted-foreground mb-1">{t.totalOutput}</div>
            <div className="font-mono text-sm text-foreground">
              {formatTokens(totals.output)}
            </div>
          </div>
          <div className="text-center">
            <div className="text-xs text-muted-foreground mb-1">{t.totalCache}</div>
            <div className="font-mono text-sm text-foreground">
              {formatTokens(totals.cacheRead + totals.cacheWrite)}
            </div>
          </div>
          <div className="text-center">
            <div className="text-xs text-muted-foreground mb-1">{t.totalCostLabel}</div>
            <div className="font-mono text-sm text-[#f59e0b]">
              ${totals.cost}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
