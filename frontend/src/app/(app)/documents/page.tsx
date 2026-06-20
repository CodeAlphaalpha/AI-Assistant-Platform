"use client"

import { useState, useRef, useEffect } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { 
  FileText, 
  Upload, 
  Download, 
  Eye, 
  Trash2, 
  Loader2, 
  File, 
  FileType,
  CheckCircle2,
  Clock,
  AlertCircle,
} from "lucide-react"
import { documentsApi } from "@/lib/api"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"

interface Document {
  id: string
  file_name: string
  file_type: string
  file_url: string
  status: "completed" | "processing" | "pending" | "failed"
  source_lang: string | null
  target_lang: string
  original_text: string | null
  translated_text: string | null
  summary: string | null
  created_at: string
  updated_at: string
}

const fileTypeColors: Record<string, string> = {
  pdf: "bg-red-500/10 text-red-500",
  docx: "bg-blue-500/10 text-blue-500",
  txt: "bg-emerald-500/10 text-emerald-500",
  image: "bg-purple-500/10 text-purple-500",
  png: "bg-purple-500/10 text-purple-500",
  jpg: "bg-purple-500/10 text-purple-500",
  jpeg: "bg-purple-500/10 text-purple-500",
}

export default function DocumentsPage() {
  const [isDragging, setIsDragging] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [targetLang, setTargetLang] = useState("es")
  const fileInputRef = useRef<HTMLInputElement>(null)
  const queryClient = useQueryClient()

  // Fetch documents list
  const { data: documentsData, isLoading, error } = useQuery({
    queryKey: ["documents"],
    queryFn: async () => {
      const { data } = await documentsApi.list()
      return data
    },
    refetchInterval: (data) => {
      // Poll every 3 seconds if there are processing documents
      const hasProcessing = data?.some((doc: Document) => doc.status === "processing")
      return hasProcessing ? 3000 : false
    },
  })

  // Upload mutation
  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      const formData = new FormData()
      formData.append("file", file)
      formData.append("target_language", targetLang)
      
      const { data } = await documentsApi.upload(formData)
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
      setSelectedFile(null)
      if (fileInputRef.current) {
        fileInputRef.current.value = ""
      }
    },
  })

  // Delete mutation
  const deleteMutation = useMutation({
    mutationFn: async (id: string) => {
      await documentsApi.delete(id)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
    },
  })

  const handleFileSelect = (file: File) => {
    setSelectedFile(file)
  }

  const handleUpload = () => {
    if (selectedFile) {
      uploadMutation.mutate(selectedFile)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) {
      handleFileSelect(file)
    }
  }

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffMins = Math.floor(diffMs / 60000)
    const diffHours = Math.floor(diffMs / 3600000)
    const diffDays = Math.floor(diffMs / 86400000)

    if (diffMins < 60) return `${diffMins}m ago`
    if (diffHours < 24) return `${diffHours}h ago`
    if (diffDays < 7) return `${diffDays}d ago`
    return date.toLocaleDateString()
  }

  const getStatusIcon = (status: Document["status"]) => {
    switch (status) {
      case "completed":
        return <CheckCircle2 className="h-3 w-3 mr-1 text-emerald-500" />
      case "processing":
        return <Loader2 className="h-3 w-3 mr-1 animate-spin" />
      case "failed":
        return <AlertCircle2 className="h-3 w-3 mr-1 text-destructive" />
      default:
        return <Clock className="h-3 w-3 mr-1" />
    }
  }

  const documents: Document[] = documentsData || []

  return (
    <div className="p-6 md:p-8 max-w-5xl mx-auto space-y-8">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Document Translation</h1>
        <p className="text-muted-foreground mt-1">Upload documents for instant translation and AI analysis.</p>
      </motion.div>

      {/* Upload Zone */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
        <Card
          className={`border-2 border-dashed transition-all duration-300 ${
            isDragging 
              ? "border-violet-500 bg-violet-500/5" 
              : selectedFile
              ? "border-violet-500/50 bg-violet-500/5"
              : "border-border/50 bg-card/50 hover:border-violet-500/30"
          }`}
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
        >
          <CardContent className="p-10 flex flex-col items-center text-center">
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.txt,image/*"
              className="hidden"
              onChange={(e) => {
                const file = e.target.files?.[0]
                if (file) handleFileSelect(file)
              }}
            />
            
            <div className="p-4 rounded-2xl bg-gradient-to-br from-amber-500/10 to-orange-500/10 mb-4">
              <FileText className="h-8 w-8 text-amber-500" />
            </div>
            
            <h3 className="text-lg font-semibold mb-1">Upload Document</h3>
            <p className="text-sm text-muted-foreground mb-4">
              Supports PDF, DOCX, TXT, and image files up to 50 MB
            </p>
            
            {selectedFile ? (
              <div className="space-y-4 w-full max-w-sm">
                <Badge variant="outline" className="text-sm px-4 py-2">
                  {selectedFile.name} ({(selectedFile.size / 1024 / 1024).toFixed(2)} MB)
                </Badge>
                
                <div className="flex gap-2">
                  <Button
                    onClick={handleUpload}
                    disabled={uploadMutation.isPending}
                    className="flex-1 bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-600 hover:to-indigo-700 text-white rounded-xl shadow-lg shadow-violet-500/20"
                  >
                    {uploadMutation.isPending ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        Uploading...
                      </>
                    ) : (
                      <>
                        <Upload className="h-4 w-4 mr-2" />
                        Upload & Translate
                      </>
                    )}
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => {
                      setSelectedFile(null)
                      if (fileInputRef.current) fileInputRef.current.value = ""
                    }}
                    disabled={uploadMutation.isPending}
                  >
                    Cancel
                  </Button>
                </div>
              </div>
            ) : (
              <Button
                onClick={() => fileInputRef.current?.click()}
                className="bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-600 hover:to-indigo-700 text-white rounded-xl shadow-lg shadow-violet-500/20 gap-2"
              >
                <Upload className="h-4 w-4" /> Choose File
              </Button>
            )}
          </CardContent>
        </Card>
      </motion.div>

      {/* Documents List */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
        <h2 className="text-lg font-semibold mb-4">Your Documents</h2>
        
        {isLoading ? (
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <Card key={i} className="border-border/50 bg-card/50">
                <CardContent className="p-4">
                  <Skeleton className="h-16 w-full" />
                </CardContent>
              </Card>
            ))}
          </div>
        ) : error ? (
          <Card className="border-border/50 bg-card/50">
            <CardContent className="p-8 text-center">
              <AlertCircle className="h-8 w-8 text-destructive mx-auto mb-2" />
              <p className="text-sm text-muted-foreground">Failed to load documents</p>
            </CardContent>
          </Card>
        ) : documents.length === 0 ? (
          <Card className="border-border/50 bg-card/50">
            <CardContent className="p-8 text-center">
              <FileText className="h-8 w-8 text-muted-foreground mx-auto mb-2" />
              <p className="text-sm text-muted-foreground">No documents yet. Upload your first document to get started!</p>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-3">
            <AnimatePresence>
              {documents.map((doc, i) => (
                <motion.div
                  key={doc.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, x: -100 }}
                  transition={{ delay: i * 0.05 }}
                >
                  <Card className="border-border/50 bg-card/50 hover:shadow-md transition-all group">
                    <CardContent className="p-4 flex items-center gap-4">
                      <div className={`p-2.5 rounded-xl ${fileTypeColors[doc.file_type] || "bg-accent"}`}>
                        <FileType className="h-5 w-5" />
                      </div>
                      
                      <div className="flex-1 min-w-0">
                        <p className="font-semibold text-sm truncate">{doc.file_name}</p>
                        <div className="flex items-center gap-2 mt-1">
                          <Badge variant="outline" className="text-[10px] uppercase font-mono">
                            {doc.file_type}
                          </Badge>
                          {doc.target_lang && (
                            <span className="text-xs text-muted-foreground">
                              → {doc.target_lang.toUpperCase()}
                            </span>
                          )}
                          <span className="text-xs text-muted-foreground">{formatDate(doc.created_at)}</span>
                        </div>
                      </div>
                      
                      <Badge 
                        variant="outline" 
                        className={`text-xs ${
                          doc.status === "completed" 
                            ? "bg-emerald-500/10 text-emerald-500 border-emerald-500/20" 
                            : doc.status === "failed"
                            ? "bg-destructive/10 text-destructive border-destructive/20"
                            : "bg-amber-500/10 text-amber-500 border-amber-500/20"
                        }`}
                      >
                        {getStatusIcon(doc.status)}
                        {doc.status.charAt(0).toUpperCase() + doc.status.slice(1)}
                      </Badge>
                      
                      <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        {doc.status === "completed" && doc.translated_text && (
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="h-8 w-8 rounded-lg"
                            title="View translation"
                          >
                            <Eye className="h-4 w-4" />
                          </Button>
                        )}
                        <Button 
                          variant="ghost" 
                          size="icon" 
                          className="h-8 w-8 rounded-lg text-destructive hover:text-destructive"
                          onClick={() => deleteMutation.mutate(doc.id)}
                          disabled={deleteMutation.isPending}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        )}
      </motion.div>
    </div>
  )
}
