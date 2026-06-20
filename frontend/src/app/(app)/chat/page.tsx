"use client"

import { useState, useRef, useEffect } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"
import { Skeleton } from "@/components/ui/skeleton"
import {
  Send,
  Mic,
  Volume2,
  Copy,
  Check,
  Plus,
  Search,
  MessageSquare,
  Sparkles,
  ChevronDown,
  MoreHorizontal,
  Bot,
  User,
  Lightbulb,
  Target,
  ListChecks,
  Heart,
  Languages,
} from "lucide-react"

interface Message {
  id: string
  sender: "user" | "assistant"
  original_text: string
  translated_text: string | null
  summary: string | null
  intent: string | null
  tone: string | null
  action_items: string[]
  suggested_replies: string[]
  created_at: string
}

interface Conversation {
  id: string
  title: string
  message_count: number
  target_lang: string | null
  updated_at: string
}

// ── Mock data ───────────────────────────────────────────────────

const mockConversations: Conversation[] = [
  { id: "1", title: "Spanish Business Meeting", message_count: 12, target_lang: "es", updated_at: "2 min ago" },
  { id: "2", title: "Japanese Client Follow-up", message_count: 8, target_lang: "ja", updated_at: "1 hr ago" },
  { id: "3", title: "French Contract Review", message_count: 5, target_lang: "fr", updated_at: "3 hr ago" },
  { id: "4", title: "Hindi Team Standup", message_count: 24, target_lang: "hi", updated_at: "Yesterday" },
]

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [isTyping, setIsTyping] = useState(false)
  const [copiedId, setCopiedId] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedConv, setSelectedConv] = useState("1")
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  const handleCopy = (text: string, id: string) => {
    navigator.clipboard.writeText(text)
    setCopiedId(id)
    setTimeout(() => setCopiedId(null), 2000)
  }

  const handleSend = () => {
    if (!input.trim()) return
    const userMsg: Message = {
      id: Date.now().toString(),
      sender: "user",
      original_text: input,
      translated_text: null,
      summary: null,
      intent: null,
      tone: null,
      action_items: [],
      suggested_replies: [],
      created_at: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, userMsg])
    setInput("")
    setIsTyping(true)

    setTimeout(() => {
      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: "assistant",
        original_text: input,
        translated_text: "Esta es una respuesta de traducción simulada de LinguaAI con análisis inteligente completo.",
        summary: "The user is communicating and the AI has provided a comprehensive translation with context.",
        intent: "The user wants to translate and understand the message in context.",
        tone: "Professional",
        action_items: ["Review the translated content", "Respond to the sender"],
        suggested_replies: [
          "Thank you, I'll review this shortly.",
          "Understood. Let me follow up on this.",
          "Could you provide more context about this?",
        ],
        created_at: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, assistantMsg])
      setIsTyping(false)
    }, 1500)
  }

  return (
    <div className="flex h-full">
      {/* Conversation List */}
      <div className="w-80 border-r border-border/50 bg-card/30 hidden lg:flex flex-col">
        <div className="p-4 space-y-3">
          <Button className="w-full bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-600 hover:to-indigo-700 text-white shadow-lg shadow-violet-500/20 rounded-xl gap-2">
            <Plus className="h-4 w-4" />
            New Conversation
          </Button>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search conversations..."
              className="pl-9 rounded-xl bg-background/50"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
        </div>
        <Separator className="opacity-50" />
        <ScrollArea className="flex-1">
          <div className="p-2 space-y-1">
            {mockConversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => setSelectedConv(conv.id)}
                className={`w-full text-left p-3 rounded-xl transition-all duration-200 group ${
                  selectedConv === conv.id
                    ? "bg-gradient-to-r from-violet-500/10 to-indigo-500/10 border border-violet-500/20"
                    : "hover:bg-accent/50"
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium truncate">{conv.title}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <Badge variant="outline" className="text-[10px] px-1.5 py-0 font-mono uppercase">
                        {conv.target_lang}
                      </Badge>
                      <span className="text-xs text-muted-foreground">{conv.message_count} messages</span>
                    </div>
                  </div>
                  <span className="text-[10px] text-muted-foreground shrink-0 ml-2">{conv.updated_at}</span>
                </div>
              </button>
            ))}
          </div>
        </ScrollArea>
      </div>

      {/* Chat Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Chat Header */}
        <div className="h-14 px-4 md:px-6 flex items-center justify-between border-b border-border/50 bg-card/30 backdrop-blur-sm shrink-0">
          <div className="flex items-center gap-3">
            <div className="p-1.5 rounded-lg bg-gradient-to-br from-violet-500/10 to-indigo-500/10">
              <MessageSquare className="h-4 w-4 text-violet-500" />
            </div>
            <div>
              <h2 className="text-sm font-semibold">Spanish Business Meeting</h2>
              <p className="text-xs text-muted-foreground">English → Spanish</p>
            </div>
          </div>
          <Button variant="ghost" size="icon" className="rounded-lg">
            <MoreHorizontal className="h-4 w-4" />
          </Button>
        </div>

        {/* Messages */}
        <ScrollArea className="flex-1">
          <div className="p-4 md:p-6 space-y-6 max-w-4xl mx-auto">
            {messages.length === 0 && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="flex flex-col items-center justify-center h-[50vh] text-center"
              >
                <div className="p-4 rounded-2xl bg-gradient-to-br from-violet-500/10 to-indigo-500/10 mb-4">
                  <Sparkles className="h-10 w-10 text-violet-500" />
                </div>
                <h3 className="text-xl font-semibold mb-2">Start a conversation</h3>
                <p className="text-sm text-muted-foreground max-w-md">
                  Type a message in any language. LinguaAI will translate it and provide AI-powered insights including summary, intent, tone, and suggested replies.
                </p>
              </motion.div>
            )}

            <AnimatePresence mode="popLayout">
              {messages.map((msg) => (
                <motion.div
                  key={msg.id}
                  initial={{ opacity: 0, y: 15, scale: 0.97 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.3 }}
                  className={`flex gap-3 ${msg.sender === "user" ? "justify-end" : "justify-start"}`}
                >
                  {/* Avatar */}
                  {msg.sender === "assistant" && (
                    <div className="shrink-0 mt-1">
                      <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-violet-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-violet-500/20">
                        <Bot className="h-4 w-4 text-white" />
                      </div>
                    </div>
                  )}

                  <div className={`max-w-[75%] space-y-2 ${msg.sender === "user" ? "items-end" : "items-start"} flex flex-col`}>
                    {/* Message Bubble */}
                    <div
                      className={`rounded-2xl px-4 py-3 relative group ${
                        msg.sender === "user"
                          ? "bg-gradient-to-r from-violet-500 to-indigo-600 text-white shadow-lg shadow-violet-500/20"
                          : "bg-card border border-border/50 shadow-sm"
                      }`}
                    >
                      <p className="text-sm leading-relaxed">{msg.original_text}</p>
                      {msg.translated_text && (
                        <div className={`mt-2.5 pt-2.5 border-t ${msg.sender === "user" ? "border-white/20" : "border-border/50"}`}>
                          <p className="text-xs text-muted-foreground mb-1 flex items-center gap-1">
                            <Languages className="h-3 w-3" /> Translation
                          </p>
                          <p className="text-sm font-medium leading-relaxed">{msg.translated_text}</p>
                        </div>
                      )}
                      {/* Copy button */}
                      <button
                        onClick={() => handleCopy(msg.translated_text || msg.original_text, msg.id)}
                        className={`absolute top-2 right-2 p-1 rounded-md opacity-0 group-hover:opacity-100 transition-opacity ${
                          msg.sender === "user" ? "hover:bg-white/10" : "hover:bg-accent"
                        }`}
                      >
                        {copiedId === msg.id ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
                      </button>
                    </div>

                    {/* AI Insights Card (assistant only) */}
                    {msg.sender === "assistant" && msg.summary && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: "auto" }}
                        transition={{ delay: 0.2, duration: 0.3 }}
                      >
                        <Card className="border-border/50 bg-gradient-to-br from-violet-500/5 to-indigo-500/5 shadow-sm overflow-hidden">
                          <CardContent className="p-4 space-y-3 text-xs">
                            <div className="flex items-center gap-1.5 text-violet-500 font-semibold text-[11px] uppercase tracking-wider">
                              <Sparkles className="h-3.5 w-3.5" />
                              AI Insights
                            </div>

                            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                              <div className="flex items-start gap-2">
                                <Lightbulb className="h-3.5 w-3.5 text-amber-500 mt-0.5 shrink-0" />
                                <div>
                                  <p className="font-semibold text-[11px] text-muted-foreground uppercase">Summary</p>
                                  <p className="mt-0.5">{msg.summary}</p>
                                </div>
                              </div>
                              <div className="flex items-start gap-2">
                                <Target className="h-3.5 w-3.5 text-cyan-500 mt-0.5 shrink-0" />
                                <div>
                                  <p className="font-semibold text-[11px] text-muted-foreground uppercase">Intent</p>
                                  <p className="mt-0.5">{msg.intent}</p>
                                </div>
                              </div>
                              <div className="flex items-start gap-2">
                                <Heart className="h-3.5 w-3.5 text-rose-500 mt-0.5 shrink-0" />
                                <div>
                                  <p className="font-semibold text-[11px] text-muted-foreground uppercase">Tone</p>
                                  <Badge variant="outline" className="mt-0.5 text-[10px]">{msg.tone}</Badge>
                                </div>
                              </div>
                            </div>

                            {msg.action_items.length > 0 && (
                              <div>
                                <div className="flex items-center gap-1.5 mb-1.5">
                                  <ListChecks className="h-3.5 w-3.5 text-emerald-500" />
                                  <span className="font-semibold text-[11px] text-muted-foreground uppercase">Action Items</span>
                                </div>
                                <div className="space-y-1 ml-5">
                                  {msg.action_items.map((item, idx) => (
                                    <div key={idx} className="flex items-center gap-2">
                                      <div className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                                      <span>{item}</span>
                                    </div>
                                  ))}
                                </div>
                              </div>
                            )}

                            {msg.suggested_replies.length > 0 && (
                              <div>
                                <p className="font-semibold text-[11px] text-muted-foreground uppercase mb-1.5">Suggested Replies</p>
                                <div className="flex flex-wrap gap-1.5">
                                  {msg.suggested_replies.map((reply, idx) => (
                                    <Button
                                      key={idx}
                                      variant="outline"
                                      size="sm"
                                      className="h-7 text-[11px] rounded-full hover:bg-violet-500/10 hover:border-violet-500/30 hover:text-violet-500 transition-colors"
                                      onClick={() => setInput(reply)}
                                    >
                                      {reply}
                                    </Button>
                                  ))}
                                </div>
                              </div>
                            )}

                            <div className="flex items-center gap-2 pt-1">
                              <Button variant="ghost" size="sm" className="h-7 text-[11px] gap-1 rounded-full">
                                <Volume2 className="h-3 w-3" /> Speak Translation
                              </Button>
                            </div>
                          </CardContent>
                        </Card>
                      </motion.div>
                    )}
                  </div>

                  {/* User Avatar */}
                  {msg.sender === "user" && (
                    <div className="shrink-0 mt-1">
                      <div className="w-8 h-8 rounded-xl bg-accent flex items-center justify-center">
                        <User className="h-4 w-4" />
                      </div>
                    </div>
                  )}
                </motion.div>
              ))}
            </AnimatePresence>

            {/* Typing Indicator */}
            {isTyping && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex gap-3"
              >
                <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-violet-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-violet-500/20">
                  <Bot className="h-4 w-4 text-white" />
                </div>
                <div className="bg-card border border-border/50 rounded-2xl px-4 py-3 shadow-sm">
                  <div className="flex gap-1.5">
                    <div className="w-2 h-2 rounded-full bg-violet-500 animate-bounce [animation-delay:0ms]" />
                    <div className="w-2 h-2 rounded-full bg-violet-500 animate-bounce [animation-delay:150ms]" />
                    <div className="w-2 h-2 rounded-full bg-violet-500 animate-bounce [animation-delay:300ms]" />
                  </div>
                </div>
              </motion.div>
            )}

            <div ref={scrollRef} />
          </div>
        </ScrollArea>

        {/* Input Area */}
        <div className="p-4 border-t border-border/50 bg-card/30 backdrop-blur-sm shrink-0">
          <div className="max-w-4xl mx-auto">
            <div className="flex items-end gap-2 bg-background rounded-2xl border border-border/50 p-2 focus-within:border-violet-500/50 focus-within:shadow-lg focus-within:shadow-violet-500/5 transition-all duration-300">
              <Button variant="ghost" size="icon" className="shrink-0 h-10 w-10 rounded-xl text-muted-foreground hover:text-violet-500">
                <Mic className="h-5 w-5" />
              </Button>
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Type your message in any language..."
                className="flex-1 min-h-[40px] max-h-32 resize-none bg-transparent text-sm leading-relaxed focus:outline-none py-2.5 px-1 placeholder:text-muted-foreground/60"
                rows={1}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault()
                    handleSend()
                  }
                }}
                onInput={(e) => {
                  const t = e.target as HTMLTextAreaElement
                  t.style.height = "auto"
                  t.style.height = Math.min(t.scrollHeight, 128) + "px"
                }}
              />
              <Button
                onClick={handleSend}
                disabled={!input.trim()}
                size="icon"
                className="shrink-0 h-10 w-10 rounded-xl bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-600 hover:to-indigo-700 text-white shadow-lg shadow-violet-500/20 disabled:opacity-50 disabled:shadow-none transition-all"
              >
                <Send className="h-4 w-4" />
              </Button>
            </div>
            <p className="text-[11px] text-muted-foreground/50 text-center mt-2">
              LinguaAI translates your message and provides AI-powered insights automatically.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

