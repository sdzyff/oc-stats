"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { ChartContainer, ChartTooltip, ChartTooltipContent, type ChartConfig } from "@/components/ui/chart"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, ResponsiveContainer } from "recharts"
import { useState } from "react"
import { cn } from "@/lib/utils"
import { useTranslations } from "@/components/locale-provider"

interface CostTokenChartProps {
  data: { date: string; cost: number; tokens: number }[]
  loading?: boolean
}

const chartConfig = {
  cost: {
    label: "Cost",
    color: "#00d4a0",
  },
  tokens: {
    label: "Tokens",
    color: "#f59e0b",
  },
} satisfies ChartConfig

export function CostTokenChart({ data, loading }: CostTokenChartProps) {
  const [showCost, setShowCost] = useState(true)
  const [showTokens, setShowTokens] = useState(true)
  const t = useTranslations()

  return (
    <Card className="bg-card border-border">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-base font-medium text-foreground">{t.costTokenTrend}</CardTitle>
        <div className="flex gap-4">
          <button
            onClick={() => setShowCost(!showCost)}
            className={cn(
              "flex items-center gap-2 text-xs font-medium transition-opacity",
              showCost ? "opacity-100" : "opacity-40"
            )}
          >
            <span className="h-2 w-2 rounded-full bg-primary" />
            <span className="text-muted-foreground">{t.cost}</span>
          </button>
          <button
            onClick={() => setShowTokens(!showTokens)}
            className={cn(
              "flex items-center gap-2 text-xs font-medium transition-opacity",
              showTokens ? "opacity-100" : "opacity-40"
            )}
          >
            <span className="h-2 w-2 rounded-full bg-[#f59e0b]" />
            <span className="text-muted-foreground">{t.tokens}</span>
          </button>
        </div>
      </CardHeader>
      <CardContent>
        <div className="h-[280px] w-full">
          <ChartContainer config={chartConfig} className="h-full w-full min-h-[280px]">
            <LineChart data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" vertical={false} />
            <XAxis
              dataKey="date"
              axisLine={false}
              tickLine={false}
              tick={{ fill: "#888888", fontSize: 12 }}
            />
            <YAxis
              yAxisId="cost"
              orientation="left"
              axisLine={false}
              tickLine={false}
              tick={{ fill: "#888888", fontSize: 12 }}
              tickFormatter={(value) => `$${value}`}
            />
            <YAxis
              yAxisId="tokens"
              orientation="right"
              axisLine={false}
              tickLine={false}
              tick={{ fill: "#888888", fontSize: 12 }}
              tickFormatter={(value) => `${(value / 1000).toFixed(0)}K`}
            />
            <ChartTooltip content={<ChartTooltipContent />} />
            {showCost && (
              <Line
                yAxisId="cost"
                type="monotone"
                dataKey="cost"
                stroke="#00d4a0"
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 4, fill: "#00d4a0" }}
              />
            )}
            {showTokens && (
              <Line
                yAxisId="tokens"
                type="monotone"
                dataKey="tokens"
                stroke="#f59e0b"
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 4, fill: "#f59e0b" }}
              />
            )}
            </LineChart>
          </ChartContainer>
        </div>
      </CardContent>
    </Card>
  )
}
