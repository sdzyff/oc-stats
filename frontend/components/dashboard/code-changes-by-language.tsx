"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { useTranslations } from "@/components/locale-provider"

interface LangChange {
  name: string
  color: string
  additions: number
  deletions: number
}

interface CodeChangesByLanguageProps {
  data: LangChange[]
  loading?: boolean
}

function formatNumber(num: number): string {
  return num >= 1000 ? num.toLocaleString() : num.toString()
}

export function CodeChangesByLanguage({ data, loading }: CodeChangesByLanguageProps) {
  const t = useTranslations()
  const totalAdditions = data.reduce((sum, lang) => sum + lang.additions, 0)
  const totalDeletions = data.reduce((sum, lang) => sum + lang.deletions, 0)
  return (
    <Card className="bg-card border-border">
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-base font-medium text-foreground">
            {t.codeChangesByLanguage}
          </CardTitle>
          <div className="flex items-center gap-3 font-mono text-sm">
            <span className="text-[#22c55e]">+{formatNumber(totalAdditions)}</span>
            <span className="text-[#ef4444]">-{formatNumber(totalDeletions)}</span>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {data.map((lang) => (
            <div
              key={lang.name}
              className="flex items-center justify-between py-1"
            >
              <div className="flex items-center gap-2">
                <span
                  className="h-2.5 w-2.5 rounded-full"
                  style={{ backgroundColor: lang.color }}
                />
                <span className="text-sm text-foreground">{lang.name}</span>
              </div>
              <div className="flex items-center gap-4 font-mono text-sm">
                <span className="text-[#22c55e] w-16 text-right">
                  +{formatNumber(lang.additions)}
                </span>
                <span className="text-[#ef4444] w-12 text-right">
                  -{formatNumber(lang.deletions)}
                </span>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
