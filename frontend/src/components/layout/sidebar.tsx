"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { motion, AnimatePresence } from "framer-motion"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet"
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip"
import { useUIStore } from "@/lib/store"
import {
  LayoutDashboard,
  Languages,
  MessageSquare,
  Mic,
  Video,
  FileText,
  Image,
  Settings,
  Moon,
  Sun,
  ChevronLeft,
  Menu,
  Sparkles,
  LogOut,
} from "lucide-react"
import { useTheme } from "next-themes"

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/translate", label: "Translate", icon: Languages },
  { href: "/chat", label: "AI Chat", icon: MessageSquare },
  { href: "/voice", label: "Voice Mode", icon: Mic },
  { href: "/meetings", label: "Meetings", icon: Video },
  { href: "/documents", label: "Documents", icon: FileText },
  { href: "/ocr", label: "OCR Scanner", icon: Image },
]

function NavContent({ collapsed = false }: { collapsed?: boolean }) {
  const pathname = usePathname()

  return (
    <div className="flex flex-col h-full">
      {/* Logo */}
      <div className={cn("flex items-center h-16 px-4 border-b border-border/50", collapsed ? "justify-center" : "gap-3")}>
        <div className="relative flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-violet-500 to-indigo-600 shadow-lg shadow-violet-500/25">
          <Sparkles className="h-5 w-5 text-white" />
        </div>
        {!collapsed && (
          <motion.span
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            className="text-xl font-bold tracking-tight"
          >
            <span className="bg-gradient-to-r from-violet-500 via-indigo-500 to-cyan-500 bg-clip-text text-transparent">
              Lingua
            </span>
            <span className="text-foreground">AI</span>
          </motion.span>
        )}
      </div>

      {/* Navigation Links */}
      <ScrollArea className="flex-1 px-3 py-4">
        <nav className="space-y-1.5">
          {navItems.map((item) => {
            const isActive = pathname === item.href
            const Icon = item.icon

            const linkContent = (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200",
                  collapsed && "justify-center px-2",
                  isActive
                    ? "bg-gradient-to-r from-violet-500/10 to-indigo-500/10 text-violet-600 dark:text-violet-400"
                    : "text-muted-foreground hover:text-foreground hover:bg-accent/50"
                )}
              >
                {isActive && (
                  <motion.div
                    layoutId="activeNavIndicator"
                    className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-6 rounded-full bg-gradient-to-b from-violet-500 to-indigo-600"
                    transition={{ type: "spring", stiffness: 350, damping: 30 }}
                  />
                )}
                <Icon className={cn("h-[18px] w-[18px] shrink-0 transition-colors", isActive && "text-violet-500")} />
                {!collapsed && <span>{item.label}</span>}
              </Link>
            )

            if (collapsed) {
              return (
                <Tooltip key={item.href} delayDuration={0}>
                  <TooltipTrigger asChild>{linkContent}</TooltipTrigger>
                  <TooltipContent side="right" className="font-medium">
                    {item.label}
                  </TooltipContent>
                </Tooltip>
              )
            }
            return <div key={item.href}>{linkContent}</div>
          })}
        </nav>
      </ScrollArea>

      {/* Bottom */}
      <div className={cn("p-3 border-t border-border/50 space-y-1.5")}>
        <ThemeToggle collapsed={collapsed} />
        {!collapsed && (
          <Button variant="ghost" className="w-full justify-start gap-3 text-muted-foreground hover:text-foreground rounded-xl">
            <Settings className="h-[18px] w-[18px]" />
            <span className="text-sm">Settings</span>
          </Button>
        )}
      </div>
    </div>
  )
}

function ThemeToggle({ collapsed = false }: { collapsed?: boolean }) {
  const { theme, setTheme } = useTheme()

  const button = (
    <Button
      variant="ghost"
      size={collapsed ? "icon" : "default"}
      onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
      className={cn(
        "text-muted-foreground hover:text-foreground rounded-xl",
        !collapsed && "w-full justify-start gap-3"
      )}
    >
      <Sun className="h-[18px] w-[18px] rotate-0 scale-100 transition-all dark:-rotate-90 dark:scale-0" />
      <Moon className="absolute h-[18px] w-[18px] rotate-90 scale-0 transition-all dark:rotate-0 dark:scale-100" />
      {!collapsed && <span className="text-sm">Toggle Theme</span>}
    </Button>
  )

  if (collapsed) {
    return (
      <Tooltip delayDuration={0}>
        <TooltipTrigger asChild>{button}</TooltipTrigger>
        <TooltipContent side="right">Toggle Theme</TooltipContent>
      </Tooltip>
    )
  }
  return button
}

export function AppSidebar() {
  const { sidebarOpen, toggleSidebar } = useUIStore()

  return (
    <>
      {/* Desktop Sidebar */}
      <motion.aside
        initial={false}
        animate={{ width: sidebarOpen ? 256 : 72 }}
        transition={{ type: "spring", stiffness: 300, damping: 30 }}
        className="hidden md:flex flex-col h-screen border-r border-border/50 bg-card/60 backdrop-blur-2xl shrink-0 relative z-10"
      >
        <NavContent collapsed={!sidebarOpen} />

        {/* Collapse Toggle */}
        <button
          onClick={toggleSidebar}
          className="absolute -right-3 top-20 z-20 flex h-6 w-6 items-center justify-center rounded-full border bg-background shadow-md hover:shadow-lg transition-shadow"
        >
          <ChevronLeft className={cn("h-3.5 w-3.5 transition-transform", !sidebarOpen && "rotate-180")} />
        </button>
      </motion.aside>

      {/* Mobile Sidebar */}
      <MobileSidebar />
    </>
  )
}

function MobileSidebar() {
  const { mobileSidebarOpen, setMobileSidebarOpen } = useUIStore()

  return (
    <Sheet open={mobileSidebarOpen} onOpenChange={setMobileSidebarOpen}>
      <SheetContent side="left" className="w-64 p-0">
        <NavContent />
      </SheetContent>
    </Sheet>
  )
}

export function MobileHeader() {
  const { toggleMobileSidebar } = useUIStore()

  return (
    <header className="md:hidden flex items-center h-14 px-4 border-b bg-card/60 backdrop-blur-2xl">
      <Button variant="ghost" size="icon" onClick={toggleMobileSidebar} className="mr-3">
        <Menu className="h-5 w-5" />
      </Button>
      <div className="flex items-center gap-2">
        <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-violet-500 to-indigo-600 flex items-center justify-center">
          <Sparkles className="h-4 w-4 text-white" />
        </div>
        <span className="font-bold text-lg">
          <span className="bg-gradient-to-r from-violet-500 to-indigo-500 bg-clip-text text-transparent">Lingua</span>
          <span>AI</span>
        </span>
      </div>
    </header>
  )
}
