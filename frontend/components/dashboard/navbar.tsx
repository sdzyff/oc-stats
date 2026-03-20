"use client"

import { RefreshCw } from "lucide-react"
import { Button } from "@/components/ui/button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { useTranslations } from "@/components/locale-provider"

interface NavbarProps {
  project: string
  setProject: (value: string) => void
  timeRange: string
  setTimeRange: (value: string) => void
  onRefresh: () => void
  projects: string[]
}

export function Navbar({ project, setProject, timeRange, setTimeRange, onRefresh, projects }: NavbarProps) {
  const t = useTranslations()
  return (
    <header className="sticky top-0 z-50 w-full border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-14 items-center justify-between px-4 mx-auto">
        <div className="flex items-center gap-2">
          <span className="text-lg font-bold text-primary">oc-stats</span>
        </div>

        <div className="flex items-center gap-3">
          <Select value={project} onValueChange={setProject}>
            <SelectTrigger className="w-40 bg-secondary border-border text-foreground h-8">
              <SelectValue placeholder="Select project" />
            </SelectTrigger>
            <SelectContent className="bg-card border-border">
              <SelectItem value="all">{t.allProjects}</SelectItem>
              {projects.map((p) => (
                <SelectItem key={p} value={p}>{p.split("/").pop() || p}</SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Select value={timeRange} onValueChange={setTimeRange}>
            <SelectTrigger className="w-28 bg-secondary border-border text-foreground h-8">
              <SelectValue placeholder="Time range" />
            </SelectTrigger>
            <SelectContent className="bg-card border-border">
              <SelectItem value="today">{t.today}</SelectItem>
              <SelectItem value="7d">{t.days7}</SelectItem>
              <SelectItem value="30d">{t.days30}</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <Button
          variant="ghost"
          size="icon"
          onClick={onRefresh}
          className="text-muted-foreground hover:text-foreground hover:bg-secondary"
        >
          <RefreshCw className="h-4 w-4" />
          <span className="sr-only">Refresh</span>
        </Button>
      </div>
    </header>
  )
}
