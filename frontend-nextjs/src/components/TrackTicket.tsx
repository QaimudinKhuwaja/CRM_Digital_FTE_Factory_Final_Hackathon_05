'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import { Search, Clock, CheckCircle, AlertCircle, ArrowUpCircle, MessageSquare, User, Bot, RefreshCw, Ticket } from 'lucide-react'
import { getTicketStatus } from '@/lib/api'
import toast from 'react-hot-toast'

interface Message {
  channel: string
  direction: string
  role: string
  content: string
  created_at: string
  sentiment_score?: number
}

interface Ticket {
  ticket_id: string
  status: string
  created_at: string
  last_updated: string
  messages: Message[]
}

export default function TrackTicket() {
  const searchParams = useSearchParams()
  const [ticketId, setTicketId] = useState(searchParams.get('id') || '')
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (searchParams.get('id')) {
      loadTicket(searchParams.get('id')!)
    }
  }, [searchParams])

  const loadTicket = async (id: string) => {
    if (!id.trim()) {
      setError('Please enter a ticket ID')
      return
    }

    setIsLoading(true)
    setError('')

    try {
      const data = await getTicketStatus(id)
      setTicket(data)
      toast.success('Ticket loaded successfully', {
        duration: 3000,
        position: 'top-right',
        icon: '✅'
      })
    } catch (err) {
      setError('Ticket not found. Please check the ID and try again.')
      toast.error('Failed to load ticket', {
        duration: 4000,
        position: 'top-right',
        icon: '❌'
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    loadTicket(ticketId)
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'resolved': return <CheckCircle className="w-4 h-4" />
      case 'processing': return <Clock className="w-4 h-4" />
      case 'escalated': return <ArrowUpCircle className="w-4 h-4" />
      default: return <AlertCircle className="w-4 h-4" />
    }
  }

  const getStatusBadge = (status: string) => {
    const styles: Record<string, string> = {
      resolved: 'bg-success-500/10 text-success-400 border border-success-500/20',
      processing: 'bg-warning-500/10 text-warning-400 border border-warning-500/20',
      escalated: 'bg-error-500/10 text-error-400 border border-error-500/20',
      open: 'bg-info-500/10 text-info-400 border border-info-500/20',
    }
    return `px-3 py-1.5 rounded-full text-xs font-semibold flex items-center gap-1.5 ${styles[status] || styles.open}`
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric',
      hour: '2-digit', minute: '2-digit'
    })
  }

  const getSentimentEmoji = (score: number) => {
    if (score > 0.5) return '😊'
    if (score > 0) return '😐'
    if (score > -0.5) return '😕'
    return '😠'
  }

  const DEMO_TICKETS = [
    { id: 'TKT-DEMO-001', status: 'resolved', preview: 'API key retrieval help' },
    { id: 'TKT-DEMO-002', status: 'processing', preview: 'Test timeout issues' },
    { id: 'TKT-DEMO-003', status: 'open', preview: 'Webhook configuration' },
  ]

  return (
    <div className="bg-surface-950 py-12 page-transition min-h-screen">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-brand-500 to-brand-600 mb-4 shadow-lg shadow-brand-500/20">
            <Ticket className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-gray-100 mb-2">Track Your Ticket</h1>
          <p className="text-gray-400">Enter your ticket ID to view the status and conversation history</p>
        </div>

        {/* Search Form */}
        <div className="bg-surface-900 rounded-2xl border border-surface-700/50 p-6 md:p-8 mb-8 shadow-xl">
          <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
              <input
                type="text"
                value={ticketId}
                onChange={(e) => { setTicketId(e.target.value.toUpperCase()); setError('') }}
                placeholder="Enter ticket ID..."
                className="input-base w-full pl-12 pr-4 py-3.5 text-sm"
              />
            </div>
            <button
              type="submit"
              disabled={isLoading}
              className="button-primary px-6 py-3.5 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 whitespace-nowrap ripple"
            >
              {isLoading ? (
                <><RefreshCw className="w-4 h-4 animate-spin" /> Loading...</>
              ) : (
                <><Search className="w-4 h-4" /> Track</>
              )}
            </button>
          </form>
          {error && (
            <div className="mt-4 p-4 bg-error-500/10 border border-error-500/20 rounded-xl animate-fade-scale">
              <p className="text-error-400 text-sm flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <AlertCircle className="w-4 h-4" />
                  {error}
                </span>
                <button onClick={() => loadTicket(ticketId)} className="text-error-300 hover:text-error-200 font-medium flex items-center transition-colors">
                  <RefreshCw className="w-3 h-3 mr-1" /> Retry
                </button>
              </p>
            </div>
          )}
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="space-y-6">
            <div className="bg-surface-900 rounded-2xl border border-surface-700/50 p-6 animate-pulse">
              <div className="h-6 bg-surface-700 rounded-lg w-48 mb-4" />
              <div className="grid grid-cols-2 gap-4">
                <div className="h-20 bg-surface-700 rounded-xl" />
                <div className="h-20 bg-surface-700 rounded-xl" />
              </div>
            </div>
            <div className="bg-surface-900 rounded-2xl border border-surface-700/50 p-6 animate-pulse">
              <div className="h-6 bg-surface-700 rounded-lg w-40 mb-6" />
              <div className="space-y-4">
                {[1, 2, 3].map(i => (
                  <div key={i} className="flex gap-4">
                    <div className="w-10 h-10 bg-surface-700 rounded-full" />
                    <div className="flex-1 space-y-2">
                      <div className="h-4 bg-surface-700 rounded w-24" />
                      <div className="h-16 bg-surface-700 rounded-xl" />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Ticket Details */}
        {ticket && !isLoading && (
          <div className="space-y-6 animate-fade-in">
            {/* Ticket Header */}
            <div className="bg-surface-900 rounded-2xl border border-surface-700/50 overflow-hidden shadow-xl">
              <div className="bg-gradient-to-r from-brand-600 to-brand-700 px-6 py-4">
                <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
                  <div>
                    <h2 className="text-lg font-bold text-white">{ticket.ticket_id}</h2>
                    <p className="text-xs text-brand-200">{formatDate(ticket.created_at)}</p>
                  </div>
                  <span className={getStatusBadge(ticket.status)}>
                    {getStatusIcon(ticket.status)}
                    {ticket.status.charAt(0).toUpperCase() + ticket.status.slice(1)}
                  </span>
                </div>
              </div>
              <div className="p-6 grid grid-cols-2 gap-4">
                <div className="bg-surface-800/50 rounded-xl p-4">
                  <p className="text-xs text-gray-500 mb-1">Created</p>
                  <p className="text-sm font-medium text-gray-200">{formatDate(ticket.created_at)}</p>
                </div>
                <div className="bg-surface-800/50 rounded-xl p-4">
                  <p className="text-xs text-gray-500 mb-1">Last Updated</p>
                  <p className="text-sm font-medium text-gray-200">{formatDate(ticket.last_updated)}</p>
                </div>
              </div>
            </div>

            {/* Conversation Timeline */}
            <div className="bg-surface-900 rounded-2xl border border-surface-700/50 p-6 shadow-xl">
              <h3 className="text-lg font-bold text-gray-100 mb-6 flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-brand-400" />
                Conversation
              </h3>
              <div className="space-y-6">
                {ticket.messages.map((message, index) => (
                  <div
                    key={index}
                    className={`flex gap-4 animate-fade-in ${message.direction === 'outbound' ? 'flex-row-reverse' : ''}`}
                    style={{ animationDelay: `${index * 0.1}s` }}
                  >
                    <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                      message.direction === 'outbound'
                        ? 'bg-brand-500/20 border border-brand-500/30'
                        : 'bg-surface-700/50 border border-surface-600/50'
                    }`}>
                      {message.direction === 'outbound' ? (
                        <Bot className="w-5 h-5 text-brand-400" />
                      ) : (
                        <User className="w-5 h-5 text-gray-400" />
                      )}
                    </div>
                    <div className={`flex-1 ${message.direction === 'outbound' ? 'text-right' : ''}`}>
                      <div className={`inline-block rounded-2xl px-4 py-3 max-w-[80%] ${
                        message.direction === 'outbound'
                          ? 'bg-brand-500/20 border border-brand-500/30 text-gray-200 rounded-tr-sm'
                          : 'bg-surface-800/50 border border-surface-700/50 text-gray-300 rounded-tl-sm'
                      }`}>
                        <p className="text-xs font-semibold mb-2 flex items-center gap-2">
                          {message.direction === 'outbound' ? '🤖 Agent' : '👤 You'}
                          {message.sentiment_score !== undefined && (
                            <span className="opacity-75">{getSentimentEmoji(message.sentiment_score)}</span>
                          )}
                        </p>
                        <p className="text-sm whitespace-pre-wrap text-left">{message.content}</p>
                      </div>
                      <p className="text-xs text-gray-500 mt-2 px-2">
                        {formatDate(message.created_at)}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Demo Tickets */}
        {!ticket && !isLoading && (
          <div className="bg-surface-900 rounded-2xl border border-surface-700/50 p-6 shadow-xl">
            <h3 className="text-lg font-bold text-gray-100 mb-2">Demo Tickets</h3>
            <p className="text-sm text-gray-400 mb-6">Click any demo ticket to see how the tracking interface works</p>
            <div className="space-y-3">
              {DEMO_TICKETS.map((demo, index) => (
                <button
                  key={demo.id}
                  onClick={() => { setTicketId(demo.id); loadTicket(demo.id) }}
                  className="w-full p-4 bg-surface-800/50 border border-surface-700/50 rounded-xl hover:border-brand-500/30 hover:bg-brand-500/5 transition-all text-left group animate-fade-in"
                  style={{ animationDelay: `${index * 0.1}s` }}
                >
                  <div className="flex justify-between items-center">
                    <div>
                      <div className="flex items-center gap-3 mb-1">
                        <span className="font-semibold text-brand-400">{demo.id}</span>
                        <span className={getStatusBadge(demo.status)}>{demo.status}</span>
                      </div>
                      <p className="text-xs text-gray-500">{demo.preview}</p>
                    </div>
                    <span className="text-sm text-gray-500 group-hover:text-brand-400 transition-colors">
                      View →
                    </span>
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
