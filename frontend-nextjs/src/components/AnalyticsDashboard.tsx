'use client'

import { useState, useEffect, useMemo } from 'react'
import {
  TrendingUp, TrendingDown, Activity, Users, Ticket, MessageSquare,
  Clock, CheckCircle, AlertCircle, Mail, Phone, Globe,
  Search, ChevronDown, ChevronUp, RefreshCw, BarChart3, PieChart,
  LineChart, Table2, LayoutDashboard, User, ArrowLeft,
  Menu, X, ExternalLink
} from 'lucide-react'
import {
  LineChart as ReLineChart, Line, BarChart as ReBarChart, Bar,
  PieChart as RePieChart, Pie, AreaChart, Area, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { getMetrics, getChannelMetrics, getAllTickets, getTicketsByEmail, getAllCustomers, getConversation } from '@/lib/api'

// =============================================================================
// Types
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
  customerEmail?: string
  status: 'open' | 'processing' | 'resolved' | 'escalated'
  category: string
  channel: string
  priority: 'low' | 'medium' | 'high' | 'urgent'
  sentiment: number
  created: string
  updated: string
  responseTime: string
  lastMessage?: string
  messages?: any[]
}

interface CustomerInfo {
  email: string
  name: string
  lastTicketId: string
  lastTicketDate: string
  ticketCount: number
}

type SortDirection = 'asc' | 'desc'
type SortKey = keyof TicketRow
type MainSection = 'dashboard' | 'tickets' | 'conversations'
type TabType = 'overview' | 'tickets' | 'channels' | 'performance'

// =============================================================================
// Sample Data
// =============================================================================

const SAMPLE_TICKS: TicketRow[] = [
  { id: 'TKT-2024-001', customer: 'John Smith', customerEmail: 'john@example.com', status: 'resolved', category: 'Technical', channel: 'Email', priority: 'medium', sentiment: 0.8, created: '2024-04-07 09:00', updated: '2024-04-07 10:30', responseTime: '1.5h', lastMessage: 'Issue resolved, thank you!' },
  { id: 'TKT-2024-002', customer: 'Sarah Johnson', customerEmail: 'sarah@example.com', status: 'processing', category: 'Billing', channel: 'WhatsApp', priority: 'high', sentiment: 0.3, created: '2024-04-07 10:15', updated: '2024-04-07 11:00', responseTime: '0.75h', lastMessage: 'Looking into your billing query...' },
  { id: 'TKT-2024-003', customer: 'Mike Davis', customerEmail: 'mike@example.com', status: 'open', category: 'Technical', channel: 'Web Form', priority: 'low', sentiment: 0.6, created: '2024-04-07 11:30', updated: '2024-04-07 11:30', responseTime: '-', lastMessage: 'Need help with API integration' },
  { id: 'TKT-2024-004', customer: 'Emily Brown', customerEmail: 'emily@example.com', status: 'resolved', category: 'Account', channel: 'Email', priority: 'medium', sentiment: 0.9, created: '2024-04-07 08:00', updated: '2024-04-07 09:45', responseTime: '1.75h', lastMessage: 'Account settings updated successfully' },
  { id: 'TKT-2024-005', customer: 'Alex Wilson', customerEmail: 'alex@example.com', status: 'escalated', category: 'Billing', channel: 'WhatsApp', priority: 'urgent', sentiment: -0.5, created: '2024-04-07 12:00', updated: '2024-04-07 12:15', responseTime: '0.25h', lastMessage: 'Escalated to billing team' },
  { id: 'TKT-2024-006', customer: 'Lisa Anderson', customerEmail: 'lisa@example.com', status: 'resolved', category: 'Technical', channel: 'Web Form', priority: 'medium', sentiment: 0.7, created: '2024-04-06 15:00', updated: '2024-04-06 16:30', responseTime: '1.5h', lastMessage: 'Technical issue resolved' },
  { id: 'TKT-2024-007', customer: 'David Martinez', customerEmail: 'david@example.com', status: 'processing', category: 'Feature', channel: 'Email', priority: 'low', sentiment: 0.4, created: '2024-04-06 14:00', updated: '2024-04-06 15:00', responseTime: '1h', lastMessage: 'Feature request noted' },
  { id: 'TKT-2024-008', customer: 'Rachel Lee', customerEmail: 'rachel@example.com', status: 'resolved', category: 'Account', channel: 'WhatsApp', priority: 'high', sentiment: 0.85, created: '2024-04-06 13:00', updated: '2024-04-06 14:00', responseTime: '1h', lastMessage: 'Account recovered' },
  { id: 'TKT-2024-009', customer: 'Tom Clark', customerEmail: 'tom@example.com', status: 'open', category: 'Bug', channel: 'Web Form', priority: 'medium', sentiment: 0.2, created: '2024-04-07 13:00', updated: '2024-04-07 13:00', responseTime: '-', lastMessage: 'Bug report submitted' },
  { id: 'TKT-2024-010', customer: 'Anna Taylor', customerEmail: 'anna@example.com', status: 'resolved', category: 'Technical', channel: 'Email', priority: 'low', sentiment: 0.95, created: '2024-04-06 10:00', updated: '2024-04-06 11:00', responseTime: '1h', lastMessage: 'All set, thanks!' },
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
  { name: 'Technical', value: 450, color: '#6366f1' },
  { name: 'Billing', value: 150, color: '#f59e0b' },
  { name: 'Account', value: 200, color: '#22c55e' },
  { name: 'Feature', value: 100, color: '#06b6d4' },
  { name: 'Bug', value: 100, color: '#ef4444' },
]

const SENTIMENT_DATA = [
  { name: 'Very Positive', value: 150, color: '#22c55e' },
  { name: 'Positive', value: 350, color: '#4ade80' },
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
// Chart Tooltip Component (Dark Theme)
// =============================================================================

const DarkTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-surface-800 border border-surface-600 rounded-lg p-3 shadow-xl">
        <p className="text-xs font-semibold text-gray-200 mb-2">{label}</p>
        {payload.map((entry: any, idx: number) => (
          <p key={idx} className="text-xs" style={{ color: entry.color }}>
            {entry.name}: <span className="font-semibold">{entry.value}</span>
          </p>
        ))}
      </div>
    )
  }
  return null
}

// =============================================================================
// Main Dashboard Component
// =============================================================================

export default function AnalyticsDashboard() {
  const [activeSection, setActiveSection] = useState<MainSection>('dashboard')
  const [activeTab, setActiveTab] = useState<TabType>('overview')
  const [searchQuery, setSearchQuery] = useState('')
  const [sortKey, setSortKey] = useState<SortKey>('created')
  const [sortDirection, setSortDirection] = useState<SortDirection>('desc')
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [metrics, setMetrics] = useState<MetricCard[]>([])
  const [liveTickets, setLiveTickets] = useState<TicketRow[]>([])
  const [loading, setLoading] = useState(true)
  const [sidebarOpen, setSidebarOpen] = useState(false)

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    setLoading(true)
    try {
      console.log('🔄 Fetching live data from API...')
      const [metricsData, , ticketsData] = await Promise.all([
        getMetrics(),
        getChannelMetrics(),
        getAllTickets()
      ])

      setMetrics([
        { id: 'total', label: 'Total Tickets', value: metricsData.total_tickets, change: 12.5, icon: Ticket, color: 'brand' },
        { id: 'customers', label: 'Active Customers', value: metricsData.total_customers, change: 6.8, icon: Users, color: 'cyan' },
        { id: 'conversations', label: 'Conversations', value: metricsData.total_conversations, change: 15.2, icon: MessageSquare, color: 'purple' },
        { id: 'response', label: 'Avg Response', value: `${(metricsData.avg_response_time_ms / 1000).toFixed(1)}s`, change: -15.0, icon: Clock, color: 'yellow' },
        { id: 'satisfaction', label: 'Satisfaction', value: `${(metricsData.customer_satisfaction * 100).toFixed(0)}%`, change: 3.1, icon: CheckCircle, color: 'green' },
        { id: 'escalation', label: 'Escalation Rate', value: `${(metricsData.escalation_rate * 100).toFixed(1)}%`, change: -5.3, icon: AlertCircle, color: 'red' },
      ])

      const transformedTickets = ticketsData.tickets.map((ticket: any) => ({
        id: ticket.ticket_id,
        customer: ticket.customer_name || ticket.customer_email || 'Unknown',
        customerEmail: ticket.customer_email,
        status: ticket.status as TicketRow['status'],
        category: ticket.category || 'General',
        channel: (ticket.source_channel || ticket.channel || 'web_form').replace('_', ' '),
        priority: (ticket.priority as TicketRow['priority']) || 'medium',
        sentiment: 0.5,
        created: ticket.created_at ? new Date(ticket.created_at).toLocaleString() : 'Unknown',
        updated: ticket.created_at ? new Date(ticket.created_at).toLocaleString() : 'Unknown',
        responseTime: ticket.messages && ticket.messages.length >= 2
          ? `${Math.round((new Date(ticket.messages[1].created_at).getTime() - new Date(ticket.messages[0].created_at).getTime()) / 3600000 * 10) / 10}h`
          : '-',
        lastMessage: ticket.messages && ticket.messages.length > 0
          ? ticket.messages[ticket.messages.length - 1].content.substring(0, 80) + '...'
          : 'No messages yet',
        messages: ticket.messages || [],
      }))

      setLiveTickets(transformedTickets)
    } catch (error) {
      console.error('❌ Failed to load dashboard data:', error)
      setMetrics([
        { id: 'total', label: 'Total Tickets', value: 1247, change: 12.5, icon: Ticket, color: 'brand' },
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

  const filteredTickets = useMemo(() => {
    let filtered = [...liveTickets]
    if (searchQuery) {
      const q = searchQuery.toLowerCase()
      filtered = filtered.filter(t =>
        t.id.toLowerCase().includes(q) || t.customer.toLowerCase().includes(q) ||
        t.category.toLowerCase().includes(q) || t.channel.toLowerCase().includes(q) ||
        t.status.toLowerCase().includes(q)
      )
    }
    filtered.sort((a, b) => {
      const aVal = a[sortKey], bVal = b[sortKey]
      if (typeof aVal === 'string' && typeof bVal === 'string') return sortDirection === 'asc' ? aVal.localeCompare(bVal) : bVal.localeCompare(aVal)
      if (typeof aVal === 'number' && typeof bVal === 'number') return sortDirection === 'asc' ? aVal - bVal : bVal - aVal
      return 0
    })
    return filtered
  }, [searchQuery, sortKey, sortDirection, liveTickets])

  const handleSort = (key: SortKey) => {
    if (sortKey === key) setSortDirection(prev => prev === 'asc' ? 'desc' : 'asc')
    else { setSortKey(key); setSortDirection('asc') }
  }

  const SortIcon = ({ column }: { column: SortKey }) => {
    if (sortKey !== column) return <ChevronDown className="w-3.5 h-3.5 opacity-30" />
    return sortDirection === 'asc' ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-surface-950 flex items-center justify-center">
        <div className="text-center">
          <div className="relative inline-block mb-4">
            <div className="w-16 h-16 border-4 border-surface-700 border-t-brand-500 rounded-full animate-spin" />
            <div className="absolute inset-2 border-2 border-surface-700 border-b-brand-400 rounded-full animate-spin" style={{ animationDirection: 'reverse', animationDuration: '0.8s' }} />
          </div>
          <p className="text-lg font-semibold text-gray-200 mb-1">Loading live data...</p>
          <p className="text-sm text-gray-500">Connecting to PostgreSQL</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-surface-950 flex">
      {/* Mobile overlay */}
      {sidebarOpen && <div className="fixed inset-0 bg-black/60 z-40 lg:hidden" onClick={() => setSidebarOpen(false)} />}

      {/* Sidebar */}
      <DashboardSidebar
        activeSection={activeSection}
        setActiveSection={(s) => { setActiveSection(s); setSidebarOpen(false) }}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-h-screen lg:ml-64">
        {/* Mobile header */}
        <div className="lg:hidden sticky top-0 z-30 bg-surface-950/80 backdrop-blur-xl border-b border-surface-700/50 p-4 flex items-center">
          <button onClick={() => setSidebarOpen(true)} className="p-2 rounded-lg text-gray-400 hover:bg-surface-800/50 transition-colors">
            <Menu className="w-5 h-5" />
          </button>
          <h1 className="ml-3 text-base font-semibold text-gray-100">
            {activeSection === 'dashboard' ? 'Dashboard' : activeSection === 'tickets' ? 'Tickets' : 'Conversations'}
          </h1>
        </div>

        <div className="flex-1 p-4 sm:p-6 lg:p-8">
          {activeSection === 'dashboard' && (
            <DashboardContent
              activeTab={activeTab} setActiveTab={setActiveTab}
              searchQuery={searchQuery} setSearchQuery={setSearchQuery}
              sortKey={sortKey} sortDirection={sortDirection} handleSort={handleSort} SortIcon={SortIcon}
              filteredTickets={filteredTickets} metrics={metrics}
              isRefreshing={isRefreshing} onRefresh={loadMetrics}
            />
          )}
          {activeSection === 'tickets' && <TicketsSection allTickets={liveTickets} />}
          {activeSection === 'conversations' && <ConversationsSection allTickets={liveTickets} />}
        </div>
      </div>
    </div>
  )
}

// =============================================================================
// Sidebar
// =============================================================================

function DashboardSidebar({ activeSection, setActiveSection, isOpen, onClose }: {
  activeSection: MainSection; setActiveSection: (s: MainSection) => void; isOpen: boolean; onClose: () => void
}) {
  const menuItems: { id: MainSection; label: string; icon: any; desc: string }[] = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard, desc: 'Overview & analytics' },
    { id: 'tickets', label: 'Tickets', icon: Ticket, desc: 'Track your tickets' },
    { id: 'conversations', label: 'Conversations', icon: MessageSquare, desc: 'Customer conversations' },
  ]

  return (
    <aside className={`fixed lg:static inset-y-0 left-0 z-50 w-64 bg-surface-900 border-r border-surface-700/50 transform transition-transform duration-200 ease-in-out ${isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
      <div className="flex flex-col h-full">
        <div className="p-5 border-b border-surface-700/50">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center shadow-lg shadow-brand-500/20">
                <Activity className="w-4 h-4 text-white" />
              </div>
              <div>
                <h2 className="text-sm font-bold text-gray-100">Analytics</h2>
                <p className="text-[10px] text-gray-500">Customer Success FTE</p>
              </div>
            </div>
            <button onClick={onClose} className="lg:hidden p-1 rounded-lg text-gray-400 hover:bg-surface-800/50">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {menuItems.map((item) => (
            <button
              key={item.id}
              onClick={() => setActiveSection(item.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all ${
                activeSection === item.id
                  ? 'bg-brand-500/10 text-brand-400 border border-brand-500/20'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-surface-800/50'
              }`}
            >
              <item.icon className="w-4 h-4 flex-shrink-0" />
              <div className="text-left">
                <p className="text-sm font-medium">{item.label}</p>
                <p className="text-[10px] opacity-60">{item.desc}</p>
              </div>
            </button>
          ))}
        </nav>

        <div className="p-3 border-t border-surface-700/50">
          <div className="flex items-center gap-2 px-3 py-2">
            <div className="w-1.5 h-1.5 bg-success-500 rounded-full animate-pulse" />
            <span className="text-[10px] text-gray-500">Live Data Connected</span>
          </div>
        </div>
      </div>
    </aside>
  )
}

// =============================================================================
// Overview Tab
// =============================================================================

function OverviewTab({ timeData, categoryData, sentimentData }: { timeData: any; categoryData: any; sentimentData: any }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
          <h3 className="text-base font-bold text-gray-100 mb-4 flex items-center gap-2">
            <LineChart className="w-4 h-4 text-brand-400" />
            Tickets Over Time
          </h3>
          <ResponsiveContainer width="100%" height={280}>
            <ReLineChart data={timeData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="time" stroke="#475569" fontSize={11} />
              <YAxis stroke="#475569" fontSize={11} />
              <Tooltip content={<DarkTooltip />} />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Line type="monotone" dataKey="tickets" stroke="#6366f1" strokeWidth={2} dot={false} name="Tickets" />
              <Line type="monotone" dataKey="resolved" stroke="#22c55e" strokeWidth={2} dot={false} name="Resolved" />
              <Line type="monotone" dataKey="escalated" stroke="#ef4444" strokeWidth={2} dot={false} name="Escalated" />
            </ReLineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
          <h3 className="text-base font-bold text-gray-100 mb-4 flex items-center gap-2">
            <PieChart className="w-4 h-4 text-brand-400" />
            By Category
          </h3>
          <ResponsiveContainer width="100%" height={280}>
            <RePieChart>
              <Pie data={categoryData} cx="50%" cy="50%" labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80} fill="#8884d8" dataKey="value">
                {categoryData.map((entry: any, index: number) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip content={<DarkTooltip />} />
            </RePieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <h3 className="text-base font-bold text-gray-100 mb-4 flex items-center gap-2">
          <Activity className="w-4 h-4 text-brand-400" />
          Sentiment Distribution
        </h3>
        <ResponsiveContainer width="100%" height={240}>
          <ReBarChart data={sentimentData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="name" stroke="#475569" fontSize={11} />
            <YAxis stroke="#475569" fontSize={11} />
            <Tooltip content={<DarkTooltip />} />
            <Bar dataKey="value" radius={[6, 6, 0, 0]}>
              {sentimentData.map((entry: any, index: number) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </ReBarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

// =============================================================================
// Tickets Tab
// =============================================================================

function TicketsTab({ tickets, searchQuery, setSearchQuery, sortKey, sortDirection, handleSort, SortIcon }: any) {
  const getStatusBadge = (status: string) => {
    const s: Record<string, string> = {
      open: 'bg-info-500/10 text-info-400 border border-info-500/20',
      processing: 'bg-warning-500/10 text-warning-400 border border-warning-500/20',
      resolved: 'bg-success-500/10 text-success-400 border border-success-500/20',
      escalated: 'bg-error-500/10 text-error-400 border border-error-500/20',
    }
    return `px-2 py-0.5 rounded-full text-[10px] font-semibold ${s[status]}`
  }

  const getPriorityBadge = (priority: string) => {
    const s: Record<string, string> = {
      low: 'bg-surface-700/50 text-gray-400',
      medium: 'bg-info-500/10 text-info-400',
      high: 'bg-warning-500/10 text-warning-400',
      urgent: 'bg-error-500/10 text-error-400',
    }
    return `px-1.5 py-0.5 rounded-full text-[10px] font-semibold ${s[priority]}`
  }

  const getSentimentEmoji = (score: number) => {
    if (score > 0.7) return '😊'
    if (score > 0.3) return '😐'
    if (score > 0) return '😕'
    return '😠'
  }

  const getChannelIcon = (channel: string) => {
    switch (channel) {
      case 'Email': return <Mail className="w-3.5 h-3.5" />
      case 'WhatsApp': return <Phone className="w-3.5 h-3.5" />
      case 'Web Form': return <Globe className="w-3.5 h-3.5" />
      default: return <MessageSquare className="w-3.5 h-3.5" />
    }
  }

  return (
    <div className="bg-surface-900 border border-surface-700/50 rounded-2xl shadow-xl overflow-hidden">
      {/* Search */}
      <div className="p-4 border-b border-surface-700/50">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
          <input type="text" placeholder="Search tickets..." value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)}
            className="input-base w-full pl-10 pr-4 py-2.5 text-sm" />
        </div>
        <p className="text-xs text-gray-500 mt-2">Showing {tickets.length} tickets</p>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-surface-800/50">
            <tr>
              {(['id', 'customer', 'status', 'category', 'channel', 'priority', 'sentiment', 'created', 'responseTime'] as SortKey[]).map((key) => (
                <th key={key} onClick={() => handleSort(key)}
                  className="text-left py-3 px-4 text-[10px] font-semibold text-gray-400 uppercase tracking-wider cursor-pointer hover:text-gray-200 hover:bg-surface-700/30 transition-colors select-none">
                  <div className="flex items-center gap-1">
                    {key === 'id' ? 'Ticket' : key === 'responseTime' ? 'Response' : key.charAt(0).toUpperCase() + key.slice(1)}
                    <SortIcon column={key} />
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-surface-700/30">
            {tickets.map((ticket: TicketRow) => (
              <tr key={ticket.id} className="hover:bg-surface-800/30 transition-colors">
                <td className="py-2.5 px-4 text-xs font-medium text-brand-400">{ticket.id}</td>
                <td className="py-2.5 px-4 text-xs text-gray-300">{ticket.customer}</td>
                <td className="py-2.5 px-4 text-xs"><span className={getStatusBadge(ticket.status)}>{ticket.status}</span></td>
                <td className="py-2.5 px-4 text-xs text-gray-400">{ticket.category}</td>
                <td className="py-2.5 px-4 text-xs text-gray-400"><div className="flex items-center gap-1">{getChannelIcon(ticket.channel)}{ticket.channel}</div></td>
                <td className="py-2.5 px-4 text-xs"><span className={getPriorityBadge(ticket.priority)}>{ticket.priority}</span></td>
                <td className="py-2.5 px-4 text-xs text-center">{getSentimentEmoji(ticket.sentiment)}</td>
                <td className="py-2.5 px-4 text-xs text-gray-500">{ticket.created}</td>
                <td className="py-2.5 px-4 text-xs text-gray-500">{ticket.responseTime}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

// =============================================================================
// Channels Tab
// =============================================================================

function ChannelsTab({ channelData }: { channelData: any }) {
  const colors: Record<string, string> = {
    Email: 'from-info-500 to-info-600',
    WhatsApp: 'from-success-500 to-success-600',
    'Web Form': 'from-purple-500 to-purple-600',
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {channelData.map((ch: any) => (
          <div key={ch.name} className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl hover:border-surface-600/50 transition-all">
            <div className="flex items-center gap-3 mb-4">
              <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${colors[ch.name]} flex items-center justify-center shadow-lg`}>
                {ch.name === 'Email' ? <Mail className="w-5 h-5 text-white" /> :
                 ch.name === 'WhatsApp' ? <Phone className="w-5 h-5 text-white" /> :
                 <Globe className="w-5 h-5 text-white" />}
              </div>
              <h3 className="text-base font-bold text-gray-100">{ch.name}</h3>
            </div>
            <div className="space-y-2.5">
              {[
                { label: 'Total Tickets', value: ch.tickets },
                { label: 'Resolved', value: ch.resolved, color: 'text-success-400' },
                { label: 'Avg Response', value: ch.avgResponse },
                { label: 'Sentiment', value: `${(ch.sentiment * 100).toFixed(0)}%` },
              ].map((row: any, i: number) => (
                <div key={i} className="flex justify-between">
                  <span className="text-xs text-gray-500">{row.label}</span>
                  <span className={`text-xs font-semibold ${row.color || 'text-gray-200'}`}>{row.value}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <h3 className="text-base font-bold text-gray-100 mb-4">Channel Comparison</h3>
        <ResponsiveContainer width="100%" height={280}>
          <ReBarChart data={channelData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="name" stroke="#475569" fontSize={11} />
            <YAxis stroke="#475569" fontSize={11} />
            <Tooltip content={<DarkTooltip />} />
            <Legend wrapperStyle={{ fontSize: '12px' }} />
            <Bar dataKey="tickets" fill="#6366f1" name="Total" radius={[6, 6, 0, 0]} />
            <Bar dataKey="resolved" fill="#22c55e" name="Resolved" radius={[6, 6, 0, 0]} />
          </ReBarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

// =============================================================================
// Performance Tab
// =============================================================================

function PerformanceTab({ performanceData }: { performanceData: any }) {
  return (
    <div className="space-y-6">
      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <h3 className="text-base font-bold text-gray-100 mb-4 flex items-center gap-2">
          <Clock className="w-4 h-4 text-brand-400" />
          Avg Response Time (hours)
        </h3>
        <ResponsiveContainer width="100%" height={240}>
          <AreaChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="day" stroke="#475569" fontSize={11} />
            <YAxis stroke="#475569" fontSize={11} />
            <Tooltip content={<DarkTooltip />} />
            <Area type="monotone" dataKey="avgTime" stroke="#6366f1" fill="#6366f1" fillOpacity={0.15} strokeWidth={2} />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <h3 className="text-base font-bold text-gray-100 mb-4 flex items-center gap-2">
          <Users className="w-4 h-4 text-brand-400" />
          Customer Satisfaction
        </h3>
        <ResponsiveContainer width="100%" height={240}>
          <AreaChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="day" stroke="#475569" fontSize={11} />
            <YAxis stroke="#475569" fontSize={11} domain={[0.7, 1]} />
            <Tooltip content={<DarkTooltip />} />
            <Area type="monotone" dataKey="satisfaction" stroke="#22c55e" fill="#22c55e" fillOpacity={0.15} strokeWidth={2} />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <h3 className="text-base font-bold text-gray-100 mb-4 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-brand-400" />
          Escalation Rate
        </h3>
        <ResponsiveContainer width="100%" height={240}>
          <ReBarChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="day" stroke="#475569" fontSize={11} />
            <YAxis stroke="#475569" fontSize={11} />
            <Tooltip content={<DarkTooltip />} />
            <Bar dataKey="escalation" fill="#ef4444" radius={[6, 6, 0, 0]} />
          </ReBarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

// =============================================================================
// Dashboard Content (4 Tabs)
// =============================================================================

function DashboardContent({ activeTab, setActiveTab, searchQuery, setSearchQuery, sortKey, sortDirection, handleSort, SortIcon, filteredTickets, metrics, isRefreshing, onRefresh }: any) {
  const tabs: { id: TabType; label: string; icon: any }[] = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'tickets', label: 'Tickets', icon: Table2 },
    { id: 'channels', label: 'Channels', icon: MessageSquare },
    { id: 'performance', label: 'Performance', icon: TrendingUp },
  ]

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-100">Support Analytics</h1>
            <p className="text-sm text-gray-400 mt-1">Real-time insights into customer support</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 bg-success-500/10 border border-success-500/20 px-3 py-1.5 rounded-lg">
              <div className="w-1.5 h-1.5 bg-success-500 rounded-full animate-pulse" />
              <span className="text-xs font-semibold text-success-400">Live</span>
            </div>
            <button onClick={onRefresh} disabled={isRefreshing} className="flex items-center gap-1.5 px-3 py-1.5 bg-surface-800 border border-surface-700/50 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-surface-700/50 transition-all text-xs disabled:opacity-50">
              <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin' : ''}`} />
              Refresh
            </button>
          </div>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {metrics.map((m: MetricCard) => (
          <div key={m.id} className="bg-surface-900 border border-surface-700/50 rounded-xl p-4 hover:border-surface-600/50 transition-all group">
            <div className="flex items-center justify-between mb-3">
              <div className={`w-9 h-9 rounded-lg flex items-center justify-center ${
                m.color === 'brand' ? 'bg-brand-500/10' :
                m.color === 'green' ? 'bg-success-500/10' :
                m.color === 'red' ? 'bg-error-500/10' :
                m.color === 'yellow' ? 'bg-warning-500/10' :
                m.color === 'purple' ? 'bg-purple-500/10' :
                'bg-cyan-500/10'
              }`}>
                <m.icon className={`w-4 h-4 ${
                  m.color === 'brand' ? 'text-brand-400' :
                  m.color === 'green' ? 'text-success-400' :
                  m.color === 'red' ? 'text-error-400' :
                  m.color === 'yellow' ? 'text-warning-400' :
                  m.color === 'purple' ? 'text-purple-400' :
                  'text-cyan-400'
                }`} />
              </div>
              <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded-full ${m.change > 0 ? 'text-success-400 bg-success-500/10' : 'text-error-400 bg-error-500/10'}`}>
                {m.change > 0 ? '+' : ''}{m.change}%
              </span>
            </div>
            <p className="text-[10px] text-gray-500 font-medium mb-0.5">{m.label}</p>
            <p className="text-lg font-bold text-gray-100">{m.value}</p>
          </div>
        ))}
      </div>

      {/* Tabs */}
      <div className="bg-surface-900 border border-surface-700/50 rounded-xl p-1.5">
        <div className="flex gap-1 overflow-x-auto">
          {tabs.map((tab: any) => (
            <button key={tab.id} onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium transition-all flex-1 justify-center whitespace-nowrap ${
                activeTab === tab.id ? 'bg-brand-500 text-white shadow-md' : 'text-gray-400 hover:text-gray-200 hover:bg-surface-800/50'
              }`}>
              <tab.icon className="w-3.5 h-3.5" />
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && <OverviewTab timeData={TIME_SERIES_DATA} categoryData={CATEGORY_DATA} sentimentData={SENTIMENT_DATA} />}
      {activeTab === 'tickets' && <TicketsTab tickets={filteredTickets} searchQuery={searchQuery} setSearchQuery={setSearchQuery} sortKey={sortKey} sortDirection={sortDirection} handleSort={handleSort} SortIcon={SortIcon} />}
      {activeTab === 'channels' && <ChannelsTab channelData={CHANNEL_DATA} />}
      {activeTab === 'performance' && <PerformanceTab performanceData={PERFORMANCE_DATA} />}
    </div>
  )
}

// =============================================================================
// Tickets Section (Standalone)
// =============================================================================

function TicketsSection({ allTickets }: { allTickets: TicketRow[] }) {
  const [email, setEmail] = useState('')
  const [searchedTickets, setSearchedTickets] = useState<TicketRow[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [hasSearched, setHasSearched] = useState(false)

  const handleTrack = async () => {
    if (!email.trim() || !email.includes('@')) { setError('Please enter a valid email'); return }
    setError(''); setLoading(true); setHasSearched(true)
    try {
      const data = await getTicketsByEmail(email.trim())
      const transformed = data.tickets.map((t: any) => ({
        id: t.ticket_id, customer: t.customer_name || t.customer_email || 'Unknown', customerEmail: t.customer_email,
        status: t.status as TicketRow['status'], category: t.category || 'General',
        channel: (t.source_channel || t.channel || 'web_form').replace('_', ' '),
        priority: (t.priority as TicketRow['priority']) || 'medium', sentiment: 0.5,
        created: t.created_at ? new Date(t.created_at).toLocaleString() : 'Unknown',
        updated: t.created_at ? new Date(t.created_at).toLocaleString() : 'Unknown',
        responseTime: t.messages && t.messages.length >= 2 ? `${Math.round((new Date(t.messages[1].created_at).getTime() - new Date(t.messages[0].created_at).getTime()) / 3600000 * 10) / 10}h` : '-',
        lastMessage: t.messages?.[t.messages.length - 1]?.content?.substring(0, 80) || '',
        messages: t.messages || [],
      }))
      setSearchedTickets(transformed)
    } catch {
      const filtered = allTickets.filter(t => t.customerEmail?.toLowerCase().includes(email.toLowerCase()) || t.customer.toLowerCase().includes(email.toLowerCase()))
      setSearchedTickets(filtered)
    } finally { setLoading(false) }
  }

  const getStatusBadge = (s: string) => {
    const st: Record<string, string> = { open: 'bg-info-500/10 text-info-400 border border-info-500/20', processing: 'bg-warning-500/10 text-warning-400 border border-warning-500/20', resolved: 'bg-success-500/10 text-success-400 border border-success-500/20', escalated: 'bg-error-500/10 text-error-400 border border-error-500/20' }
    return `px-2 py-0.5 rounded-full text-[10px] font-semibold ${st[s]}`
  }

  const getChannelIcon = (ch: string) => {
    switch (ch) { case 'Email': return <Mail className="w-3.5 h-3.5" />; case 'WhatsApp': return <Phone className="w-3.5 h-3.5" />; case 'Web Form': return <Globe className="w-3.5 h-3.5" />; default: return <MessageSquare className="w-3.5 h-3.5" /> }
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center shadow-lg">
            <Ticket className="w-6 h-6 text-white" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-gray-100">Track Your Tickets</h2>
            <p className="text-sm text-gray-400">Enter your email to view all tickets</p>
          </div>
        </div>
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
            <input type="email" value={email} onChange={(e) => { setEmail(e.target.value); setError('') }}
              onKeyDown={(e) => e.key === 'Enter' && handleTrack()}
              placeholder="Enter your email address..." className="input-base w-full pl-10 pr-4 py-3 text-sm" />
          </div>
          <button onClick={handleTrack} disabled={loading}
            className="button-primary px-6 py-3 disabled:opacity-50 flex items-center justify-center gap-2 whitespace-nowrap text-sm ripple">
            {loading ? <><RefreshCw className="w-4 h-4 animate-spin" /> Searching...</> : <><Search className="w-4 h-4" /> Track</>}
          </button>
        </div>
        {error && <p className="text-xs text-error-400 mt-2">{error}</p>}
      </div>

      {/* Results */}
      {hasSearched && (
        loading ? (
          <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-12 text-center shadow-xl">
            <RefreshCw className="w-10 h-10 animate-spin text-brand-400 mx-auto mb-4" />
            <p className="text-gray-400 text-sm">Fetching tickets...</p>
          </div>
        ) : searchedTickets.length === 0 ? (
          <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-12 text-center shadow-xl">
            <Ticket className="w-16 h-16 text-gray-600 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-300 mb-2">No Tickets Found</h3>
            <p className="text-gray-500 text-sm">No tickets found for <strong className="text-gray-300">{email}</strong></p>
          </div>
        ) : (
          <div>
            <p className="text-sm text-gray-400 mb-4">Found <strong className="text-gray-200">{searchedTickets.length}</strong> ticket(s) for <strong className="text-gray-200">{email}</strong></p>
            <div className="space-y-3">
              {searchedTickets.map((t) => (
                <div key={t.id} className="bg-surface-900 border border-surface-700/50 rounded-xl p-5 hover:border-surface-600/50 transition-all shadow-lg">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="flex-1 space-y-2">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-sm font-semibold text-brand-400">{t.id}</span>
                        <span className={getStatusBadge(t.status)}>{t.status}</span>
                        <span className={`px-1.5 py-0.5 rounded-full text-[10px] font-semibold ${t.priority === 'urgent' ? 'bg-error-500/10 text-error-400' : t.priority === 'high' ? 'bg-warning-500/10 text-warning-400' : t.priority === 'medium' ? 'bg-info-500/10 text-info-400' : 'bg-surface-700/50 text-gray-400'}`}>{t.priority}</span>
                      </div>
                      <p className="text-sm text-gray-400 line-clamp-2">{t.lastMessage}</p>
                      <div className="flex items-center gap-4 text-xs text-gray-500">
                        <span className="flex items-center gap-1">{getChannelIcon(t.channel)}{t.channel}</span>
                        <span>📅 {t.created}</span>
                        <span>⏱ {t.responseTime}</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )
      )}

      {/* Demo Cards */}
      {!hasSearched && (
        <div className="space-y-3">
          <h3 className="text-lg font-bold text-gray-100">Recent Tickets</h3>
          {SAMPLE_TICKS.slice(0, 5).map((t) => (
            <div key={t.id} className="bg-surface-900 border border-surface-700/50 rounded-xl p-5 hover:border-surface-600/50 transition-all shadow-lg">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex-1 space-y-2">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-sm font-semibold text-brand-400">{t.id}</span>
                    <span className={getStatusBadge(t.status)}>{t.status}</span>
                  </div>
                  <p className="text-sm text-gray-400 line-clamp-2">{t.lastMessage}</p>
                  <div className="flex items-center gap-4 text-xs text-gray-500">
                    <span>👤 {t.customer}</span>
                    <span>📅 {t.created}</span>
                    <span className="flex items-center gap-1">{getChannelIcon(t.channel)}{t.channel}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

// =============================================================================
// Conversations Section
// =============================================================================

function ConversationsSection({ allTickets }: { allTickets: TicketRow[] }) {
  const [customers, setCustomers] = useState<CustomerInfo[]>([])
  const [selectedCustomer, setSelectedCustomer] = useState<CustomerInfo | null>(null)
  const [conversations, setConversations] = useState<TicketRow[]>([])
  const [selectedTicket, setSelectedTicket] = useState<TicketRow | null>(null)
  const [loading, setLoading] = useState(false)
  const [chatMessages, setChatMessages] = useState<any[]>([])
  const [loadingChat, setLoadingChat] = useState(false)

  useEffect(() => { loadCustomers() }, [])

  const loadCustomers = async () => {
    setLoading(true)
    try {
      const data = await getAllCustomers()
      setCustomers(data.customers)
    } catch {
      const m = new Map<string, CustomerInfo>()
      allTickets.forEach(t => {
        const email = t.customerEmail || `${t.customer.toLowerCase().replace(/\s/g, '.')}@example.com`
        if (m.has(email)) m.get(email)!.ticketCount += 1
        else m.set(email, { email, name: t.customer, lastTicketId: t.id, lastTicketDate: t.created, ticketCount: 1 })
      })
      setCustomers(Array.from(m.values()))
    } finally { setLoading(false) }
  }

  const handleSelectCustomer = async (c: CustomerInfo) => {
    setSelectedCustomer(c); setSelectedTicket(null); setChatMessages([]); setLoading(true)
    try {
      const data = await getTicketsByEmail(c.email)
      const transformed = data.tickets.map((t: any) => ({
        id: t.ticket_id, customer: t.customer_name || t.customer_email || c.name, customerEmail: t.customer_email || c.email,
        status: t.status as TicketRow['status'], category: t.category || 'General',
        channel: (t.source_channel || t.channel || 'web_form').replace('_', ' '),
        priority: (t.priority as TicketRow['priority']) || 'medium', sentiment: 0.5,
        created: t.created_at ? new Date(t.created_at).toLocaleString() : 'Unknown',
        updated: t.created_at ? new Date(t.created_at).toLocaleString() : 'Unknown',
        responseTime: '-',
        lastMessage: t.messages?.[t.messages.length - 1]?.content || '',
        messages: t.messages || [],
      }))
      setConversations(transformed)
    } catch {
      setConversations(allTickets.filter(t => t.customerEmail?.toLowerCase() === c.email.toLowerCase() || t.customer.toLowerCase() === c.name.toLowerCase()))
    } finally { setLoading(false) }
  }

  const handleViewConversation = async (t: TicketRow) => {
    setSelectedTicket(t); setLoadingChat(true)
    try { const data = await getConversation(t.id); setChatMessages(data.messages || []) }
    catch { setChatMessages(t.messages || []) }
    finally { setLoadingChat(false) }
  }

  const getStatusBadge = (s: string) => {
    const st: Record<string, string> = { open: 'bg-info-500/10 text-info-400 border border-info-500/20', processing: 'bg-warning-500/10 text-warning-400 border border-warning-500/20', resolved: 'bg-success-500/10 text-success-400 border border-success-500/20', escalated: 'bg-error-500/10 text-error-400 border border-error-500/20' }
    return `px-2 py-0.5 rounded-full text-[10px] font-semibold ${st[s]}`
  }

  const getSentimentEmoji = (sc: number) => sc > 0.7 ? '😊' : sc > 0.3 ? '😐' : sc > 0 ? '😕' : '😠'

  // Chat view
  if (selectedTicket) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-4 mb-6 shadow-xl">
          <button onClick={() => { setSelectedTicket(null); setChatMessages([]) }} className="flex items-center gap-2 text-gray-400 hover:text-gray-200 transition-colors mb-3 text-sm">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to conversations
          </button>
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-gray-100">{selectedTicket.id}</h3>
              <p className="text-xs text-gray-500">{selectedTicket.customer} • {selectedTicket.customerEmail}</p>
            </div>
            <span className={getStatusBadge(selectedTicket.status)}>{selectedTicket.status}</span>
          </div>
        </div>

        <div className="bg-surface-900 border border-surface-700/50 rounded-2xl shadow-xl overflow-hidden">
          {loadingChat ? (
            <div className="p-12 text-center"><RefreshCw className="w-8 h-8 animate-spin text-brand-400 mx-auto mb-3" /><p className="text-gray-400 text-sm">Loading conversation...</p></div>
          ) : chatMessages.length === 0 ? (
            <div className="p-12 text-center"><MessageSquare className="w-16 h-16 text-gray-600 mx-auto mb-3" /><p className="text-gray-500 text-sm">No messages</p></div>
          ) : (
            <div className="p-6 space-y-4 max-h-[600px] overflow-y-auto">
              {chatMessages.map((msg, idx) => {
                const isUser = msg.role === 'customer' || msg.direction === 'inbound'
                return (
                  <div key={idx} className={`flex ${isUser ? 'justify-start' : 'justify-end'}`}>
                    <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${isUser ? 'bg-surface-800 border border-surface-700/50 text-gray-300 rounded-tl-sm' : 'bg-brand-500/20 border border-brand-500/30 text-gray-200 rounded-tr-sm'}`}>
                      <div className="flex items-center gap-2 mb-1.5">
                        <span className={`text-[10px] font-semibold ${isUser ? 'text-gray-500' : 'text-brand-400'}`}>{isUser ? '👤 Customer' : '🤖 Agent'}</span>
                        <span className={`text-[10px] ${isUser ? 'text-gray-600' : 'text-brand-300/70'}`}>{new Date(msg.created_at).toLocaleTimeString()}</span>
                        {msg.sentiment_score !== undefined && <span className="text-[10px]">{getSentimentEmoji(msg.sentiment_score)}</span>}
                      </div>
                      <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      </div>
    )
  }

  // Customer detail view
  if (selectedCustomer) {
    return (
      <div className="max-w-5xl mx-auto space-y-6">
        <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-4 shadow-xl">
          <button onClick={() => { setSelectedCustomer(null); setConversations([]) }} className="flex items-center gap-2 text-gray-400 hover:text-gray-200 transition-colors mb-3 text-sm">
            <ArrowLeft className="w-3.5 h-3.5" /> Back to customers
          </button>
          <div className="flex items-center gap-4">
            <div className="w-11 h-11 rounded-full bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center text-white font-bold flex-shrink-0">
              {selectedCustomer.name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1">
              <h3 className="text-base font-bold text-gray-100">{selectedCustomer.name}</h3>
              <p className="text-xs text-gray-500">{selectedCustomer.email}</p>
            </div>
            <span className="px-2.5 py-1 rounded-full text-[10px] font-semibold bg-brand-500/10 text-brand-400 border border-brand-500/20">{selectedCustomer.ticketCount} ticket(s)</span>
          </div>
        </div>

        {loading ? (
          <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-12 text-center shadow-xl">
            <RefreshCw className="w-8 h-8 animate-spin text-brand-400 mx-auto mb-3" /><p className="text-gray-400 text-sm">Loading conversations...</p>
          </div>
        ) : conversations.length === 0 ? (
          <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-12 text-center shadow-xl">
            <MessageSquare className="w-16 h-16 text-gray-600 mx-auto mb-3" /><p className="text-gray-500 text-sm">No conversations found</p>
          </div>
        ) : (
          <div className="space-y-3">
            {conversations.map((conv) => (
              <button key={conv.id} onClick={() => handleViewConversation(conv)}
                className="w-full bg-surface-900 border border-surface-700/50 rounded-xl p-5 hover:border-surface-600/50 transition-all text-left shadow-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-semibold text-brand-400">{conv.id}</span>
                    <span className={getStatusBadge(conv.status)}>{conv.status}</span>
                  </div>
                  <span className="text-xs text-gray-500">{conv.created}</span>
                </div>
                <p className="text-sm text-gray-400 line-clamp-2 mb-2">{conv.lastMessage || 'No messages'}</p>
                <div className="flex items-center gap-3 text-xs text-gray-500">
                  <span className="flex items-center gap-1">{conv.channel === 'Email' ? <Mail className="w-3 h-3" /> : conv.channel === 'WhatsApp' ? <Phone className="w-3 h-3" /> : <Globe className="w-3 h-3" />}{conv.channel}</span>
                  <span>📂 {conv.category}</span>
                  <span>{getSentimentEmoji(conv.sentiment)}</span>
                  <span className="ml-auto text-brand-400 font-medium">View →</span>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
    )
  }

  // Customer list
  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-6 shadow-xl">
        <div className="flex items-center gap-3 mb-2">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center shadow-lg"><User className="w-6 h-6 text-white" /></div>
          <div><h2 className="text-xl font-bold text-gray-100">Customers</h2><p className="text-sm text-gray-400">Click a customer to view conversations</p></div>
        </div>
        <p className="text-xs text-gray-500">{customers.length} unique customer(s)</p>
      </div>

      {loading ? (
        <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-12 text-center shadow-xl"><RefreshCw className="w-8 h-8 animate-spin text-brand-400 mx-auto mb-3" /><p className="text-gray-400 text-sm">Loading customers...</p></div>
      ) : customers.length === 0 ? (
        <div className="bg-surface-900 border border-surface-700/50 rounded-2xl p-12 text-center shadow-xl"><Users className="w-16 h-16 text-gray-600 mx-auto mb-3" /><h3 className="text-lg font-semibold text-gray-300 mb-2">No Customers</h3><p className="text-gray-500 text-sm">No customer data available</p></div>
      ) : (
        <div className="space-y-3">
          {customers.map((c) => (
            <button key={c.email} onClick={() => handleSelectCustomer(c)}
              className="w-full bg-surface-900 border border-surface-700/50 rounded-xl p-5 hover:border-surface-600/50 transition-all shadow-lg text-left flex items-center gap-4">
              <div className="w-11 h-11 rounded-full bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center text-white font-bold flex-shrink-0">{c.name.charAt(0).toUpperCase()}</div>
              <div className="flex-1 min-w-0">
                <h4 className="text-sm font-semibold text-gray-100 truncate">{c.name}</h4>
                <p className="text-xs text-gray-500 truncate">{c.email}</p>
              </div>
              <div className="flex items-center gap-4 text-sm flex-shrink-0">
                <div className="text-right hidden sm:block">
                  <p className="text-[10px] text-gray-500">Last activity</p>
                  <p className="text-[10px] text-gray-400">{new Date(c.lastTicketDate).toLocaleDateString()}</p>
                </div>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-brand-500/10 text-brand-400 border border-brand-500/20">{c.ticketCount} ticket(s)</span>
                <ExternalLink className="w-3.5 h-3.5 text-gray-500" />
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}