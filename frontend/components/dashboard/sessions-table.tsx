"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Input } from "@/components/ui/input"
import { Search } from "lucide-react"
import { useState } from "react"
import { useTranslations } from "@/components/locale-provider"

interface Session {
  id: string
  title: string
  project: string
  provider: string
  cost: number
  tokens_fmt: string
  duration_fmt: string
  time_ago: string
}

interface SessionsTableProps {
  data: Session[]
  loading?: boolean
}

export function SessionsTable({ data, loading }: SessionsTableProps) {
  const t = useTranslations()
  const [search, setSearch] = useState("")

  const filteredSessions = data.filter(
    (session) =>
      session.title.toLowerCase().includes(search.toLowerCase()) ||
      session.project.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <Card className="bg-card border-border">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-base font-medium text-foreground">{t.sessionsTitle}</CardTitle>
        <div className="relative w-64">
          <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder={t.searchPlaceholder}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-8 bg-secondary border-border text-foreground placeholder:text-muted-foreground h-9"
          />
        </div>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow className="border-border hover:bg-transparent">
              <TableHead className="text-muted-foreground">{t.colTitle}</TableHead>
              <TableHead className="text-muted-foreground">{t.colProject}</TableHead>
              <TableHead className="text-muted-foreground">{t.colProvider}</TableHead>
              <TableHead className="text-muted-foreground text-right">{t.colCost}</TableHead>
              <TableHead className="text-muted-foreground text-right">{t.colTokens}</TableHead>
              <TableHead className="text-muted-foreground text-right">{t.colDuration}</TableHead>
              <TableHead className="text-muted-foreground text-right">{t.colTime}</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredSessions.map((session) => (
              <TableRow key={session.id} className="border-border hover:bg-secondary/50 transition-colors">
                <TableCell className="font-medium text-foreground max-w-[200px] truncate">{session.title}</TableCell>
                <TableCell className="text-muted-foreground font-mono text-xs">{session.project}</TableCell>
                <TableCell>
                  <span className="text-xs font-medium px-2 py-0.5 rounded bg-primary/20 text-primary">
                    {session.provider}
                  </span>
                </TableCell>
                <TableCell className="text-right font-mono text-foreground">${session.cost.toFixed(2)}</TableCell>
                <TableCell className="text-right font-mono text-muted-foreground">{session.tokens_fmt}</TableCell>
                <TableCell className="text-right text-muted-foreground">{session.duration_fmt}</TableCell>
                <TableCell className="text-right text-muted-foreground">{session.time_ago}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}
