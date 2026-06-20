"use client"

import { useState, useRef } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { 
  Image, 
  Upload, 
  Camera, 
  Languages, 
  Lightbulb, 
  Loader2, 
  Copy, 
  Check,
  AlertCircle,
  FileText,
} from "lucide-react"
import { documentsApi, translateApi } from "@/lib/api"

export default function OCRPage() {
  const [imagePreview, setImagePreview] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [result, setResult] = useState<{ 
    text: string
    translation: string
    summary: string | null
    target_lang: string
  } | null>(null)
  const [copied, setCopied] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [targetLang, setTargetLang] = useState("es")
  const fileRef = useRef<HTMLInputElement>(null)

  const handleFile = async (file: File) => {
    if (!file.type.startsWith('image/')) {
      setError("Please upload a valid image file")
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      setImagePreview(e.target?.result as string)
    }
    reader.readAsDataURL(file)

    setIsProcessing(true)
    setResult(null)
    setError(null)

    try {
      // Upload image to documents API for OCR + translation
      const formData = new FormData()
      formData.append("file", file)
      formData.append("target_language", targetLang)

      const { data } = await documentsApi.upload(formData)

      // Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const { data: docData } = await documentsApi.get(data.id)
          
          if (docData.status === "completed") {
            clearInterval(pollInterval)
            setResult({
              text: docData.original_text || "No text extracted",
              translation: docData.translated_text || "",
              summary: docData.summary,
              target_lang: docData.target_lang,
            })
            setIsProcessing(false)
          } else if (docData.status === "failed") {
            clearInterval(pollInterval)
            setError("OCR processing failed. Please try again.")
            setIsProcessing(false)
          }
        } catch (err) {
          clearInterval(pollInterval)
          setError("Failed to check OCR status")
          setIsProcessing(false)
        }
      }, 2000)

      // Timeout after 60 seconds
      setTimeout(() => {
        clearInterval(pollInterval)
        if (isProcessing) {
          setError("OCR processing timed out. Please try again with a smaller image.")
          setIsProcessing(false)
        }
      }, 60000)

    } catch (error: any) {
      console.error("OCR failed:", error)
      setError(error.response?.data?.detail || "Failed to process image")
      setIsProcessing(false)
    }
  }

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="p-6 md:p-8 max-w-5xl mx-auto space-y-8">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">OCR Scanner</h1>
        <p className="text-muted-foreground mt-1">Extract text from images and translate instantly.</p>
      </motion.div>

      {/* Language Selector */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
        <Card className="border-border/50 bg-card/50">
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <Languages className="h-4 w-4 text-violet-500" />
              <span className="text-sm font-medium">Translate to:</span>
              <select
                value={targetLang}
                onChange={(e) => setTargetLang(e.target.value)}
                className="px-3 py-1.5 rounded-lg border border-input bg-background text-sm focus:outline-none focus:ring-2 focus:ring-violet-500/50"
              >
                <option value="en">English</option>
                <option value="es">Spanish</option>
                <option value="fr">French</option>
                <option value="de">German</option>
                <option value="hi">Hindi</option>
                <option value="ja">Japanese</option>
                <option value="ko">Korean</option>
                <option value="zh">Chinese</option>
              </select>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Upload Zone */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
        <input
          ref={fileRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
        />
        <Card 
          className="border-2 border-dashed border-border/50 bg-card/50 hover:border-fuchsia-500/30 hover:bg-fuchsia-500/5 transition-all cursor-pointer"
          onClick={() => fileRef.current?.click()}
        >
          <CardContent className="p-10 flex flex-col items-center text-center">
            <div className="p-4 rounded-2xl bg-gradient-to-br from-fuchsia-500/10 to-purple-500/10 mb-4">
              <Camera className="h-8 w-8 text-fuchsia-500" />
            </div>
            <h3 className="text-lg font-semibold mb-1">Upload Image</h3>
            <p className="text-sm text-muted-foreground mb-4">
              Take a photo or upload an image of text — menus, signs, documents, receipts
            </p>
            <div className="flex gap-3">
              <Button className="bg-gradient-to-r from-violet-500 to-indigo-600 text-white rounded-xl shadow-lg shadow-violet-500/20 gap-2">
                <Upload className="h-4 w-4" /> Upload Image
              </Button>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Error State */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
          >
            <Card className="border-destructive/50 bg-destructive/5">
              <CardContent className="p-4 flex items-center gap-3">
                <AlertCircle className="h-5 w-5 text-destructive shrink-0" />
                <p className="text-sm text-destructive">{error}</p>
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Processing / Results */}
      {(imagePreview || isProcessing || result) && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Image Preview */}
          {imagePreview && (
            <Card className="border-border/50 bg-card/50 overflow-hidden">
              <CardContent className="p-0">
                <div className="aspect-video bg-accent/30 flex items-center justify-center relative overflow-hidden">
                  {isProcessing && (
                    <div className="absolute inset-0 bg-background/80 backdrop-blur-sm flex flex-col items-center justify-center z-10">
                      <Loader2 className="h-8 w-8 text-violet-500 animate-spin mb-3" />
                      <p className="text-sm text-muted-foreground">Extracting text...</p>
                    </div>
                  )}
                  <img 
                    src={imagePreview} 
                    alt="Uploaded image" 
                    className="w-full h-full object-contain"
                  />
                </div>
              </CardContent>
            </Card>
          )}

          {/* Extracted Text & Translation */}
          {result && (
            <div className="space-y-4">
              <Card className="border-border/50 bg-card/50">
                <CardContent className="p-5">
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <FileText className="h-4 w-4 text-fuchsia-500" />
                      <span className="text-xs font-semibold uppercase text-muted-foreground">Extracted Text</span>
                    </div>
                    <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => handleCopy(result.text)}>
                      {copied ? <Check className="h-3.5 w-3.5 text-emerald-500" /> : <Copy className="h-3.5 w-3.5" />}
                    </Button>
                  </div>
                  <pre className="text-sm whitespace-pre-wrap leading-relaxed font-sans max-h-64 overflow-y-auto">
                    {result.text}
                  </pre>
                </CardContent>
              </Card>

              {result.translation && (
                <Card className="border-border/50 bg-gradient-to-br from-violet-500/5 to-indigo-500/5">
                  <CardContent className="p-5">
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center gap-2">
                        <Languages className="h-4 w-4 text-violet-500" />
                        <span className="text-xs font-semibold uppercase text-muted-foreground">
                          Translation ({result.target_lang.toUpperCase()})
                        </span>
                      </div>
                      <Button variant="ghost" size="icon" className="h-7 w-7" onClick={() => handleCopy(result.translation)}>
                        {copied ? <Check className="h-3.5 w-3.5 text-emerald-500" /> : <Copy className="h-3.5 w-3.5" />}
                      </Button>
                    </div>
                    <pre className="text-sm whitespace-pre-wrap leading-relaxed font-sans font-medium max-h-64 overflow-y-auto">
                      {result.translation}
                    </pre>
                  </CardContent>
                </Card>
              )}

              {result.summary && (
                <Card className="border-border/50 bg-gradient-to-br from-amber-500/5 to-orange-500/5">
                  <CardContent className="p-5">
                    <div className="flex items-center gap-2 mb-3">
                      <Lightbulb className="h-4 w-4 text-amber-500" />
                      <span className="text-xs font-semibold uppercase text-muted-foreground">AI Summary</span>
                    </div>
                    <p className="text-sm leading-relaxed">{result.summary}</p>
                  </CardContent>
                </Card>
              )}
            </div>
          )}
        </motion.div>
      )}
    </div>
  )
}
