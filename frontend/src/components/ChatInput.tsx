import { useState, useRef, useEffect } from 'react'
import { useChatStore } from '../store/chatStore'
import { Send, Paperclip, Square, X, FileText, Image as ImageIcon, File } from 'lucide-react'
import toast from 'react-hot-toast'
import { documentsAPI } from '../services/api'

export default function ChatInput() {
  const [message, setMessage] = useState('')
  const [useRag, setUseRag] = useState(false)
  const [attachedFiles, setAttachedFiles] = useState<File[]>([])
  const [uploading, setUploading] = useState(false)
  const { streamMessage, isStreaming, currentSessionId } = useChatStore()
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`
    }
  }, [message])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!message.trim() || isStreaming) return
    
    // Upload files first if any are attached
    if (attachedFiles.length > 0) {
      setUploading(true)
      try {
        for (const file of attachedFiles) {
          await documentsAPI.upload(file, currentSessionId || undefined)
        }
        toast.success(`${attachedFiles.length} file(s) uploaded`)
        setAttachedFiles([])
        setUseRag(true) // Auto-enable RAG after upload
      } catch (error: any) {
        toast.error(error.response?.data?.detail || 'Upload failed')
        setUploading(false)
        return
      }
      setUploading(false)
    }
    
    const text = message.trim()
    setMessage('')
    try {
      await streamMessage(text)
    } catch {
      toast.error('Failed to send message')
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || [])
    if (files.length === 0) return
    
    // Validate file types
    const validTypes = ['.pdf', '.docx', '.txt', '.csv', '.jpg', '.jpeg', '.png']
    const invalidFiles = files.filter(f => {
      const ext = '.' + f.name.split('.').pop()?.toLowerCase()
      return !validTypes.includes(ext)
    })
    
    if (invalidFiles.length > 0) {
      toast.error(`Invalid file type: ${invalidFiles.map(f => f.name).join(', ')}`)
      return
    }
    
    // Check file size (10MB limit per file)
    const oversizedFiles = files.filter(f => f.size > 10 * 1024 * 1024)
    if (oversizedFiles.length > 0) {
      toast.error(`File too large (max 10MB): ${oversizedFiles.map(f => f.name).join(', ')}`)
      return
    }
    
    setAttachedFiles(prev => [...prev, ...files])
    toast.success(`${files.length} file(s) attached`)
    
    // Clear input
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const removeFile = (index: number) => {
    setAttachedFiles(prev => prev.filter((_, i) => i !== index))
  }

  const getFileIcon = (filename: string) => {
    const ext = filename.split('.').pop()?.toLowerCase()
    if (['jpg', 'jpeg', 'png', 'gif', 'webp'].includes(ext || '')) {
      return <ImageIcon className="h-4 w-4" />
    }
    if (['pdf', 'docx', 'txt', 'csv'].includes(ext || '')) {
      return <FileText className="h-4 w-4" />
    }
    return <File className="h-4 w-4" />
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  return (
    <div className="border-t border-cgpt-border bg-cgpt-bg px-4 py-4">
      <form onSubmit={handleSubmit} className="max-w-3xl mx-auto">
        {/* Attached files preview */}
        {attachedFiles.length > 0 && (
          <div className="mb-2 flex flex-wrap gap-2">
            {attachedFiles.map((file, index) => (
              <div
                key={index}
                className="flex items-center gap-2 bg-cgpt-card border border-cgpt-border rounded-lg px-3 py-2 text-sm"
              >
                <div className="text-accent">
                  {getFileIcon(file.name)}
                </div>
                <span className="text-cgpt-text truncate max-w-[150px]">{file.name}</span>
                <span className="text-cgpt-muted text-xs">
                  ({(file.size / 1024).toFixed(1)} KB)
                </span>
                <button
                  type="button"
                  onClick={() => removeFile(index)}
                  className="text-cgpt-muted hover:text-error transition-colors"
                  aria-label="Remove file"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        )}

        <div className="relative flex items-end gap-2 bg-cgpt-input border border-cgpt-border rounded-2xl px-3 py-2 focus-within:ring-2 focus-within:ring-accent/50 transition-all">
          {/* Hidden file input */}
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept=".pdf,.docx,.txt,.csv,.jpg,.jpeg,.png"
            onChange={handleFileSelect}
            className="hidden"
          />
          
          {/* Attach files button */}
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            title="Attach files (PDF, DOCX, TXT, CSV, JPG, PNG)"
            disabled={uploading || isStreaming}
            className={`flex-shrink-0 p-2 rounded-lg transition-colors ${
              attachedFiles.length > 0 
                ? 'bg-accent/15 text-accent' 
                : 'text-cgpt-muted hover:bg-cgpt-hover'
            } disabled:opacity-40 disabled:cursor-not-allowed`}
          >
            <Paperclip className="h-5 w-5" />
          </button>

          {/* RAG toggle (when files are uploaded to session) */}
          {useRag && (
            <button
              type="button"
              onClick={() => setUseRag(false)}
              title="Disable document context"
              className="flex-shrink-0 px-2 py-1 rounded text-xs bg-accent/15 text-accent hover:bg-accent/25 transition-colors"
            >
              RAG ON
            </button>
          )}

          <textarea
            ref={textareaRef}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Message AI Assistant..."
            rows={1}
            className="flex-1 resize-none bg-transparent text-cgpt-text placeholder-cgpt-muted outline-none py-2 max-h-[200px]"
            disabled={isStreaming}
          />

          <button
            type="submit"
            disabled={!message.trim() || isStreaming || uploading}
            className="flex-shrink-0 p-2 rounded-lg bg-accent hover:bg-accent-hover text-white disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            aria-label={uploading ? "Uploading..." : "Send message"}
          >
            {isStreaming ? <Square className="h-5 w-5" /> : <Send className="h-5 w-5" />}
          </button>
        </div>

        <p className="text-xs text-cgpt-muted mt-2 text-center">
          {uploading && <span className="text-accent">Uploading files... · </span>}
          {attachedFiles.length > 0 && !uploading && (
            <span className="text-accent">{attachedFiles.length} file(s) attached · </span>
          )}
          {useRag && <span className="text-accent">RAG enabled · </span>}
          Press Enter to send, Shift+Enter for new line
        </p>
      </form>
    </div>
  )
}
