'use client'

import { Loader2, CheckCircle, AlertCircle, Clock } from 'lucide-react'

// =============================================================================
// Skeleton Components
// =============================================================================

export function SkeletonCard({ className = '' }: { className?: string }) {
  return (
    <div className={`bg-surface-800 rounded-xl p-6 border border-surface-700/50 animate-pulse ${className}`}>
      <div className="flex items-center space-x-4 mb-4">
        <div className="w-10 h-10 bg-surface-700 rounded-lg" />
        <div className="flex-1 space-y-2">
          <div className="h-4 bg-surface-700 rounded w-1/3" />
          <div className="h-3 bg-surface-700 rounded w-2/3" />
        </div>
      </div>
      <div className="space-y-3">
        <div className="h-3 bg-surface-700 rounded" />
        <div className="h-3 bg-surface-700 rounded w-5/6" />
        <div className="h-3 bg-surface-700 rounded w-4/6" />
      </div>
    </div>
  )
}

export function SkeletonText({ lines = 3, className = '' }: { lines?: number; className?: string }) {
  return (
    <div className={`space-y-2 ${className}`}>
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className={`h-3 bg-surface-700 rounded animate-pulse ${
            i === lines - 1 ? 'w-4/5' : i === lines - 2 ? 'w-5/6' : 'w-full'
          }`}
        />
      ))}
    </div>
  )
}

export function SkeletonCircle({ size = 10 }: { size?: number }) {
  return <div className={`w-${size} h-${size} bg-surface-700 rounded-full animate-pulse`} />
}

export function SkeletonButton({ className = '' }: { className?: string }) {
  return <div className={`h-10 w-24 bg-surface-700 rounded-lg animate-pulse ${className}`} />
}

// =============================================================================
// Loading Spinners
// =============================================================================

export function Spinner({ size = 'md', className = '' }: { size?: 'sm' | 'md' | 'lg'; className?: string }) {
  const sizes = { sm: 'w-4 h-4', md: 'w-6 h-6', lg: 'w-10 h-10' }
  return <Loader2 className={`${sizes[size]} animate-spin text-brand-400 ${className}`} />
}

export function DotsLoader({ className = '' }: { className?: string }) {
  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className="w-2 h-2 bg-brand-400 rounded-full animate-bounce"
          style={{ animationDelay: `${i * 150}ms` }}
        />
      ))}
    </div>
  )
}

// =============================================================================
// Typing Indicator
// =============================================================================

export function TypingIndicator({ text = 'AI is typing...' }: { text?: string }) {
  return (
    <div className="bg-brand-500/5 border border-brand-500/20 rounded-xl p-4 animate-fade-scale">
      <div className="flex items-center space-x-3">
        <div className="flex space-x-1">
          <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
        <span className="text-sm text-gray-300 font-medium">{text}</span>
      </div>
    </div>
  )
}

// =============================================================================
// Shimmer Overlay
// =============================================================================

export function Shimmer({ className = '' }: { className?: string }) {
  return (
    <div className={`absolute inset-0 overflow-hidden rounded-xl ${className}`}>
      <div className="absolute inset-0 -translate-x-full animate-[shimmer_2s_infinite] bg-gradient-to-r from-transparent via-surface-700/50 to-transparent" />
    </div>
  )
}

// =============================================================================
// Progress Bar
// =============================================================================

export function ProgressBar({ progress = 0, className = '' }: { progress?: number; className?: string }) {
  return (
    <div className={`w-full bg-surface-700 rounded-full h-2 overflow-hidden ${className}`}>
      <div
        className="h-full bg-gradient-to-r from-brand-500 to-brand-400 rounded-full transition-all duration-500 ease-out"
        style={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
      />
    </div>
  )
}

// =============================================================================
// Animation Wrappers
// =============================================================================

export function FadeIn({ children, delay = 0, className = '' }: { children: React.ReactNode; delay?: number; className?: string }) {
  return (
    <div
      className={`animate-fade-in ${className}`}
      style={{ animationDelay: `${delay}ms`, animationFillMode: 'both' }}
    >
      {children}
    </div>
  )
}

export function SlideIn({ children, delay = 0, className = '' }: { children: React.ReactNode; delay?: number; className?: string }) {
  return (
    <div
      className={`animate-slide-in ${className}`}
      style={{ animationDelay: `${delay}ms`, animationFillMode: 'both' }}
    >
      {children}
    </div>
  )
}

// =============================================================================
// Status Badge
// =============================================================================

export function StatusBadge({ status, className = '' }: { status: 'resolved' | 'processing' | 'escalated' | 'open'; className?: string }) {
  const config = {
    resolved: { icon: CheckCircle, color: 'text-success-400', bg: 'bg-success-500/10', border: 'border-success-500/20' },
    processing: { icon: Clock, color: 'text-warning-400', bg: 'bg-warning-500/10', border: 'border-warning-500/20' },
    escalated: { icon: AlertCircle, color: 'text-error-400', bg: 'bg-error-500/10', border: 'border-error-500/20' },
    open: { icon: Clock, color: 'text-info-400', bg: 'bg-info-500/10', border: 'border-info-500/20' },
  }

  const { icon: Icon, color, bg, border } = config[status]

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ${bg} ${color} ${border} ${className}`}>
      <Icon className="w-3 h-3" />
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  )
}

// =============================================================================
// Hover Card
// =============================================================================

export function HoverCard({ children, className = '' }: { children: React.ReactNode; className?: string }) {
  return (
    <div className={`bg-surface-900 border border-surface-700/50 rounded-xl p-5 transition-all duration-300 hover:border-surface-600/50 hover:shadow-lg hover:-translate-y-0.5 ${className}`}>
      {children}
    </div>
  )
}

// =============================================================================
// Loading Button
// =============================================================================

export function LoadingButton({
  isLoading,
  loadingText = 'Loading...',
  children,
  className = '',
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  isLoading: boolean
  loadingText?: string
}) {
  return (
    <button
      className={`button-primary disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 ripple ${className}`}
      disabled={isLoading}
      {...props}
    >
      {isLoading ? (
        <>
          <Loader2 className="w-4 h-4 animate-spin" />
          {loadingText}
        </>
      ) : (
        children
      )}
    </button>
  )
}

// =============================================================================
// Page Loading State
// =============================================================================

export function PageLoader({ message = 'Loading...', subtext }: { message?: string; subtext?: string }) {
  return (
    <div className="min-h-screen bg-surface-950 flex items-center justify-center">
      <div className="text-center">
        <div className="relative inline-block mb-6">
          <div className="w-16 h-16 border-4 border-surface-700 border-t-brand-500 rounded-full animate-spin" />
          <div className="absolute inset-2 border-2 border-surface-700 border-b-brand-400 rounded-full animate-spin" style={{ animationDirection: 'reverse', animationDuration: '0.8s' }} />
        </div>
        <p className="text-lg font-semibold text-gray-200 mb-1">{message}</p>
        {subtext && <p className="text-sm text-gray-500">{subtext}</p>}
      </div>
    </div>
  )
}

// =============================================================================
// Empty State
// =============================================================================

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: React.ReactNode
  title: string
  description: string
  action?: React.ReactNode
}) {
  return (
    <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-12 text-center">
      <div className="text-gray-500 mb-4">{icon}</div>
      <h3 className="text-lg font-semibold text-gray-300 mb-2">{title}</h3>
      <p className="text-gray-500 text-sm mb-6 max-w-sm mx-auto">{description}</p>
      {action}
    </div>
  )
}
