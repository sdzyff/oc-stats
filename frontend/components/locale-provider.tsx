"use client"

import { createContext, useContext, useEffect, useState } from "react"
import { type Locale, getTranslations } from "@/lib/i18n"

const LocaleContext = createContext<Locale>("en")

export function LocaleProvider({ children }: { children: React.ReactNode }) {
  const [locale, setLocale] = useState<Locale>("en")

  useEffect(() => {
    const lang = navigator.language.toLowerCase()
    setLocale(lang.startsWith("zh") ? "zh" : "en")
  }, [])

  return (
    <LocaleContext.Provider value={locale}>
      {children}
    </LocaleContext.Provider>
  )
}

export function useTranslations() {
  const locale = useContext(LocaleContext)
  return getTranslations(locale)
}
