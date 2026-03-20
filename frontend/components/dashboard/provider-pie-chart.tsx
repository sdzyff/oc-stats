"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { ChartContainer, ChartTooltip, ChartTooltipContent, type ChartConfig } from "@/components/ui/chart"
import { PieChart, Pie, Cell } from "recharts"
import { useTranslations } from "@/components/locale-provider"

interface ProviderPieChartProps {
  data: { name: string; cost: number; percentage: number; color: string }[]
  loading?: boolean
}

export function ProviderPieChart({ data, loading }: ProviderPieChartProps) {
  const t = useTranslations()
  const totalCost = data.reduce((sum, item) => sum + item.cost, 0)
  const chartConfig = Object.fromEntries(
    data.map((d) => [d.name.toLowerCase().replace(/\s+/g, "_"), { label: d.name, color: d.color }])
  ) as ChartConfig
  const pieData = data.map((d) => ({ ...d, value: d.percentage }))
  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-medium text-foreground">{t.providerCostBreakdown}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-[220px] w-full">
          <ChartContainer config={chartConfig} className="h-full w-full min-h-[220px]">
            <PieChart>
            <ChartTooltip content={<ChartTooltipContent />} />
            <Pie
              data={pieData}
              cx="50%"
              cy="50%"
              innerRadius={50}
              outerRadius={80}
              paddingAngle={2}
              dataKey="value"
              nameKey="name"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} stroke="transparent" />
              ))}
            </Pie>
            <text
              x="50%"
              y="46%"
              textAnchor="middle"
              dominantBaseline="middle"
              className="fill-muted-foreground text-xs"
            >
              {t.total}
            </text>
            <text
              x="50%"
              y="56%"
              textAnchor="middle"
              dominantBaseline="middle"
              fill="white"
              fontSize="16"
              fontFamily="monospace"
              fontWeight="600"
            >
              ${totalCost.toFixed(2)}
            </text>
          </PieChart>
          </ChartContainer>
        </div>
        <div className="flex justify-center gap-6 mt-2">
          {data.map((item) => (
            <div key={item.name} className="flex items-center gap-2">
              <span className="h-2 w-2 rounded-full" style={{ backgroundColor: item.color }} />
              <span className="text-xs text-muted-foreground">{item.name}</span>
              <span className="text-xs font-mono text-foreground">{item.percentage}%</span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
