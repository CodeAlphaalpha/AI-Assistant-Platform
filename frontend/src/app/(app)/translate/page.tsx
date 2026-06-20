"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Languages, ArrowRightLeft, Copy, Check, Volume2, Sparkles, Lightbulb, Target, Heart, ListChecks, ChevronDown, Loader2 } from "lucide-react"
import { translateApi } from "@/lib/api"

const languages = [
  { code: "en", name: "English", flag: "🇬🇧" },
  { code: "es", name: "Spanish", flag: "🇪🇸" },
  { code: "fr", name: "French", flag: "🇫🇷" },
  { code: "de", name: "German", flag: "🇩🇪" },
  { code: "hi", name: "Hindi", flag: "🇮🇳" },
  { code: "ja", name: "Japanese", flag: "🇯🇵" },
  { code: "ko", name: "Korean", flag: "🇰🇷" },
  { code: "zh", name: "Chinese", flag: "🇨🇳" },
  { code: "ar", name: "Arabic", flag: "🇸🇦" },
  { code: "pt", name: "Portuguese", flag: "🇧🇷" },
  { code: "ru", name: "Russian", flag: "🇷🇺" },
  { code: "it", name: "Italian", flag: "🇮🇹" },
]

export default function TranslatePage() {
  const [sourceText, setSourceText] = useState("")
  const [translatedText, setTranslatedText] = useState("")
  const [sourceLang, setSourceLang] = useState("en")
  const [targetLang, setTargetLang] = useState("es")
  const [isTranslating, setIsTranslating] = useState(false)
  const [copied, setCopied] = useState(false)
  const [showInsights, setShowInsights] = useState(false)
  const [insights, setInsights] = useState<{
    summary: string; intent: string; tone: string; action_items: string[]; suggested_replies: string[]
  } | null>(null)

  const swapLanguages = () => {
    setSourceLang(targetLang)
    setTargetLang(sourceLang)
    setSourceText(translatedText)
    setTranslatedText(sourceText)
  }

  const handleTranslate = async () => {
    if (!sourceText.trim()) return
    setIsTranslating(true)

    try {
      const { data } = await translateApi.quickTranslate({
        text: sourceText,
        target_language: targetLang,
        source_language: sourceLang,
        include_analysis: true,
      })

      setTranslatedText(data.translated_text)
      
      if (data.summary) {
        setInsights({
          summary: data.summary,
          intent: data.intent || "Not specified",
          tone: data.tone || "Neutral",
          action_items: data.action_items || [],
          suggested_replies: data.suggested_replies || [],
        })
        setShowInsights(true)
      }
    } catch (error) {
      console.error("Translation failed:", error)
      setTranslatedText("Translation failed. Please try again.")
    } finally {
      setIsTranslating(false)
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(translatedText)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const getLangInfo = (code: string) => languages.find(l => l.code === code) || { code, name: code, flag: "🌍" }

  return (
    <div className="p-6 md:p-8 max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">
          Quick Translate
        </h1>
        <p className="text-muted-foreground mt-1">
          Instant translation with AI-powered context analysis.
        </p>
      </motion.div>

      {/* Translation Card */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
        <Card className="border-border/50 bg-card/50 backdrop-blur-sm overflow-hidden">
          {/* Language Selector Row */}
          <div className="flex items-center justify-between px-6 py-3 border-b border-border/50 bg-accent/30">
            <button className="flex items-center gap-2 px-3 py-1.5 rounded-lg hover:bg-accent transition-colors">
              <span className="text-lg">{getLangInfo(sourceLang).flag}</span>
              <span className="text-sm font-medium">{getLangInfo(sourceLang).name}</span>
              <ChevronDown className="h-3.5 w-3.5 text-muted-foreground" />
            </button>

            <Button
              variant="ghost"
              size="icon"
              onClick={swapLanguages}
              className="rounded-full h-9 w-9 hover:bg-violet-500/10 hover:text-violet-500 transition-colors"
            >
              <ArrowRightLeft className="h-4 w-4" />
            </Button>

            <button className="flex items-center gap-2 px-3 py-1.5 rounded-lg hover:bg-accent transition-colors">
              <span className="text-lg">{getLangInfo(targetLang).flag}</span>
              <span className="text-sm font-medium">{getLangInfo(targetLang).name}</span>
              <ChevronDown className="h-3.5 w-3.5 text-muted-foreground" />
            </button>
          </div>

          <CardContent className="p-0">
            <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-border/50">
              {/* Source */}
              <div className="p-5 min-h-[200px] relative">
                <textarea
                  value={sourceText}
                  onChange={(e) => setSourceText(e.target.value)}
                  placeholder="Type or paste text here..."
                  className="w-full h-full min-h-[160px] resize-none bg-transparent text-sm leading-relaxed focus:outline-none placeholder:text-muted-foreground/50"
                />
                {sourceText && (
                  <div className="absolute bottom-4 right-4 text-xs text-muted-foreground">
                    {sourceText.length} chars
                  </div>
                )}
              </div>

              {/* Target */}
              <div className="p-5 min-h-[200px] bg-accent/10 relative">
                {isTranslating ? (
                  <div className="flex items-center justify-center h-full">
                    <div className="flex flex-col items-center gap-3">
                      <Loader2 className="h-6 w-6 text-violet-500 animate-spin" />
                      <p className="text-sm text-muted-foreground">Translating...</p>
                    </div>
                  </div>
                ) : translatedText ? (
                  <>
                    <p className="text-sm leading-relaxed">{translatedText}</p>
                    <div className="absolute bottom-4 right-4 flex gap-1.5">
                      <Button variant="ghost" size="icon" className="h-8 w-8 rounded-lg hover:text-violet-500" onClick={handleCopy}>
                        {copied ? <Check className="h-3.5 w-3.5 text-emerald-500" /> : <Copy className="h-3.5 w-3.5" />}
                      </Button>
                      <Button variant="ghost" size="icon" className="h-8 w-8 rounded-lg hover:text-violet-500">
                        <Volume2 className="h-3.5 w-3.5" />
                      </Button>
                    </div>
                  </>
                ) : (
                  <p className="text-sm text-muted-foreground/50">Translation will appear here...</p>
                )}
              </div>
            </div>
          </CardContent>

          {/* Translate Button */}
          <div className="px-6 py-4 border-t border-border/50 bg-accent/20 flex justify-end">
            <Button
              onClick={handleTranslate}
              disabled={!sourceText.trim() || isTranslating}
              className="bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-600 hover:to-indigo-700 text-white rounded-xl px-8 shadow-lg shadow-violet-500/20 gap-2"
            >
              {isTranslating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Languages className="h-4 w-4" />}
              Translate
            </Button>
          </div>
        </Card>
      </motion.div>

      {/* AI Insights */}
      {showInsights && insights && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <Card className="border-border/50 bg-gradient-to-br from-violet-500/5 to-indigo-500/5 overflow-hidden">
            <CardContent className="p-6 space-y-4">
              <div className="flex items-center gap-2 text-violet-500 font-semibold text-sm uppercase tracking-wider">
                <Sparkles className="h-4 w-4" />
                AI Insights
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="flex items-start gap-3 p-3 rounded-xl bg-background/50">
                  <Lightbulb className="h-4 w-4 text-amber-500 mt-0.5 shrink-0" />
                  <div>
                    <p className="font-semibold text-xs text-muted-foreground uppercase">Summary</p>
                    <p className="text-sm mt-1">{insights.summary}</p>
                  </div>
                </div>
                <div className="flex items-start gap-3 p-3 rounded-xl bg-background/50">
                  <Target className="h-4 w-4 text-cyan-500 mt-0.5 shrink-0" />
                  <div>
                    <p className="font-semibold text-xs text-muted-foreground uppercase">Intent</p>
                    <p className="text-sm mt-1">{insights.intent}</p>
                  </div>
                </div>
                <div className="flex items-start gap-3 p-3 rounded-xl bg-background/50">
                  <Heart className="h-4 w-4 text-rose-500 mt-0.5 shrink-0" />
                  <div>
                    <p className="font-semibold text-xs text-muted-foreground uppercase">Tone</p>
                    <Badge variant="outline" className="mt-1">{insights.tone}</Badge>
                  </div>
                </div>
              </div>

              {insights.action_items.length > 0 && (
                <div className="p-3 rounded-xl bg-background/50">
                  <div className="flex items-center gap-2 mb-2">
                    <ListChecks className="h-4 w-4 text-emerald-500" />
                    <span className="font-semibold text-xs text-muted-foreground uppercase">Action Items</span>
                  </div>
                  <div className="space-y-1.5 ml-6">
                    {insights.action_items.map((item, idx) => (
                      <div key={idx} className="flex items-center gap-2 text-sm">
                        <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                        {item}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {insights.suggested_replies.length > 0 && (
                <div>
                  <p className="font-semibold text-xs text-muted-foreground uppercase mb-2 ml-1">Suggested Replies</p>
                  <div className="flex flex-wrap gap-2">
                    {insights.suggested_replies.map((reply, idx) => (
                      <Button key={idx} variant="outline" size="sm" className="rounded-full text-xs hover:bg-violet-500/10 hover:border-violet-500/30 hover:text-violet-500">
                        {reply}
                      </Button>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </motion.div>
      )}
    </div>
  )
}
