"use client"

import { useState, useRef } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import {
  Video,
  Upload,
  Clock,
  FileText,
  ListChecks,
  Mail,
  Loader2,
  Trash2,
  Eye,
  CheckCircle2,
  AlertCircle,
  ChevronDown,
  ChevronUp,
} from "lucide-react"
import { meetingsApi } from "@/lib/api"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"

interface Meeting {
  id: string
  title: string | null
  file_name: string
  file_url: string
  status: "completed" | "processing" | "pending" | "failed"
  source_lang: string | null
  target_lang: string
  transcript: string | null
  translated_transcript: string | null
  summary: string | null
  action_items: string[]
  key_decisions: string[]
  follow_up_email: string | null
  created_at: string
  updated_at: string
}

export default function MeetingsPage() {
  const [isDragging, setIsDragging] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [targetLang, setTargetLang] = useState("en")
  const [expandedMeeting, setExpandedMeeting] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const queryClient = useQueryClient()

  // Fetch meetings list
  const { data: meetingsData, isLoading, error } = useQuery({
    queryKey: ["meetings"],
    queryFn: async () => {
      const { data } = await meetingsApi.list()
      return data
    },
    refetchInterval: (data) => {
      // Poll every 3 seconds if there are processing meetings
      const hasProcessing = data?.some((meeting: Meeting) => meeting.status === "processing")
      return hasProcessing ? 3000 : false
    },
  })

  // Upload mutation
  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      const formData = new FormData()
      formData.append("file", file)
      formData.append("target_language", targetLang)
      
      const { data } = await meetingsApi.upload(formData)
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["meetings"] })
      setSelectedFile(null)
      if (fileInputRef.current) {
        fileInputRef.current.value = ""
      }
    },
  })

  // Delete mutation
  const deleteMutation = useMutation({
    mutationFn: async (id: string) => {
      await meetingsApi.delete(id)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["meetings"] })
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

  const getStatusIcon = (status: Meeting["status"]) => {
    switch (status) {
      case "completed":
        return <CheckCircle2 className="h-3 w-3 mr-1 text-emerald-500" />
      case "processing":
        return <Loader2 className="h-3 w-3 mr-1 animate-spin" />
      case "failed":
        return <AlertCircle className="h-3 w-3 mr-1 text-destructive" />
      default:
        return <Clock className="h-3 w-3 mr-1" />
    }
  }

  const statusColors = {
    completed: "bg-emerald-500/10 text-emerald-500 border-emerald-500/20",
    processing: "bg-amber-500/10 text-amber-500 border-amber-500/20",
    pending: "bg-muted text-muted-foreground",
    failed: "bg-destructive/10 text-destructive border-destructive/20",
  }

  const meetings: Meeting[] = meetingsData || []

  return (
    <div className="p-6 md:p-8 max-w-5xl mx-auto space-y-8">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Meeting Assistant</h1>
        <p className="text-muted-foreground mt-1">Upload meeting recordings for AI-powered transcription and analysis.</p>
      </motion.div>

      {/* Upload Zone */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
        <Card
          className={`border-2 border-dashed transition-all duration-300 cursor-pointer ${
            isDragging
              ? "border-violet-500 bg-violet-500/5 shadow-lg shadow-violet-500/10"
              : selectedFile
              ? "border-violet-500/50 bg-violet-500/5"
              : "border-border/50 bg-card/50 hover:border-violet-500/30 hover:bg-violet-500/5"
          }`}
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
        >
          <CardContent className="p-10 flex flex-col items-center text-center">
            <input
              ref={fileInputRef}
              type="file"
              accept="audio/*,video/*,.mp3,.wav,.m4a,.mp4,.webm"
              className="hidden"
              onChange={(e) => {
                const file = e.target.files?.[0]
                if (file) handleFileSelect(file)
              }}
            />
            
            <div className="p-4 rounded-2xl bg-gradient-to-br from-violet-500/10 to-indigo-500/10 mb-4">
              <Upload className="h-8 w-8 text-violet-500" />
            </div>
            
            <h3 className="text-lg font-semibold mb-1">Upload Meeting Recording</h3>
            <p className="text-sm text-muted-foreground mb-4 max-w-md">
              Drag and drop audio or video files here, or click to browse. Supports MP3, WAV, MP4, and WebM.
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
                        Upload & Process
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
              <div className="space-y-3">
                <Button
                  onClick={() => fileInputRef.current?.click()}
                  className="bg-gradient-to-r from-violet-500 to-indigo-600 hover:from-violet-600 hover:to-indigo-700 text-white rounded-xl shadow-lg shadow-violet-500/20 gap-2"
                >
                  <Upload className="h-4 w-4" />
                  Choose File
                </Button>
                <p className="text-xs text-muted-foreground">Max file size: 50 MB</p>
              </div>
            )}
          </CardContent>
        </Card>
      </motion.div>

      {/* Meetings List */}
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
        <h2 className="text-lg font-semibold mb-4">Your Meetings</h2>
        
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
              <p className="text-sm text-muted-foreground">Failed to load meetings</p>
            </CardContent>
          </Card>
        ) : meetings.length === 0 ? (
          <Card className="border-border/50 bg-card/50">
            <CardContent className="p-8 text-center">
              <Video className="h-8 w-8 text-muted-foreground mx-auto mb-2" />
              <p className="text-sm text-muted-foreground">No meetings yet. Upload your first recording to get started!</p>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-3">
            <AnimatePresence>
              {meetings.map((meeting, i) => (
                <motion.div
                  key={meeting.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, x: -100 }}
                  transition={{ delay: i * 0.05 }}
                >
                  <Card className="border-border/50 bg-card/50 hover:shadow-md hover:shadow-violet-500/5 transition-all duration-200 overflow-hidden">
                    <CardContent className="p-4">
                      {/* Meeting Header */}
                      <div className="flex items-center gap-4 group">
                        <div className="p-2.5 rounded-xl bg-accent/50">
                          <Video className="h-5 w-5 text-muted-foreground" />
                        </div>
                        
                        <div className="flex-1 min-w-0">
                          <p className="font-semibold text-sm">{meeting.title || meeting.file_name}</p>
                          <div className="flex items-center gap-3 mt-1">
                            <span className="text-xs text-muted-foreground">{formatDate(meeting.created_at)}</span>
                          </div>
                        </div>
                        
                        <Badge variant="outline" className={`text-xs ${statusColors[meeting.status]}`}>
                          {getStatusIcon(meeting.status)}
                          {meeting.status.charAt(0).toUpperCase() + meeting.status.slice(1)}
                        </Badge>
                        
                        <div className="flex gap-1">
                          {meeting.status === "completed" && (
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-8 w-8 rounded-lg"
                              onClick={() => setExpandedMeeting(expandedMeeting === meeting.id ? null : meeting.id)}
                            >
                              {expandedMeeting === meeting.id ? (
                                <ChevronUp className="h-4 w-4" />
                              ) : (
                                <ChevronDown className="h-4 w-4" />
                              )}
                            </Button>
                          )}
                          <Button 
                            variant="ghost" 
                            size="icon" 
                            className="h-8 w-8 rounded-lg text-destructive hover:text-destructive opacity-0 group-hover:opacity-100 transition-opacity"
                            onClick={() => deleteMutation.mutate(meeting.id)}
                            disabled={deleteMutation.isPending}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>

                      {/* Expanded Details */}
                      <AnimatePresence>
                        {expandedMeeting === meeting.id && meeting.status === "completed" && (
                          <motion.div
                            initial={{ height: 0, opacity: 0 }}
                            animate={{ height: "auto", opacity: 1 }}
                            exit={{ height: 0, opacity: 0 }}
                            transition={{ duration: 0.3 }}
                            className="mt-6 pt-6 border-t border-border/50"
                          >
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                              <div className="space-y-4">
                                {meeting.summary && (
                                  <div>
                                    <h3 className="text-xs font-semibold uppercase text-muted-foreground mb-2">
                                      Meeting Summary
                                    </h3>
                                    <p className="text-sm leading-relaxed">{meeting.summary}</p>
                                  </div>
                                )}
                                
                                {meeting.action_items && meeting.action_items.length > 0 && (
                                  <div>
                                    <h3 className="text-xs font-semibold uppercase text-muted-foreground mb-2 flex items-center gap-1.5">
                                      <ListChecks className="h-3.5 w-3.5 text-emerald-500" />
                                      Action Items
                                    </h3>
                                    <div className="space-y-2">
                                      {meeting.action_items.map((item, idx) => (
                                        <div key={idx} className="flex items-center gap-2 text-sm">
                                          <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 shrink-0" />
                                          {item}
                                        </div>
                                      ))}
                                    </div>
                                  </div>
                                )}
                              </div>
                              
                              <div className="space-y-4">
                                {meeting.key_decisions && meeting.key_decisions.length > 0 && (
                                  <div>
                                    <h3 className="text-xs font-semibold uppercase text-muted-foreground mb-2">
                                      Key Decisions
                                    </h3>
                                    <div className="space-y-2">
                                      {meeting.key_decisions.map((item, idx) => (
                                        <div key={idx} className="flex items-center gap-2 text-sm">
                                          <div className="w-1.5 h-1.5 rounded-full bg-violet-500 shrink-0" />
                                          {item}
                                        </div>
                                      ))}
                                    </div>
                                  </div>
                                )}
                                
                                {meeting.follow_up_email && (
                                  <div>
                                    <h3 className="text-xs font-semibold uppercase text-muted-foreground mb-2 flex items-center gap-1.5">
                                      <Mail className="h-3.5 w-3.5 text-cyan-500" />
                                      Follow-Up Email
                                    </h3>
                                    <Card className="bg-accent/30 border-border/50">
                                      <CardContent className="p-3 text-xs leading-relaxed">
                                        <p className="whitespace-pre-wrap">{meeting.follow_up_email}</p>
                                      </CardContent>
                                    </Card>
                                  </div>
                                )}
                              </div>
                            </div>
                          </motion.div>
                        )}
                      </AnimatePresence>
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
