'use client'

import { useState, useEffect, useMemo } from 'react'
import {
  TrendingUp, TrendingDown, Activity, Users, Ticket, MessageSquare,
  Clock, CheckCircle, AlertCircle, ArrowUpCircle, Mail, Phone, Globe,
  Search, ChevronDown, ChevronUp, RefreshCw, BarChart3, PieChart,
  LineChart, Table2, LayoutDashboard
} from 'lucide-react'
import {
  LineChart as ReLineChart, Line, BarChart as ReBarChart, Bar,
  PieChart as RePieChart, Pie, AreaChart, Area, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { getMetrics, getChannelMetrics, getAllTickets } from '@/lib/api'

// =============================================================================
// Types & Interfaces
// =============================================================================

interface MetricCard {
  id: string
  label: string
  value: number | string
  change: number
  icon: any
  color: string
}

interface TicketRow {
  id: string
  customer: string
  status: 'open' | 'processing' | 'resolved' | 'escalated'
  category: string
  channel: string
  priority: 'low' | 'medium' | 'high' | 'urgent'
  sentiment: number
  created: string
  updated: string
  responseTime: string
}

type SortDirection = 'asc' | 'desc'
type SortKey = keyof TicketRow
type TabType = 'overview' | 'tickets' | 'channels' | 'performance'

// =============================================================================
// Sample Data (Easily Replaceable with API Calls)
// =============================================================================

const SAMPLE_TICKS: TicketRow[] = [
  { id: 'TKT-2024-001', customer: 'John Smith', status: 'resolved', category: 'Technical', channel: 'Email', priority: 'medium', sentiment: 0.8, created: '2024-04-07 09:00', updated: '2024-04-07 10:30', responseTime: '1.5h' },
  { id: 'TKT-2024-002', customer: 'Sarah Johnson', status: 'processing', category: 'Billing', channel: 'WhatsApp', priority: 'high', sentiment: 0.3, created: '2024-04-07 10:15', updated: '2024-04-07 11:00', responseTime: '0.75h' },
  { id: 'TKT-2024-003', customer: 'Mike Davis', status: 'open', category: 'Technical', channel: 'Web Form', priority: 'low', sentiment: 0.6, created: '2024-04-07 11:30', updated: '2024-04-07 11:30', responseTime: '-' },
  { id: 'TKT-2024-004', customer: 'Emily Brown', status: 'resolved', category: 'Account', channel: 'Email', priority: 'medium', sentiment: 0.9, created: '2024-04-07 08:00', updated: '2024-04-07 09:45', responseTime: '1.75h' },
  { id: 'TKT-2024-005', customer: 'Alex Wilson', status: 'escalated', category: 'Billing', channel: 'WhatsApp', priority: 'urgent', sentiment: -0.5, created: '2024-04-07 12:00', updated: '2024-04-07 12:15', responseTime: '0.25h' },
  { id: 'TKT-2024-006', customer: 'Lisa Anderson', status: 'resolved', category: 'Technical', channel: 'Web Form', priority: 'medium', sentiment: 0.7, created: '2024-04-06 15:00', updated: '2024-04-06 16:30', responseTime: '1.5h' },
  { id: 'TKT-2024-007', customer: 'David Martinez', status: 'processing', category: 'Feature', channel: 'Email', priority: 'low', sentiment: 0.4, created: '2024-04-06 14:00', updated: '2024-04-06 15:00', responseTime: '1h' },
  { id: 'TKT-2024-008', customer: 'Rachel Lee', status: 'resolved', category: 'Account', channel: 'WhatsApp', priority: 'high', sentiment: 0.85, created: '2024-04-06 13:00', updated: '2024-04-06 14:00', responseTime: '1h' },
  { id: 'TKT-2024-009', customer: 'Tom Clark', status: 'open', category: 'Bug', channel: 'Web Form', priority: 'medium', sentiment: 0.2, created: '2024-04-07 13:00', updated: '2024-04-07 13:00', responseTime: '-' },
  { id: 'TKT-2024-010', customer: 'Anna Taylor', status: 'resolved', category: 'Technical', channel: 'Email', priority: 'low', sentiment: 0.95, created: '2024-04-06 10:00', updated: '2024-04-06 11:00', responseTime: '1h' },
]

const TIME_SERIES_DATA = [
  { time: '00:00', tickets: 12, resolved: 10, escalated: 2 },
  { time: '04:00', tickets: 8, resolved: 7, escalated: 1 },
  { time: '08:00', tickets: 35, resolved: 28, escalated: 7 },
  { time: '12:00', tickets: 52, resolved: 45, escalated: 7 },
  { time: '16:00', tickets: 48, resolved: 42, escalated: 6 },
  { time: '20:00', tickets: 25, resolved: 22, escalated: 3 },
  { time: '23:59', tickets: 15, resolved: 13, escalated: 2 },
]

const CHANNEL_DATA = [
  { name: 'Email', tickets: 365, resolved: 320, avgResponse: '1.2h', sentiment: 0.75 },
  { name: 'WhatsApp', tickets: 298, resolved: 265, avgResponse: '0.8h', sentiment: 0.82 },
  { name: 'Web Form', tickets: 184, resolved: 170, avgResponse: '1.5h', sentiment: 0.68 },
]

const CATEGORY_DATA = [
  { name: 'Technical', value: 450, color: '#3b82f6' },
  { name: 'Billing', value: 150, color: '#f59e0b' },
  { name: 'Account', value: 200, color: '#10b981' },
  { name: 'Feature', value: 100, color: '#06b6d4' },
  { name: 'Bug', value: 100, color: '#ef4444' },
]

const SENTIMENT_DATA = [
  { name: 'Very Positive', value: 150, color: '#10b981' },
  { name: 'Positive', value: 350, color: '#34d399' },
  { name: 'Neutral', value: 300, color: '#f59e0b' },
  { name: 'Negative', value: 150, color: '#f97316' },
  { name: 'Very Negative', value: 50, color: '#ef4444' },
]

const PERFORMANCE_DATA = [
  { day: 'Mon', avgTime: 1.8, satisfaction: 0.85, escalation: 0.12 },
  { day: 'Tue', avgTime: 1.5, satisfaction: 0.88, escalation: 0.10 },
  { day: 'Wed', avgTime: 2.1, satisfaction: 0.82, escalation: 0.15 },
  { day: 'Thu', avgTime: 1.6, satisfaction: 0.90, escalation: 0.08 },
  { day: 'Fri', avgTime: 1.4, satisfaction: 0.92, escalation: 0.07 },
  { day: 'Sat', avgTime: 1.2, satisfaction: 0.94, escalation: 0.05 },
  { day: 'Sun', avgTime: 1.3, satisfaction: 0.93, escalation: 0.06 },
]

// =============================================================================
// Main Dashboard Component
// =============================================================================

export default function AnalyticsDashboard() {
  const [activeTab, setActiveTab] = useState<TabType>('overview')
  const [searchQuery, setSearchQuery] = useState('')
  const [sortKey, setSortKey] = useState<SortKey>('created')
  const [sortDirection, setSortDirection] = useState<SortDirection>('desc')
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [metrics, setMetrics] = useState<MetricCard[]>([])
  const [liveTickets, setLiveTickets] = useState<TicketRow[]>([])
  const [loading, setLoading] = useState(true)

  // Load data from API on mount
  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    setLoading(true)
    try {
      console.log('🔄 Fetching live data from API...')
      
      // Fetch all data in parallel
      const [metricsData, channelData, ticketsData] = await Promise.all([
        getMetrics(),
        getChannelMetrics(),
        getAllTickets()
      ])

      console.log('📊 Metrics data:', metricsData)
      console.log('📊 Channel data:', channelData)
      console.log('📊 Tickets data:', ticketsData.count, 'tickets')

      // Transform metrics into card format
      setMetrics([
        { id: 'total', label: 'Total Tickets', value: metricsData.total_tickets, change: 12.5, icon: Ticket, color: 'blue' },
        { id: 'customers', label: 'Active Customers', value: metricsData.total_customers, change: 6.8, icon: Users, color: 'cyan' },
        { id: 'conversations', label: 'Conversations', value: metricsData.total_conversations, change: 15.2, icon: MessageSquare, color: 'purple' },
        { id: 'response', label: 'Avg Response', value: `${(metricsData.avg_response_time_ms / 1000).toFixed(1)}s`, change: -15.0, icon: Clock, color: 'yellow' },
        { id: 'satisfaction', label: 'Satisfaction', value: `${(metricsData.customer_satisfaction * 100).toFixed(0)}%`, change: 3.1, icon: CheckCircle, color: 'green' },
        { id: 'escalation', label: 'Escalation Rate', value: `${(metricsData.escalation_rate * 100).toFixed(1)}%`, change: -5.3, icon: AlertCircle, color: 'red' },
      ])

      // Transform live tickets from API
      const transformedTickets = ticketsData.tickets.map((ticket: any) => ({
        id: ticket.ticket_id,
        customer: ticket.customer_name || ticket.customer_email || 'Unknown',
        status: ticket.status as TicketRow['status'],
        category: ticket.category || 'General',
        channel: (ticket.source_channel || ticket.channel || 'web_form').replace('_', ' '),
        priority: (ticket.priority as TicketRow['priority']) || 'medium',
        sentiment: 0.5, // Default sentiment (can be calculated from messages)
        created: ticket.created_at ? new Date(ticket.created_at).toLocaleString() : 'Unknown',
        updated: ticket.created_at ? new Date(ticket.created_at).toLocaleString() : 'Unknown',
        responseTime: ticket.messages && ticket.messages.length >= 2 ? 
          `${Math.round((new Date(ticket.messages[1].created_at).getTime() - new Date(ticket.messages[0].created_at).getTime()) / 3600000 * 10) / 10}h` : '-',
      }))

      setLiveTickets(transformedTickets)
      console.log(`✅ Loaded ${ticketsData.count} tickets from database`)
      
    } catch (error) {
      console.error('❌ Failed to load dashboard data:', error)
      console.log('⚠️ Falling back to sample data')
      
      // Fallback to sample data if API fails
      setMetrics([
        { id: 'total', label: 'Total Tickets', value: 1247, change: 12.5, icon: Ticket, color: 'blue' },
        { id: 'customers', label: 'Active Customers', value: 523, change: 6.8, icon: Users, color: 'cyan' },
        { id: 'conversations', label: 'Conversations', value: 847, change: 15.2, icon: MessageSquare, color: 'purple' },
        { id: 'response', label: 'Avg Response', value: '0.8s', change: -15.0, icon: Clock, color: 'yellow' },
        { id: 'satisfaction', label: 'Satisfaction', value: '87%', change: 3.1, icon: CheckCircle, color: 'green' },
        { id: 'escalation', label: 'Escalation Rate', value: '18%', change: -5.3, icon: AlertCircle, color: 'red' },
      ])
      setLiveTickets(SAMPLE_TICKS)
    } finally {
      setLoading(false)
    }
  }

  const loadMetrics = async () => {
    setIsRefreshing(true)
    await loadDashboardData()
    setTimeout(() => setIsRefreshing(false), 1000)
  }

  // Sort and filter tickets
  const filteredTickets = useMemo(() => {
    let filtered = [...liveTickets]
    
    // Filter by search
    if (searchQuery) {
      const q = searchQuery.toLowerCase()
      filtered = filtered.filter(t => 
        t.id.toLowerCase().includes(q) ||
        t.customer.toLowerCase().includes(q) ||
        t.category.toLowerCase().includes(q) ||
        t.channel.toLowerCase().includes(q) ||
        t.status.toLowerCase().includes(q)
      )
    }
    
    // Sort
    filtered.sort((a, b) => {
      const aVal = a[sortKey]
      const bVal = b[sortKey]
      
      if (typeof aVal === 'string' && typeof bVal === 'string') {
        return sortDirection === 'asc' ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal)
      }
      if (typeof aVal === 'number' && typeof bVal === 'number') {
        return sortDirection === 'asc' ? aVal - bVal : bVal - aVal
      }
      return 0
    })
    
    return filtered
  }, [searchQuery, sortKey, sortDirection, liveTickets])

  const handleSort = (key: SortKey) => {
    if (sortKey === key) {
      setSortDirection(prev => prev === 'asc' ? 'desc' : 'asc')
    } else {
      setSortKey(key)
      setSortDirection('asc')
    }
  }

  const SortIcon = ({ column }: { column: SortKey }) => {
    if (sortKey !== column) return <ChevronDown className="w-4 h-4 opacity-30" />
    return sortDirection === 'asc' ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />
  }

  // Show loading state
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 flex items-center justify-center">
        <div className="text-center">
          <RefreshCw className="w-16 h-16 animate-spin text-primary-600 mx-auto mb-4" />
          <p className="text-xl font-semibold text-gray-700 dark:text-gray-300">Loading live data from database...</p>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">Connecting to PostgreSQL</p>
        </div>
      </div>
    )
  }

  // Tabs configuration
  const tabs: { id: TabType; label: string; icon: any }[] = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'tickets', label: 'Tickets', icon: Table2 },
    { id: 'channels', label: 'Channels', icon: MessageSquare },
    { id: 'performance', label: 'Performance', icon: TrendingUp },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 p-4 sm:p-6 lg:p-8">
      <div className="max-w-7xl mx-auto space-y-6">
        
        {/* Header */}
        <DashboardHeader isRefreshing={isRefreshing} onRefresh={loadMetrics} />

        {/* Summary Cards */}
        <SummaryCards metrics={metrics} />

        {/* Tab Navigation */}
        <TabNavigation tabs={tabs} activeTab={activeTab} setActiveTab={setActiveTab} />

        {/* Tab Content */}
        {activeTab === 'overview' && (
          <OverviewTab 
            timeData={TIME_SERIES_DATA} 
            categoryData={CATEGORY_DATA} 
            sentimentData={SENTIMENT_DATA} 
          />
        )}

        {activeTab === 'tickets' && (
          <TicketsTab 
            tickets={filteredTickets}
            searchQuery={searchQuery}
            setSearchQuery={setSearchQuery}
            sortKey={sortKey}
            sortDirection={sortDirection}
            handleSort={handleSort}
            SortIcon={SortIcon}
          />
        )}

        {activeTab === 'channels' && (
          <ChannelsTab channelData={CHANNEL_DATA} />
        )}

        {activeTab === 'performance' && (
          <PerformanceTab performanceData={PERFORMANCE_DATA} />
        )}

      </div>
    </div>
  )
}

// =============================================================================
// Sub-Components
// =============================================================================

function DashboardHeader({ isRefreshing, onRefresh }: { isRefreshing: boolean; onRefresh: () => void }) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 dark:text-white">
            Support Analytics Dashboard
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Real-time insights into customer support performance
          </p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 bg-green-50 dark:bg-green-900/30 px-4 py-2 rounded-lg">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
            <span className="text-sm font-semibold text-green-700 dark:text-green-300">Live Data</span>
          </div>
          <button
            onClick={onRefresh}
            disabled={isRefreshing}
            className="flex items-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} />
            <span className="text-sm font-medium hidden sm:inline">Refresh</span>
          </button>
        </div>
      </div>
    </div>
  )
}

function SummaryCards({ metrics }: { metrics: MetricCard[] }) {
  const colorMap: Record<string, string> = {
    blue: 'from-blue-500 to-blue-600',
    green: 'from-green-500 to-green-600',
    red: 'from-red-500 to-red-600',
    yellow: 'from-yellow-500 to-yellow-600',
    purple: 'from-purple-500 to-purple-600',
    cyan: 'from-cyan-500 to-cyan-600',
  }

  const bgColorMap: Record<string, string> = {
    blue: 'bg-blue-50 dark:bg-blue-900/20',
    green: 'bg-green-50 dark:bg-green-900/20',
    red: 'bg-red-50 dark:bg-red-900/20',
    yellow: 'bg-yellow-50 dark:bg-yellow-900/20',
    purple: 'bg-purple-50 dark:bg-purple-900/20',
    cyan: 'bg-cyan-50 dark:bg-cyan-900/20',
  }

  const textColorMap: Record<string, string> = {
    blue: 'text-blue-600 dark:text-blue-400',
    green: 'text-green-600 dark:text-green-400',
    red: 'text-red-600 dark:text-red-400',
    yellow: 'text-yellow-600 dark:text-yellow-400',
    purple: 'text-purple-600 dark:text-purple-400',
    cyan: 'text-cyan-600 dark:text-cyan-400',
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
      {metrics.map((metric) => (
        <div key={metric.id} className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-5 hover:shadow-xl transition-shadow">
          <div className="flex items-center justify-between mb-3">
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${colorMap[metric.color]} flex items-center justify-center shadow-md`}>
              <metric.icon className="w-5 h-5 text-white" />
            </div>
            <span className={`text-xs font-semibold px-2 py-1 rounded-full ${bgColorMap[metric.color]} ${textColorMap[metric.color]}`}>
              {metric.change > 0 ? '+' : ''}{metric.change}%
            </span>
          </div>
          <div className="space-y-1">
            <p className="text-xs text-gray-500 dark:text-gray-400 font-medium">{metric.label}</p>
            <p className="text-xl font-bold text-gray-900 dark:text-white">{metric.value}</p>
          </div>
        </div>
      ))}
    </div>
  )
}

function TabNavigation({ tabs, activeTab, setActiveTab }: {
  tabs: { id: TabType; label: string; icon: any }[]
  activeTab: TabType
  setActiveTab: (tab: TabType) => void
}) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-2">
      <div className="flex flex-wrap gap-2">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-2 px-4 py-3 rounded-xl text-sm font-medium transition-all flex-1 justify-center sm:flex-none sm:justify-start ${
              activeTab === tab.id
                ? 'bg-primary-600 text-white shadow-md'
                : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700'
            }`}
          >
            <tab.icon className="w-4 h-4" />
            <span>{tab.label}</span>
          </button>
        ))}
      </div>
    </div>
  )
}

function OverviewTab({ timeData, categoryData, sentimentData }: {
  timeData: typeof TIME_SERIES_DATA
  categoryData: typeof CATEGORY_DATA
  sentimentData: typeof SENTIMENT_DATA
}) {
  return (
    <div className="space-y-6">
      {/* Row 1: Time Series + Category */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
          <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
            <LineChart className="w-5 h-5 text-primary-600" />
            Tickets Over Time
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <ReLineChart data={timeData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="time" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="tickets" stroke="#3b82f6" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="resolved" stroke="#10b981" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="escalated" stroke="#ef4444" strokeWidth={2} dot={false} />
            </ReLineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
          <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
            <PieChart className="w-5 h-5 text-primary-600" />
            By Category
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <RePieChart>
              <Pie
                data={categoryData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {categoryData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </RePieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Row 2: Sentiment */}
      <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
          <Activity className="w-5 h-5 text-primary-600" />
          Sentiment Distribution
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <ReBarChart data={sentimentData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="name" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" />
            <Tooltip />
            <Bar dataKey="value" radius={[8, 8, 0, 0]}>
              {sentimentData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </ReBarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

function TicketsTab({ tickets, searchQuery, setSearchQuery, sortKey, sortDirection, handleSort, SortIcon }: {
  tickets: TicketRow[]
  searchQuery: string
  setSearchQuery: (q: string) => void
  sortKey: SortKey
  sortDirection: SortDirection
  handleSort: (key: SortKey) => void
  SortIcon: ({ column }: { column: SortKey }) => JSX.Element
}) {
  const getStatusBadge = (status: string) => {
    const styles: Record<string, string> = {
      open: 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300',
      processing: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300',
      resolved: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300',
      escalated: 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300',
    }
    return `px-3 py-1 rounded-full text-xs font-semibold ${styles[status]}`
  }

  const getPriorityBadge = (priority: string) => {
    const styles: Record<string, string> = {
      low: 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300',
      medium: 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300',
      high: 'bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-300',
      urgent: 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300',
    }
    return `px-2 py-1 rounded-full text-xs font-semibold ${styles[priority]}`
  }

  const getSentimentEmoji = (score: number) => {
    if (score > 0.7) return '😊'
    if (score > 0.3) return '😐'
    if (score > 0) return '😕'
    return '😠'
  }

  const getChannelIcon = (channel: string) => {
    switch (channel) {
      case 'Email': return <Mail className="w-4 h-4" />
      case 'WhatsApp': return <Phone className="w-4 h-4" />
      case 'Web Form': return <Globe className="w-4 h-4" />
      default: return <MessageSquare className="w-4 h-4" />
    }
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg overflow-hidden">
      {/* Search Bar */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-700">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="Search tickets by ID, customer, category, channel, or status..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-3 rounded-xl border border-gray-200 dark:border-gray-600 dark:bg-gray-700 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all"
          />
        </div>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
          Showing {tickets.length} of {SAMPLE_TICKS.length} tickets
        </p>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-50 dark:bg-gray-700/50">
            <tr>
              {(['id', 'customer', 'status', 'category', 'channel', 'priority', 'sentiment', 'created', 'responseTime'] as SortKey[]).map((key) => (
                <th
                  key={key}
                  onClick={() => handleSort(key)}
                  className="text-left py-3 px-4 text-xs font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wider cursor-pointer hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors select-none"
                >
                  <div className="flex items-center gap-1">
                    {key === 'id' ? 'Ticket' : key === 'customer' ? 'Customer' : key === 'responseTime' ? 'Response' : key.charAt(0).toUpperCase() + key.slice(1)}
                    <SortIcon column={key} />
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 dark:divide-gray-700">
            {tickets.map((ticket) => (
              <tr key={ticket.id} className="hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors">
                <td className="py-3 px-4 text-sm font-medium text-primary-600 dark:text-primary-400">{ticket.id}</td>
                <td className="py-3 px-4 text-sm text-gray-900 dark:text-gray-100">{ticket.customer}</td>
                <td className="py-3 px-4 text-sm">
                  <span className={getStatusBadge(ticket.status)}>{ticket.status}</span>
                </td>
                <td className="py-3 px-4 text-sm text-gray-700 dark:text-gray-300">{ticket.category}</td>
                <td className="py-3 px-4 text-sm">
                  <div className="flex items-center gap-2 text-gray-700 dark:text-gray-300">
                    {getChannelIcon(ticket.channel)}
                    {ticket.channel}
                  </div>
                </td>
                <td className="py-3 px-4 text-sm">
                  <span className={getPriorityBadge(ticket.priority)}>{ticket.priority}</span>
                </td>
                <td className="py-3 px-4 text-sm text-center">
                  <span title={`Sentiment: ${ticket.sentiment}`}>
                    {getSentimentEmoji(ticket.sentiment)}
                  </span>
                </td>
                <td className="py-3 px-4 text-sm text-gray-500 dark:text-gray-400">{ticket.created}</td>
                <td className="py-3 px-4 text-sm text-gray-500 dark:text-gray-400">{ticket.responseTime}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function ChannelsTab({ channelData }: { channelData: typeof CHANNEL_DATA }) {
  const channelColors: Record<string, string> = {
    Email: 'bg-blue-500',
    WhatsApp: 'bg-green-500',
    'Web Form': 'bg-purple-500',
  }

  return (
    <div className="space-y-6">
      {/* Channel Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {channelData.map((ch) => (
          <div key={ch.name} className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className={`w-12 h-12 rounded-xl ${channelColors[ch.name]} flex items-center justify-center`}>
                {ch.name === 'Email' ? <Mail className="w-6 h-6 text-white" /> :
                 ch.name === 'WhatsApp' ? <Phone className="w-6 h-6 text-white" /> :
                 <Globe className="w-6 h-6 text-white" />}
              </div>
              <h3 className="text-lg font-bold text-gray-900 dark:text-white">{ch.name}</h3>
            </div>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Total Tickets</span>
                <span className="text-sm font-semibold text-gray-900 dark:text-white">{ch.tickets}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Resolved</span>
                <span className="text-sm font-semibold text-green-600">{ch.resolved}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Avg Response</span>
                <span className="text-sm font-semibold text-gray-900 dark:text-white">{ch.avgResponse}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Sentiment</span>
                <span className="text-sm font-semibold text-gray-900 dark:text-white">{(ch.sentiment * 100).toFixed(0)}%</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Channel Comparison Chart */}
      <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-4">Channel Comparison</h3>
        <ResponsiveContainer width="100%" height={300}>
          <ReBarChart data={channelData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="name" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" />
            <Tooltip />
            <Legend />
            <Bar dataKey="tickets" fill="#3b82f6" name="Total" radius={[8, 8, 0, 0]} />
            <Bar dataKey="resolved" fill="#10b981" name="Resolved" radius={[8, 8, 0, 0]} />
          </ReBarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

function PerformanceTab({ performanceData }: { performanceData: typeof PERFORMANCE_DATA }) {
  return (
    <div className="space-y-6">
      {/* Response Time Trend */}
      <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
          <Clock className="w-5 h-5 text-primary-600" />
          Average Response Time (hours)
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <AreaChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="day" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" />
            <Tooltip />
            <Area type="monotone" dataKey="avgTime" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.2} strokeWidth={2} />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      {/* Customer Satisfaction */}
      <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
          <Users className="w-5 h-5 text-primary-600" />
          Customer Satisfaction Rate
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <AreaChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="day" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" domain={[0.7, 1]} />
            <Tooltip />
            <Area type="monotone" dataKey="satisfaction" stroke="#10b981" fill="#10b981" fillOpacity={0.2} strokeWidth={2} />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      {/* Escalation Rate */}
      <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6">
        <h3 className="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
          <AlertCircle className="w-5 h-5 text-primary-600" />
          Escalation Rate
        </h3>
        <ResponsiveContainer width="100%" height={250}>
          <ReBarChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="day" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" />
            <Tooltip />
            <Bar dataKey="escalation" fill="#ef4444" radius={[8, 8, 0, 0]} />
          </ReBarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
