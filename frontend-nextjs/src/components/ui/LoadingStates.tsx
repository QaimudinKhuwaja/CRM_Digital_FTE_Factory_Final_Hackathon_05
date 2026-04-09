/**
 * Reusable UI Components
 * Loading states, animations, and micro-interactions
 */

import React from 'react';

// =============================================================================
// Skeleton Loaders
// =============================================================================

export const SkeletonCard: React.FC<{ className?: string }> = ({ className = '' }) => (
  <div className={`animate-pulse ${className}`}>
    <div className="bg-gray-200 dark:bg-gray-700 rounded-lg h-48 mb-4"></div>
    <div className="bg-gray-200 dark:bg-gray-700 rounded h-4 w-3/4 mb-2"></div>
    <div className="bg-gray-200 dark:bg-gray-700 rounded h-4 w-1/2"></div>
  </div>
);

export const SkeletonText: React.FC<{ lines?: number; className?: string }> = ({ 
  lines = 3, 
  className = '' 
}) => (
  <div className={`space-y-3 ${className}`}>
    {Array.from({ length: lines }).map((_, i) => (
      <div
        key={i}
        className="h-4 bg-gray-200 dark:bg-gray-700 rounded animate-pulse"
        style={{ 
          width: i === lines - 1 ? '60%' : '100%',
          animationDelay: `${i * 0.1}s`
        }}
      ></div>
    ))}
  </div>
);

export const SkeletonCircle: React.FC<{ size?: number; className?: string }> = ({ 
  size = 12, 
  className = '' 
}) => (
  <div 
    className={`rounded-full bg-gray-200 dark:bg-gray-700 animate-pulse ${className}`}
    style={{ width: size * 4, height: size * 4 }}
  ></div>
);

export const SkeletonButton: React.FC<{ className?: string }> = ({ className = '' }) => (
  <div className={`animate-pulse bg-gray-200 dark:bg-gray-700 rounded-lg h-10 w-32 ${className}`}></div>
);

// =============================================================================
// Spinner Components
// =============================================================================

export const Spinner: React.FC<{ size?: 'sm' | 'md' | 'lg'; className?: string }> = ({ 
  size = 'md', 
  className = '' 
}) => {
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12'
  };

  return (
    <div className={`animate-spin rounded-full border-2 border-gray-200 border-t-primary-600 ${sizeClasses[size]} ${className}`} 
         role="status"
         aria-label="loading">
      <span className="sr-only">Loading...</span>
    </div>
  );
};

export const DotsLoader: React.FC<{ className?: string }> = ({ className = '' }) => (
  <div className={`flex space-x-2 ${className}`} aria-label="Loading">
    <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
    <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
    <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
  </div>
);

// =============================================================================
// Typing Indicator (Agent is typing...)
// =============================================================================

export const TypingIndicator: React.FC<{ message?: string; className?: string }> = ({ 
  message = 'Agent is typing',
  className = '' 
}) => (
  <div className={`flex items-center space-x-3 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg ${className}`}>
    <div className="flex space-x-1">
      <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
      <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
      <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
    </div>
    <span className="text-sm text-gray-600 dark:text-gray-400 italic">{message}...</span>
  </div>
);

// =============================================================================
// Shimmer Effect
// =============================================================================

export const Shimmer: React.FC<{ className?: string }> = ({ className = '' }) => (
  <div className={`relative overflow-hidden ${className}`}>
    <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white to-transparent opacity-50 animate-shimmer"></div>
    {typeof window !== 'undefined' && (
      <style>{`
        @keyframes shimmer {
          0% { transform: translateX(-100%); }
          100% { transform: translateX(100%); }
        }
        .animate-shimmer {
          animation: shimmer 2s infinite;
        }
      `}</style>
    )}
  </div>
);

// =============================================================================
// Progress Bar
// =============================================================================

export const ProgressBar: React.FC<{ progress: number; className?: string }> = ({ 
  progress, 
  className = '' 
}) => (
  <div className={`w-full bg-gray-200 rounded-full h-2 overflow-hidden ${className}`}>
    <div 
      className="h-full bg-gradient-to-r from-primary-500 to-primary-600 transition-all duration-500 ease-out"
      style={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
    ></div>
  </div>
);

// =============================================================================
// Fade In Component (on mount)
// =============================================================================

export const FadeIn: React.FC<{ children: React.ReactNode; delay?: number; className?: string }> = ({ 
  children, 
  delay = 0,
  className = '' 
}) => {
  const [visible, setVisible] = React.useState(false);

  React.useEffect(() => {
    const timer = setTimeout(() => setVisible(true), delay);
    return () => clearTimeout(timer);
  }, [delay]);

  return (
    <div 
      className={`transition-all duration-500 ${visible ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4'} ${className}`}
    >
      {children}
    </div>
  );
};

// =============================================================================
// Slide In Component
// =============================================================================

export const SlideIn: React.FC<{ 
  children: React.ReactNode; 
  direction?: 'left' | 'right' | 'up' | 'down';
  delay?: number;
  className?: string;
}> = ({ 
  children, 
  direction = 'up',
  delay = 0,
  className = '' 
}) => {
  const [visible, setVisible] = React.useState(false);

  React.useEffect(() => {
    const timer = setTimeout(() => setVisible(true), delay);
    return () => clearTimeout(timer);
  }, [delay]);

  const transforms = {
    left: visible ? 'translate-x-0' : '-translate-x-8',
    right: visible ? 'translate-x-0' : 'translate-x-8',
    up: visible ? 'translate-y-0' : 'translate-y-4',
    down: visible ? 'translate-y-0' : '-translate-y-4'
  };

  return (
    <div 
      className={`transition-all duration-700 ease-out ${transforms[direction]} ${visible ? 'opacity-100' : 'opacity-0'} ${className}`}
    >
      {children}
    </div>
  );
};

// =============================================================================
// Status Badge with Animation
// =============================================================================

export const StatusBadge: React.FC<{ status: string; className?: string }> = ({ 
  status, 
  className = '' 
}) => {
  const statusConfig: Record<string, { bg: string; text: string; label: string }> = {
    resolved: { bg: 'bg-green-100 dark:bg-green-900/30', text: 'text-green-800 dark:text-green-300', label: '✓ Resolved' },
    processing: { bg: 'bg-blue-100 dark:bg-blue-900/30', text: 'text-blue-800 dark:text-blue-300', label: '⟳ Processing' },
    escalated: { bg: 'bg-orange-100 dark:bg-orange-900/30', text: 'text-orange-800 dark:text-orange-300', label: '⚠ Escalated' },
    open: { bg: 'bg-gray-100 dark:bg-gray-700', text: 'text-gray-800 dark:text-gray-300', label: '○ Open' },
  };

  const config = statusConfig[status.toLowerCase()] || statusConfig.open;

  return (
    <span className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${config.bg} ${config.text} ${className}`}>
      {config.label}
    </span>
  );
};

// =============================================================================
// Hover Card
// =============================================================================

export const HoverCard: React.FC<{ children: React.ReactNode; className?: string }> = ({ 
  children, 
  className = '' 
}) => (
  <div className={`transition-all duration-300 hover:scale-105 hover:shadow-xl cursor-pointer ${className}`}>
    {children}
  </div>
);

// =============================================================================
// Button with Loading State
// =============================================================================

export const LoadingButton: React.FC<{
  children: React.ReactNode;
  loading?: boolean;
  disabled?: boolean;
  onClick?: () => void;
  type?: 'button' | 'submit';
  variant?: 'primary' | 'secondary' | 'danger';
  className?: string;
}> = ({ 
  children, 
  loading = false,
  disabled = false,
  onClick,
  type = 'button',
  variant = 'primary',
  className = ''
}) => {
  const variantClasses = {
    primary: 'bg-primary-600 hover:bg-primary-700 text-white',
    secondary: 'bg-gray-200 hover:bg-gray-300 text-gray-800 dark:bg-gray-700 dark:hover:bg-gray-600 dark:text-gray-200',
    danger: 'bg-red-600 hover:bg-red-700 text-white'
  };

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled || loading}
      className={`
        relative inline-flex items-center justify-center px-6 py-3 rounded-lg font-medium
        transition-all duration-300 ease-out
        ${variantClasses[variant]}
        ${disabled || loading ? 'opacity-50 cursor-not-allowed' : 'hover:shadow-lg active:scale-95'}
        ${className}
      `}
    >
      {loading && (
        <div className="absolute left-3">
          <div className="w-5 h-5 border-2 border-current border-t-transparent rounded-full animate-spin"></div>
        </div>
      )}
      <span className={loading ? 'ml-6' : ''}>{children}</span>
    </button>
  );
};
