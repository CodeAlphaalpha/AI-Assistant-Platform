"use client"

import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { 
  Mic, 
  MicOff, 
  Volume2, 
  Languages, 
  Radio, 
  Sparkles, 
  Loader2,
  Upload,
  Download,
  Copy,
  Check,
  Play,
  Pause,
  ChevronDown,
} from "lucide-react"
import { useVoiceRecorder } from "@/hooks/useVoiceRecorder"
import { useWebSocket } from "@/hooks/useWebSocket"
import { voiceApi } from "@/lib/api"
import { Skeleton } from "@/components/ui/skeleton"

const languages = [
  { code: "en-US", name: "English (US)", flag: "🇺🇸" },
  { code: "es-ES", name: "Spanish", flag: "🇪🇸" },
  { code: "fr-FR", name: "French", flag: "🇫🇷" },
  { code: "de-DE", name: "German", flag: "🇩🇪" },
  { code: "hi-IN", name: "Hindi", flag: "🇮🇳" },
  { code: "ja-JP", name: "Japanese", flag: "🇯🇵" },
  { code: "ko-KR", name: "Korean", flag: "🇰🇷" },
  { code: "zh-CN", name: "Chinese", flag: "🇨🇳" },
]

export default function VoicePage() {
  const [activeTab, setActiveTab] = useState<"record" | "upload" | "realtime">("record")
  const [sourceLang, setSourceLang] = useState("en-US")
  const [targetLang, setTargetLang] = useState("es-ES")
  
  // Recorder state
  const [transcript, setTranscript] = useState("")
  const [translation, setTranslation] = useState("")
  const [isProcessing, setIsProcessing] = useState(false)
  const [copied, setCopied] = useState(false)
  const [translatedAudioUrl, setTranslatedAudioUrl] = useState<string | null>(null)
  const [isPlayingAudio, setIsPlayingAudio] = useState(false)

  // File upload state
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  
  // Real-time state
  const [realtimeText, setRealtimeText] = useState("")
  const [realtimeTranslation, setRealtimeTranslation] = useState("")
  
  const { 
    isRecording, 
    isPaused, 
    duration, 
    audioLevel, 
    startRecording, 
    stopRecording,
    pauseRecording,
    resumeRecording,
  } = useVoiceRecorder({
    onRecordingComplete: handleRecordingComplete,
  })

  // WebSocket for real-time translation
  const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/api/v1"
  const { isConnected, isConnecting, connect, disconnect, send } = useWebSocket({
    url: `${wsUrl}/ws/interpreter?source_lang=${sourceLang.split('-')[0]}&target_lang=${targetLang.split('-')[0]}`,
    onMessage: (data) => {
      if (data.type === "interpreted") {
        setRealtimeTranslation(data.translated_text)
      } else if (data.type === "interpreter_ready") {
        console.log("Interpreter ready:", data)
      }
    },
  })

  async function handleRecordingComplete(blob: Blob) {
    setIsProcessing(true)
    setTranscript("")
    setTranslation("")
    setTranslatedAudioUrl(null)

    try {
      const formData = new FormData()
      formData.append("file", blob, "recording.webm")
      formData.append("source_language", sourceLang)
      formData.append("target_language", targetLang)

      const { data } = await voiceApi.translateSpeech(formData)
      
      setTranscript(data.original_text)
      setTranslation(data.translated_text)
      setTranslatedAudioUrl(data.translated_audio_url)
    } catch (error: any) {
      console.error("Voice translation failed:", error)
      setTranscript("Error processing audio. Please try again.")
    } finally {
      setIsProcessing(false)
    }
  }

  async function handleFileUpload(file: File) {
    setUploadedFile(file)
    setIsProcessing(true)
    setTranscript("")
    setTranslation("")
    setTranslatedAudioUrl(null)

    try {
      const formData = new FormData()
      formData.append("file", file)
      formData.append("source_language", sourceLang)
      formData.append("target_language", targetLang)

      const { data } = await voiceApi.translateSpeech(formData)
      
      setTranscript(data.original_text)
      setTranslation(data.translated_text)
      setTranslatedAudioUrl(data.translated_audio_url)
    } catch (error) {
      console.error("File upload failed:", error)
      setTranscript("Error processing file. Please try again.")
    } finally {
      setIsProcessing(false)
    }
  }

  function handleRealtimeSend() {
    if (!realtimeText.trim() || !isConnected) return
    
    send({
      action: "speak",
      text: realtimeText,
      auto_detect: false,
    })
  }

  function toggleInterpreter() {
    if (isConnected) {
      disconnect()
    } else {
      connect()
    }
  }

  const swapLanguages = () => {
    setSourceLang(targetLang)
    setTargetLang(sourceLang)
  }

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getLangInfo = (code: string) => 
    languages.find(l => l.code === code) || { code, name: code, flag: "🌍" }

  return (
    <div className="p-6 md:p-8 max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Voice Mode</h1>
        <p className="text-muted-foreground mt-1">
          Speak naturally and get instant translations with AI-powered voice technology.
        </p>
      </motion.div>

      {/* Tabs */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
        <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as any)} className="w-full">
          <TabsList className="grid w-full grid-cols-3 max-w-md mx-auto">
            <TabsTrigger value="record">Record</TabsTrigger>
            <TabsTrigger value="upload">Upload</TabsTrigger>
            <TabsTrigger value="realtime">Real-Time</TabsTrigger>
          </TabsList>

          {/* Language Selector */}
          <div className="flex items-center justify-center gap-4 mt-6 mb-6">
            <button className="flex items-center gap-2 px-3 py-1.5 rounded-lg hover:bg-accent transition-colors">
              <span className="text-lg">{getLangInfo(sourceLang).flag}</span>
              <span className="text-sm font-medium">{getLangInfo(sourceLang).name}</span>
              <ChevronDown className="h-3.5 w-3.5 text-muted-foreground" />
            </button>

            <Button
              variant="ghost"
              size="icon"
              onClick={swapLanguages}
              className="rounded-full h-9 w-9 hover:bg-violet-500/10 hover:text-violet-500"
            >
              <Languages className="h-4 w-4" />
            </Button>

            <button className="flex items-center gap-2 px-3 py-1.5 rounded-lg hover:bg-accent transition-colors">
              <span className="text-lg">{getLangInfo(targetLang).flag}</span>
              <span className="text-sm font-medium">{getLangInfo(targetLang).name}</span>
              <ChevronDown className="h-3.5 w-3.5 text-muted-foreground" />
            </button>
          </div>

          {/* Record Tab */}
          <TabsContent value="record" className="space-y-6">
            <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
              <CardContent className="p-8 flex flex-col items-center">
                {/* Audio Level Visualizer */}
                {isRecording && (
                  <div className="w-full max-w-sm mb-6">
                    <div className="h-2 bg-accent rounded-full overflow-hidden">
                      <motion.div
                        className="h-full bg-gradient-to-r from-violet-500 to-indigo-600"
                        style={{ width: `${audioLevel * 100}%` }}
                        transition={{ duration: 0.1 }}
                      />
                    </div>
                  </div>
                )}

                {/* Mic Button */}
                <motion.button
                  onClick={isRecording ? stopRecording : startRecording}
                  whileTap={{ scale: 0.95 }}
                  className="relative"
                >
                  {isRecording && (
                    <>
                      <motion.div
                        className="absolute inset-0 rounded-full bg-violet-500/20"
                        animate={{ scale: [1, 1.5, 1], opacity: [0.5, 0, 0.5] }}
                        transition={{ duration: 2, repeat: Infinity }}
                      />
                      <motion.div
                        className="absolute inset-0 rounded-full bg-violet-500/10"
                        animate={{ scale: [1, 2, 1], opacity: [0.3, 0, 0.3] }}
                        transition={{ duration: 2, repeat: Infinity, delay: 0.5 }}
                      />
                    </>
                  )}
                  <div className={`relative z-10 w-28 h-28 rounded-full flex items-center justify-center transition-all duration-300 shadow-2xl ${
                    isRecording
                      ? "bg-gradient-to-br from-red-500 to-rose-600 shadow-red-500/30"
                      : "bg-gradient-to-br from-violet-500 to-indigo-600 shadow-violet-500/30 hover:shadow-violet-500/40"
                  }`}>
                    {isRecording ? (
                      <MicOff className="h-10 w-10 text-white" />
                    ) : (
                      <Mic className="h-10 w-10 text-white" />
                    )}
                  </div>
                </motion.button>

                <p className="mt-6 text-sm text-muted-foreground">
                  {isRecording ? `Recording... ${formatDuration(duration)}` : "Click to start speaking"}
                </p>

                {isRecording && (
                  <div className="mt-4 flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={isPaused ? resumeRecording : pauseRecording}
                    >
                      {isPaused ? <Play className="h-4 w-4 mr-2" /> : <Pause className="h-4 w-4 mr-2" />}
                      {isPaused ? "Resume" : "Pause"}
                    </Button>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Upload Tab */}
          <TabsContent value="upload" className="space-y-6">
            <Card className="border-2 border-dashed border-border/50 bg-card/50 hover:border-violet-500/30 hover:bg-violet-500/5 transition-all cursor-pointer">
              <CardContent className="p-10 flex flex-col items-center text-center">
                <input
                  type="file"
                  accept="audio/*"
                  className="hidden"
                  id="audio-upload"
                  onChange={(e) => {
                    const file = e.target.files?.[0]
                    if (file) handleFileUpload(file)
                  }}
                />
                <label htmlFor="audio-upload" className="cursor-pointer w-full flex flex-col items-center">
                  <div className="p-4 rounded-2xl bg-gradient-to-br from-emerald-500/10 to-teal-500/10 mb-4">
                    <Upload className="h-8 w-8 text-emerald-500" />
                  </div>
                  <h3 className="text-lg font-semibold mb-1">Upload Audio File</h3>
                  <p className="text-sm text-muted-foreground mb-4">
                    Supports MP3, WAV, M4A, OGG up to 50MB
                  </p>
                  {uploadedFile && (
                    <Badge variant="outline" className="mb-4">
                      {uploadedFile.name}
                    </Badge>
                  )}
                  <Button className="bg-gradient-to-r from-violet-500 to-indigo-600 text-white rounded-xl shadow-lg shadow-violet-500/20 gap-2">
                    <Upload className="h-4 w-4" /> Choose File
                  </Button>
                </label>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Real-Time Tab */}
          <TabsContent value="realtime" className="space-y-6">
            <Card className="border-border/50 bg-card/50">
              <CardContent className="p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Radio className="h-5 w-5 text-violet-500" />
                    <h3 className="font-semibold">AI Interpreter Mode</h3>
                  </div>
                  <Button
                    onClick={toggleInterpreter}
                    variant={isConnected ? "default" : "outline"}
                    className={`rounded-full gap-2 ${isConnected ? "bg-gradient-to-r from-violet-500 to-indigo-600 text-white" : ""}`}
                    disabled={isConnecting}
                  >
                    {isConnecting ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Radio className="h-4 w-4" />
                    )}
                    {isConnected ? "Connected" : isConnecting ? "Connecting..." : "Connect"}
                    {isConnected && <Badge className="bg-white/20 text-white text-[10px] ml-1">LIVE</Badge>}
                  </Button>
                </div>

                <div className="space-y-4">
                  <div>
                    <textarea
                      value={realtimeText}
                      onChange={(e) => setRealtimeText(e.target.value)}
                      placeholder="Type or speak to translate in real-time..."
                      className="w-full h-24 resize-none bg-accent/50 rounded-xl p-4 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500/50"
                      disabled={!isConnected}
                    />
                  </div>
                  <Button
                    onClick={handleRealtimeSend}
                    disabled={!isConnected || !realtimeText.trim()}
                    className="w-full bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-600 hover:to-indigo-700 text-white rounded-xl"
                  >
                    <Languages className="h-4 w-4 mr-2" />
                    Translate
                  </Button>

                  {realtimeTranslation && (
                    <div className="p-4 bg-gradient-to-br from-violet-500/5 to-indigo-500/5 rounded-xl">
                      <div className="flex items-center gap-2 mb-2">
                        <Sparkles className="h-4 w-4 text-violet-500" />
                        <span className="text-xs font-semibold uppercase text-muted-foreground">Real-Time Translation</span>
                      </div>
                      <p className="text-sm font-medium">{realtimeTranslation}</p>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </motion.div>

      {/* Processing State */}
      <AnimatePresence>
        {isProcessing && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
          >
            <Card className="border-border/50 bg-card/50">
              <CardContent className="p-8 flex flex-col items-center">
                <Loader2 className="h-8 w-8 text-violet-500 animate-spin mb-4" />
                <p className="text-sm text-muted-foreground">Processing your audio...</p>
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Results */}
      <AnimatePresence>
        {(transcript || translation) && !isProcessing && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="grid grid-cols-1 md:grid-cols-2 gap-4"
          >
            <Card className="border-border/50 bg-card/50">
              <CardContent className="p-5">
                <div className="flex items-center gap-2 mb-3">
                  <Mic className="h-4 w-4 text-muted-foreground" />
                  <span className="text-xs font-semibold uppercase text-muted-foreground">Original Speech</span>
                </div>
                <p className="text-sm leading-relaxed">{transcript}</p>
              </CardContent>
            </Card>

            <Card className="border-border/50 bg-gradient-to-br from-violet-500/5 to-indigo-500/5">
              <CardContent className="p-5">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <Languages className="h-4 w-4 text-violet-500" />
                    <span className="text-xs font-semibold uppercase text-muted-foreground">Translation</span>
                  </div>
                  <div className="flex gap-1">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-7 w-7 rounded-lg hover:text-violet-500"
                      onClick={() => handleCopy(translation)}
                    >
                      {copied ? <Check className="h-3.5 w-3.5 text-emerald-500" /> : <Copy className="h-3.5 w-3.5" />}
                    </Button>
                    {translatedAudioUrl && (
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-7 w-7 rounded-lg hover:text-violet-500"
                        onClick={() => {
                          const audio = new Audio(translatedAudioUrl)
                          audio.play()
                        }}
                      >
                        <Volume2 className="h-3.5 w-3.5" />
                      </Button>
                    )}
                  </div>
                </div>
                <p className="text-sm leading-relaxed font-medium">{translation}</p>
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
