export type Locale = "en" | "zh"

const translations = {
  en: {
    // Navbar
    allProjects: "All Projects",
    today: "Today",
    days7: "7 days",
    days30: "30 days",

    // Metric cards
    totalCost: "Total Cost",
    totalTokens: "Total Tokens",
    sessions: "Sessions",
    activeDays: "Active Days",

    // Cost & Token chart
    costTokenTrend: "Cost & Token Trend",
    cost: "Cost",
    tokens: "Tokens",

    // Provider pie
    providerCostBreakdown: "Provider Cost Breakdown",
    total: "Total",

    // Model bar
    modelTokenUsage: "Model Token Usage",
    noData: "No data",

    // Agent breakdown
    agentBreakdown: "Agent Breakdown",
    mainAgent: "Main Agent",
    subAgents: "Sub Agents",

    // Tools
    topToolsUsage: "Top 10 Tools",

    // Token usage by model
    tokenUsageByModel: "Token Usage by Model",
    input: "Input",
    output: "Output",
    cacheRead: "Cache Read",
    cacheWrite: "Cache Write",
    totalInput: "Input",
    totalOutput: "Output",
    totalCache: "Cache",
    totalCostLabel: "Cost",

    // Code changes
    codeChangesByLanguage: "Code Changes by Language",

    // Sessions table
    sessionsTitle: "Sessions",
    searchPlaceholder: "Search sessions...",
    colTitle: "Title",
    colProject: "Project",
    colProvider: "Provider",
    colCost: "Cost",
    colTokens: "Tokens",
    colDuration: "Duration",
    colTime: "Time",
  },
  zh: {
    // Navbar
    allProjects: "所有项目",
    today: "今日",
    days7: "7天",
    days30: "30天",

    // Metric cards
    totalCost: "总费用",
    totalTokens: "总 Token",
    sessions: "会话数",
    activeDays: "活跃天数",

    // Cost & Token chart
    costTokenTrend: "费用 & Token 趋势",
    cost: "费用",
    tokens: "Token",

    // Provider pie
    providerCostBreakdown: "Provider 费用占比",
    total: "总计",

    // Model bar
    modelTokenUsage: "模型 Token 消耗",
    noData: "暂无数据",

    // Agent breakdown
    agentBreakdown: "Agent 消耗分解",
    mainAgent: "主 Agent",
    subAgents: "子 Agent",

    // Tools
    topToolsUsage: "工具使用 Top 10",

    // Token usage by model
    tokenUsageByModel: "Token 用量（按模型）",
    input: "输入",
    output: "输出",
    cacheRead: "缓存读",
    cacheWrite: "缓存写",
    totalInput: "输入",
    totalOutput: "输出",
    totalCache: "缓存",
    totalCostLabel: "成本",

    // Code changes
    codeChangesByLanguage: "代码变更（按语言）",

    // Sessions table
    sessionsTitle: "会话列表",
    searchPlaceholder: "搜索会话...",
    colTitle: "标题",
    colProject: "项目",
    colProvider: "Provider",
    colCost: "费用",
    colTokens: "Token",
    colDuration: "时长",
    colTime: "时间",
  },
} as const

export type TranslationKey = keyof typeof translations.en

export function getTranslations(locale: Locale) {
  return translations[locale]
}
