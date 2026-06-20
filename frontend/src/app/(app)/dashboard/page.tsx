"use client"

import { useEffect, useState } from "react"
import { motion } from "framer-motion"
import {
  Languages,
  MessageSquare,
  Mic,
  Video,
  FileText,
  Image,
  TrendingUp,
  Zap,
  Globe,
  ArrowRight,
  Loader2,
} from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import Link from "next/link"
import { analyticsApi } from "@/lib/api"

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
}

const stagger = {
  animate: { transition: { staggerChildren: 0.08 } },
}

// ── Quick Actions ───────────────────────────────────────────────

const quickActions = [
  { label: "Quick Translate", description: "Instant text translation with AI insights", icon: Languages, href: "/translate", gradient: "from-violet-500/10 to-indigo-500/10 hover:from-violet-500/20 hover:to-indigo-500/20", iconColor: "text-violet-500" },
  { label: "AI Chat", description: "Multilingual conversations with AI analysis", icon: MessageSquare, href: "/chat", gradient: "from-cyan-500/10 to-blue-500/10 hover:from-cyan-500/20 hover:to-blue-500/20", iconColor: "text-cyan-500" },
  { label: "Voice Mode", description: "Real-time speech translation", icon: Mic, href: "/voice", gradient: "from-emerald-500/10 to-teal-500/10 hover:from-emerald-500/20 hover:to-teal-500/20", iconColor: "text-emerald-500" },
  { label: "Meeting Assistant", description: "Upload recordings for AI summarization", icon: Video, href: "/meetings", gradient: "from-rose-500/10 to-pink-500/10 hover:from-rose-500/20 hover:to-pink-500/20", iconColor: "text-rose-500" },
  { label: "Document Translation", description: "Translate PDFs, DOCX, and text files", icon: FileText, href: "/documents", gradient: "from-amber-500/10 to-orange-500/10 hover:from-amber-500/20 hover:to-orange-500/20", iconColor: "text-amber-500" },
  { label: "OCR Scanner", description: "Extract and translate text from images", icon: Image, href: "/ocr", gradient: "from-fuchsia-500/10 to-purple-500/10 hover:from-fuchsia-500/20 hover:to-purple-500/20", iconColor: "text-fuchsia-500" },
]

export default function DashboardPage() {
  const [stats, setStats] = useState({
    total_translations: 0,
    total_conversations: 0,
    total_voice_sessions: 0,
    total_documents: 0,
    total_meetings: 0,
    languages_used: [] as string[],
  })
  const [languageUsage, setLanguageUsage] = useState<Array<{ language: string; count: number }>>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    async function fetchDashboardData() {
      try {
        const [dashboardRes, languagesRes] = await Promise.all([
          analyticsApi.getDashboard(),
          analyticsApi.getLanguageUsage(),
        ])
        
        setStats(dashboardRes.data)
        setLanguageUsage(languagesRes.data)
      } catch (error) {
        console.error("Failed to fetch dashboard data:", error)
      } finally {
        setIsLoading(false)
      }
    }

    fetchDashboardData()
  }, [])

  const statsCards = [
    { label: "Total Translations", value: stats.total_translations, change: "+12%", icon: Languages, color: "from-violet-500 to-indigo-500" },
    { label: "AI Conversations", value: stats.total_conversations, change: "+8%", icon: MessageSquare, color: "from-cyan-500 to-blue-500" },
    { label: "Voice Sessions", value: stats.total_voice_sessions, change: "+24%", icon: Mic, color: "from-emerald-500 to-teal-500" },
    { label: "Documents", value: stats.total_documents, change: "+5%", icon: FileText, color: "from-amber-500 to-orange-500" },
  ]

  return (
    <div className="p-6 md:p-8 space-y-8 max-w-[1400px] mx-auto">
      {/* Header */}
      <motion.div {...fadeInUp} transition={{ duration: 0.5 }}>
        <h1 className="text-3xl font-bold tracking-tight">
          Welcome back 👋
        </h1>
        <p className="text-muted-foreground mt-1">
          Here&apos;s an overview of your communication activity.
        </p>
      </motion.div>

      {/* Stats Grid */}
      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i} className="border-border/50 bg-card/50">
              <CardContent className="p-5">
                <Skeleton className="h-4 w-24 mb-2" />
                <Skeleton className="h-8 w-16 mb-3" />
                <Skeleton className="h-4 w-32" />
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <motion.div
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4"
          variants={stagger}
          initial="initial"
          animate="animate"
        >
          {statsCards.map((stat) => {
            const Icon = stat.icon
            return (
              <motion.div key={stat.label} variants={fadeInUp} transition={{ duration: 0.4 }}>
                <Card className="relative overflow-hidden border-border/50 bg-card/50 backdrop-blur-sm hover:shadow-lg hover:shadow-violet-500/5 transition-all duration-300 group">
                  <CardContent className="p-5">
                    <div className="flex items-start justify-between">
                      <div className="space-y-2">
                        <p className="text-sm text-muted-foreground">{stat.label}</p>
                        <p className="text-3xl font-bold tracking-tight">{stat.value.toLocaleString()}</p>
                      </div>
                      <div className={`p-2.5 rounded-xl bg-gradient-to-br ${stat.color} shadow-lg`}>
                        <Icon className="h-5 w-5 text-white" />
                      </div>
                    </div>
                    <div className="mt-3 flex items-center gap-1.5">
                      <Badge variant="secondary" className="text-xs bg-emerald-500/10 text-emerald-500 border-0">
                        <TrendingUp className="h-3 w-3 mr-1" />
                        {stat.change}
                      </Badge>
                      <span className="text-xs text-muted-foreground">vs last month</span>
                    </div>
                  </CardContent>
                  {/* Subtle gradient overlay on hover */}
                  <div className={`absolute inset-0 bg-gradient-to-br ${stat.color} opacity-0 group-hover:opacity-[0.03] transition-opacity duration-300 pointer-events-none`} />
                </Card>
              </motion.div>
            )
          })}
        </motion.div>
      )}

      {/* Quick Actions */}
      <motion.div {...fadeInUp} transition={{ delay: 0.3, duration: 0.5 }}>
        <div className="flex items-center gap-2 mb-4">
          <Zap className="h-5 w-5 text-violet-500" />
          <h2 className="text-lg font-semibold">Quick Actions</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {quickActions.map((action) => {
            const Icon = action.icon
            return (
              <Link key={action.href} href={action.href}>
                <Card className={`group cursor-pointer border-border/50 bg-gradient-to-br ${action.gradient} transition-all duration-300 hover:shadow-md`}>
                  <CardContent className="p-4 flex items-center gap-4">
                    <div className="shrink-0">
                      <Icon className={`h-8 w-8 ${action.iconColor}`} />
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="font-semibold text-sm">{action.label}</p>
                      <p className="text-xs text-muted-foreground mt-0.5 line-clamp-1">{action.description}</p>
                    </div>
                    <ArrowRight className="h-4 w-4 text-muted-foreground opacity-0 group-hover:opacity-100 group-hover:translate-x-1 transition-all" />
                  </CardContent>
                </Card>
              </Link>
            )
          })}
        </div>
      </motion.div>

      {/* Bottom Grid: Activity + Languages */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Activity Timeline - Placeholder for future implementation */}
        <motion.div className="lg:col-span-3" {...fadeInUp} transition={{ delay: 0.4, duration: 0.5 }}>
          <Card className="border-border/50 bg-card/50 backdrop-blur-sm h-full">
            <CardContent className="p-6">
              <h2 className="font-semibold mb-5">Recent Activity</h2>
              <p className="text-sm text-muted-foreground text-center py-8">
                Activity timeline coming soon...
              </p>
            </CardContent>
          </Card>
        </motion.div>

        {/* Languages Used */}
        <motion.div className="lg:col-span-2" {...fadeInUp} transition={{ delay: 0.5, duration: 0.5 }}>
          <Card className="border-border/50 bg-card/50 backdrop-blur-sm h-full">
            <CardContent className="p-6">
              <div className="flex items-center gap-2 mb-5">
                <Globe className="h-4 w-4 text-violet-500" />
                <h2 className="font-semibold">Top Languages</h2>
              </div>
              {isLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3, 4, 5].map((i) => (
                    <div key={i}>
                      <Skeleton className="h-4 w-full mb-2" />
                      <Skeleton className="h-1.5 w-full" />
                    </div>
                  ))}
                </div>
              ) : languageUsage.length > 0 ? (
                <div className="space-y-4">
                  {languageUsage.map((lang, i) => {
                    const total = languageUsage.reduce((sum, l) => sum + l.count, 0)
                    const percentage = Math.round((lang.count / total) * 100)
                    const colors = ["bg-violet-500", "bg-cyan-500", "bg-emerald-500", "bg-amber-500", "bg-rose-500"]
                    
                    return (
                      <motion.div
                        key={lang.language}
                        initial={{ opacity: 0, x: 10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: 0.6 + i * 0.08 }}
                      >
                        <div className="flex items-center justify-between mb-1.5">
                          <div className="flex items-center gap-2">
                            <Badge variant="outline" className="text-[10px] px-1.5 py-0 font-mono uppercase">
                              {lang.language}
                            </Badge>
                            <span className="text-sm">{lang.count} translations</span>
                          </div>
                          <span className="text-sm font-medium text-muted-foreground">{percentage}%</span>
                        </div>
                        <div className="h-1.5 rounded-full bg-accent/50 overflow-hidden">
                          <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${percentage}%` }}
                            transition={{ delay: 0.8 + i * 0.1, duration: 0.6, ease: "easeOut" }}
                            className={`h-full rounded-full ${colors[i % colors.length]}`}
                          />
                        </div>
                      </motion.div>
                    )
                  })}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground text-center py-8">
                  No language data yet. Start translating to see your stats!
                </p>
              )}
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </div>
  )
}
