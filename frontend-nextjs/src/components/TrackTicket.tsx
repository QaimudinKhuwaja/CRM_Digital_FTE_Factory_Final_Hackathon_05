'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import { Search, Clock, CheckCircle, AlertCircle, ArrowUpCircle, MessageSquare, User, Bot, RefreshCw } from 'lucide-react'
import { getTicketStatus } from '@/lib/api'
import toast from 'react-hot-toast'
import { SkeletonCard, SkeletonText, SkeletonCircle } from '@/components/ui/LoadingStates'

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
      toast.success('✅ Ticket loaded successfully', {
        duration: 3000,
        position: 'top-right'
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
      case 'resolved':
        return <CheckCircle className="w-5 h-5 text-green-600" />
      case 'processing':
        return <Clock className="w-5 h-5 text-yellow-600" />
      case 'escalated':
        return <ArrowUpCircle className="w-5 h-5 text-red-600" />
      default:
        return <AlertCircle className="w-5 h-5 text-blue-600" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'resolved':
        return 'bg-green-100 text-green-800'
      case 'processing':
        return 'bg-yellow-100 text-yellow-800'
      case 'escalated':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-blue-100 text-blue-800'
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const getSentimentEmoji = (score: number) => {
    if (score > 0.5) return '😊'
    if (score > 0) return '😐'
    if (score > -0.5) return '😕'
    return '😠'
  }

  // Skeleton Loader for Ticket
  const TicketSkeleton = () => (
    <div className="space-y-6 animate-pulse">
      {/* Ticket Header Skeleton */}
      <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
        <div className="bg-gray-200 px-6 py-4"></div>
        <div className="p-6">
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <div className="h-4 bg-gray-200 rounded w-20 mb-2"></div>
              <div className="h-6 bg-gray-200 rounded w-40"></div>
            </div>
            <div>
              <div className="h-4 bg-gray-200 rounded w-24 mb-2"></div>
              <div className="h-6 bg-gray-200 rounded w-40"></div>
            </div>
          </div>
        </div>
      </div>

      {/* Conversation Skeleton */}
      <div className="bg-white rounded-2xl shadow-xl p-6">
        <div className="h-6 bg-gray-200 rounded w-32 mb-6"></div>
        <div className="space-y-6">
          {[1, 2, 3].map((i) => (
            <div key={i} className="flex gap-4">
              <SkeletonCircle size={10} />
              <div className="flex-1">
                <div className="h-4 bg-gray-200 rounded w-20 mb-2"></div>
                <SkeletonText lines={2} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )

  return (
    <div className="bg-white py-12 page-transition">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Search Form */}
        <div className="bg-white rounded-2xl shadow-xl p-6 md:p-8 mb-8 card-interactive">
          <h1 className="text-2xl font-bold text-gray-900 mb-6 flex items-center">
            <Search className="w-6 h-6 mr-3 text-primary-600" />
            Track Your Ticket
          </h1>
          <form onSubmit={handleSubmit} className="flex gap-4">
            <input
              type="text"
              value={ticketId}
              onChange={(e) => setTicketId(e.target.value.toUpperCase())}
              placeholder="Enter ticket ID (e.g., 81ac45cd-0ba7-4eeb-accc-79c7333f030e)"
              className="input-enhanced flex-1 px-4 py-3 border border-gray-300 rounded-lg"
            />
            <button
              type="submit"
              disabled={isLoading}
              className="button-transition px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 disabled:opacity-50 flex items-center ripple"
            >
              {isLoading ? (
                <>
                  <Clock className="w-5 h-5 mr-2 animate-spin" />
                  Loading...
                </>
              ) : (
                <>
                  <Search className="w-5 h-5 mr-2" />
                  Track
                </>
              )}
            </button>
          </form>
          {error && (
            <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg animate-fade-scale">
              <p className="text-red-600 text-sm flex items-center justify-between">
                <span className="flex items-center">
                  <AlertCircle className="w-4 h-4 mr-2" />
                  {error}
                </span>
                <button
                  onClick={() => loadTicket(ticketId)}
                  className="text-red-700 hover:text-red-900 font-medium flex items-center"
                >
                  <RefreshCw className="w-4 h-4 mr-1" />
                  Retry
                </button>
              </p>
            </div>
          )}
        </div>

        {/* Loading State with Skeleton */}
        {isLoading && <TicketSkeleton />}

        {/* Ticket Details */}
        {ticket && !isLoading && (
          <div className="space-y-6 animate-fade-in">
            {/* Ticket Header */}
            <div className="bg-white rounded-2xl shadow-xl overflow-hidden card-interactive">
              <div className="bg-gradient-to-r from-primary-600 to-primary-700 text-white px-6 py-4">
                <div className="flex justify-between items-center">
                  <h2 className="text-xl font-bold">{ticket.ticket_id}</h2>
                  <span className={`px-4 py-2 rounded-full text-sm font-semibold flex items-center ${getStatusColor(ticket.status)}`}>
                    {getStatusIcon(ticket.status)}
                    <span className="ml-2">{ticket.status.charAt(0).toUpperCase() + ticket.status.slice(1)}</span>
                  </span>
                </div>
              </div>
              <div className="p-6">
                <div className="grid md:grid-cols-2 gap-6">
                  <div className="card-interactive p-4 bg-gray-50 rounded-lg">
                    <p className="text-gray-600 text-sm mb-1">Created</p>
                    <p className="font-semibold text-gray-900">{formatDate(ticket.created_at)}</p>
                  </div>
                  <div className="card-interactive p-4 bg-gray-50 rounded-lg">
                    <p className="text-gray-600 text-sm mb-1">Last Updated</p>
                    <p className="font-semibold text-gray-900">{formatDate(ticket.last_updated)}</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Conversation Timeline */}
            <div className="bg-white rounded-2xl shadow-xl p-6">
              <h3 className="text-lg font-bold text-gray-900 mb-6 flex items-center">
                <MessageSquare className="w-5 h-5 mr-2 text-primary-600" />
                Conversation Timeline
              </h3>
              <div className="space-y-6">
                {ticket.messages.map((message, index) => (
                  <div
                    key={index}
                    className={`flex gap-4 animate-fade-in ${message.direction === 'outbound' ? 'flex-row-reverse' : ''}`}
                    style={{ animationDelay: `${index * 0.1}s` }}
                  >
                    <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center card-interactive ${
                      message.direction === 'outbound' ? 'bg-primary-100' : 'bg-gray-100'
                    }`}>
                      {message.direction === 'outbound' ? (
                        <Bot className="w-5 h-5 text-primary-600" />
                      ) : (
                        <User className="w-5 h-5 text-gray-600" />
                      )}
                    </div>
                    <div className={`flex-1 ${message.direction === 'outbound' ? 'text-right' : ''}`}>
                      <div className={`inline-block rounded-2xl px-4 py-3 card-interactive ${
                        message.direction === 'outbound'
                          ? 'bg-primary-100 text-primary-900'
                          : 'bg-gray-100 text-gray-900'
                      }`}>
                        <p className="text-sm mb-2 font-semibold flex items-center gap-2 justify-inherit">
                          {message.direction === 'outbound' ? '🤖 Support Agent' : '👤 You'}
                          {message.sentiment_score !== undefined && (
                            <span className="text-xs opacity-75">
                              {getSentimentEmoji(message.sentiment_score)}
                            </span>
                          )}
                        </p>
                        <p className="whitespace-pre-wrap text-left">{message.content}</p>
                      </div>
                      <p className="text-xs text-gray-500 mt-2">
                        {formatDate(message.created_at)}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Recent Tickets (Demo) */}
        {!ticket && !isLoading && (
          <div className="bg-white rounded-2xl shadow-xl p-6 card-interactive">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Demo Tickets</h3>
            <p className="text-sm text-gray-600 mb-4">
              Click on any demo ticket to see how the ticket tracking interface works
            </p>
            <div className="space-y-3">
              {['TKT-DEMO-001', 'TKT-DEMO-002', 'TKT-DEMO-003'].map((id, index) => (
                <button
                  key={id}
                  onClick={() => {
                    setTicketId(id)
                    loadTicket(id)
                  }}
                  className="w-full p-4 border border-gray-200 rounded-lg hover:border-primary-300 hover:bg-primary-50 transition-all duration-300 text-left card-interactive animate-fade-in"
                  style={{ animationDelay: `${index * 0.1}s` }}
                >
                  <div className="flex justify-between items-center">
                    <div>
                      <span className="font-semibold text-primary-600">{id}</span>
                      <p className="text-xs text-gray-500 mt-1">Sample ticket with conversation history</p>
                    </div>
                    <span className="text-sm text-gray-500 hover:text-primary-600 transition-colors">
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
