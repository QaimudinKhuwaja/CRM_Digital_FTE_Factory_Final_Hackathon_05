'use client'

import { useState, useRef, useEffect } from 'react'
import { Send, Bot, CheckCircle, Loader2, Mail, MessageCircle, Globe, AlertCircle, Sparkles } from 'lucide-react'
import toast from 'react-hot-toast'
import { submitTicket } from '@/lib/api'

const CATEGORIES = [
  { value: 'technical', label: 'Technical Support' },
  { value: 'account', label: 'Account Management' },
  { value: 'billing', label: 'Billing Question' },
  { value: 'feature', label: 'Feature Request' },
  { value: 'bug_report', label: 'Bug Report' },
  { value: 'feedback', label: 'General Feedback' },
  { value: 'other', label: 'Other' },
]

const PRIORITIES = [
  { value: 'low', label: 'Low - Can wait' },
  { value: 'medium', label: 'Medium - Normal issue', default: true },
  { value: 'high', label: 'High - Urgent issue' },
  { value: 'urgent', label: 'Urgent - Business critical' },
]

const EXAMPLES = {
  'api-key': {
    subject: 'How to get API key?',
    category: 'technical',
    message: 'Hi, I just signed up for APIFlow and I\'m trying to find my API key. I looked in the settings but couldn\'t find it. Can you please guide me on how to generate or retrieve my API key? Thanks!'
  },
  'timeout': {
    subject: 'Tests timing out',
    category: 'technical',
    message: 'My API tests are timing out after 30 seconds. Some of my endpoints take longer to respond. How can I increase the timeout limit? I\'m using the default configuration.'
  },
  'webhook': {
    subject: 'Webhook setup help',
    category: 'technical',
    message: 'I\'m trying to set up webhooks for my project but I\'m not receiving any events. I\'ve configured the webhook URL correctly. What could be the issue?'
  },
  'password': {
    subject: 'Password reset',
    category: 'account',
    message: 'I forgot my password and the reset email isn\'t arriving. I\'ve checked my spam folder. Can you help me reset my password or send the reset email again?'
  }
}

export default function SupportForm() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    category: '',
    priority: 'medium',
    message: '',
    channel: 'web_form'
  })

  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isSubmitted, setIsSubmitted] = useState(false)
  const [ticketId, setTicketId] = useState('')
  const [agentResponse, setAgentResponse] = useState('')
  const [showTypingIndicator, setShowTypingIndicator] = useState(false)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const formRef = useRef<HTMLFormElement>(null)

  const validateForm = () => {
    const newErrors: Record<string, string> = {}

    if (!formData.name || formData.name.trim().length < 2) {
      newErrors.name = 'Name must be at least 2 characters'
    }

    if (!formData.email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = 'Please enter a valid email address'
    }

    if (!formData.subject || formData.subject.trim().length < 3) {
      newErrors.subject = 'Subject must be at least 3 characters'
    }

    if (!formData.category) {
      newErrors.category = 'Please select a category'
    }

    if (!formData.message || formData.message.trim().length < 10) {
      newErrors.message = 'Message must be at least 10 characters'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!validateForm()) {
      toast.error('Please fix the errors in the form', {
        icon: '⚠️',
        duration: 3000
      })
      return
    }

    setIsSubmitting(true)
    setShowTypingIndicator(true)

    try {
      // First check if backend is running
      const healthCheck = await fetch('http://localhost:8000/health')
      if (!healthCheck.ok) {
        throw new Error('Backend API is not healthy. Please check the backend server.')
      }

      const response = await submitTicket(formData)
      setTicketId(response.ticket_id)
      setAgentResponse(response.response || 'Your request has been processed successfully.')

      // Simulate typing delay for better UX
      setTimeout(() => {
        setShowTypingIndicator(false)
        setIsSubmitted(true)
        toast.success('Ticket submitted successfully!', {
          duration: 4000,
          position: 'top-right'
        })
      }, 1500)

    } catch (error) {
      setShowTypingIndicator(false)
      console.error('Error submitting ticket:', error)

      let errorMessage = 'Failed to submit ticket. Please try again.'

      if (error instanceof Error) {
        errorMessage = error.message
      }

      // Check if it's a connection error
      if (errorMessage.includes('fetch') || errorMessage.includes('NetworkError') || errorMessage.includes('ECONNREFUSED')) {
        errorMessage = 'Backend API is not running. Please start the backend server on port 8000.'
      }

      toast.error(errorMessage, {
        duration: 6000,
        position: 'top-right',
        icon: '❌'
      })
    } finally {
      setIsSubmitting(false)
    }
  }

  const fillExample = (key: keyof typeof EXAMPLES) => {
    const example = EXAMPLES[key]
    setFormData(prev => ({
      ...prev,
      subject: example.subject,
      category: example.category,
      message: example.message
    }))
    toast.success('Example loaded! Click Submit to send.', {
      duration: 2000,
      position: 'top-right'
    })
  }

  // Scroll to top when submitted
  useEffect(() => {
    if (isSubmitted) {
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }
  }, [isSubmitted])

  if (isSubmitted) {
    return (
      <div className="bg-surface-950 py-16 min-h-screen">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-surface-900 border border-surface-700/50 rounded-2xl shadow-2xl p-8 md:p-12 animate-fade-in">
            {/* Success Header */}
            <div className="text-center mb-8">
              <div className="relative inline-block">
                <div className="w-20 h-20 bg-success-500/10 border border-success-500/20 rounded-full flex items-center justify-center mx-auto mb-6 animate-fade-scale">
                  <CheckCircle className="w-12 h-12 text-success-400" />
                </div>
                <div className="absolute -top-1 -right-1 w-4 h-4 bg-success-500 rounded-full animate-ping opacity-75" />
              </div>
              <h1 className="text-3xl font-bold text-gray-100 mb-4">
                Request Processed Successfully!
              </h1>
              <p className="text-lg text-gray-400 max-w-md mx-auto">
                Our AI assistant has analyzed your request and provided a response below.
              </p>
            </div>

            {/* Ticket Info */}
            <div className="bg-surface-800/50 border border-surface-700/50 rounded-xl p-6 mb-8">
              <div className="grid md:grid-cols-3 gap-6">
                <div>
                  <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Ticket ID</p>
                  <p className="text-sm font-mono font-bold text-brand-400">{ticketId}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Status</p>
                  <p className="text-sm font-semibold text-success-400 flex items-center gap-1.5">
                    <CheckCircle className="w-4 h-4" /> Resolved
                  </p>
                </div>
                <div>
                  <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Response Time</p>
                  <p className="text-sm font-semibold text-gray-200">Immediate</p>
                </div>
              </div>
            </div>

            {/* Agent Response */}
            <div className="bg-brand-500/5 border border-brand-500/20 rounded-xl p-6 mb-8">
              <div className="flex items-center space-x-3 mb-4">
                <div className="w-10 h-10 bg-brand-500/20 border border-brand-500/30 rounded-full flex items-center justify-center">
                  <Bot className="w-5 h-5 text-brand-400" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-200">AI Assistant Response</h3>
                  <p className="text-xs text-gray-500">Generated by our AI support agent</p>
                </div>
              </div>
              <div className="bg-surface-800/50 border border-surface-700/50 rounded-lg p-6">
                <p className="text-gray-300 whitespace-pre-wrap leading-relaxed text-sm">
                  {agentResponse}
                </p>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <a
                href={`/track?id=${ticketId}`}
                className="button-primary inline-flex items-center justify-center px-6 py-3 ripple"
              >
                Track Your Ticket
              </a>
              <button
                onClick={() => {
                  setIsSubmitted(false)
                  setAgentResponse('')
                  setFormData({
                    name: '',
                    email: '',
                    subject: '',
                    category: '',
                    priority: 'medium',
                    message: '',
                    channel: 'web_form'
                  })
                }}
                className="button-secondary inline-flex items-center justify-center px-6 py-3 ripple"
              >
                Submit Another Request
              </button>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-surface-950 py-12 page-transition min-h-screen">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Main Form */}
          <div className="lg:col-span-2">
            <div className="bg-surface-900 border border-surface-700/50 rounded-2xl shadow-2xl p-6 md:p-8">
              <div className="flex items-center space-x-3 mb-6">
                <div className="w-12 h-12 bg-brand-500/10 border border-brand-500/20 rounded-xl flex items-center justify-center">
                  <Sparkles className="w-6 h-6 text-brand-400" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-gray-100">Submit Support Request</h1>
                  <p className="text-sm text-gray-400">AI-powered assistance, instant responses</p>
                </div>
              </div>

              <form ref={formRef} onSubmit={handleSubmit} className="space-y-6">
                {/* Name and Email */}
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <label htmlFor="name" className="block text-sm font-medium text-gray-300 mb-2">
                      Your Name *
                    </label>
                    <input
                      type="text"
                      id="name"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      className={`input-base w-full px-4 py-3 text-sm ${
                        errors.name ? 'border-error-500/50 bg-error-500/5' : ''
                      }`}
                      placeholder="John Doe"
                    />
                    {errors.name && (
                      <p className="mt-2 text-xs text-error-400 flex items-center gap-1.5">
                        <AlertCircle className="w-3.5 h-3.5" />
                        {errors.name}
                      </p>
                    )}
                  </div>
                  <div>
                    <label htmlFor="email" className="block text-sm font-medium text-gray-300 mb-2">
                      Email Address *
                    </label>
                    <input
                      type="email"
                      id="email"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                      className={`input-base w-full px-4 py-3 text-sm ${
                        errors.email ? 'border-error-500/50 bg-error-500/5' : ''
                      }`}
                      placeholder="john@example.com"
                    />
                    {errors.email && (
                      <p className="mt-2 text-xs text-error-400 flex items-center gap-1.5">
                        <AlertCircle className="w-3.5 h-3.5" />
                        {errors.email}
                      </p>
                    )}
                  </div>
                </div>

                {/* Subject */}
                <div>
                  <label htmlFor="subject" className="block text-sm font-medium text-gray-300 mb-2">
                    Subject *
                  </label>
                  <input
                    type="text"
                    id="subject"
                    value={formData.subject}
                    onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                    className={`input-base w-full px-4 py-3 text-sm ${
                      errors.subject ? 'border-error-500/50 bg-error-500/5' : ''
                    }`}
                    placeholder="Brief summary of your issue"
                  />
                  {errors.subject && (
                    <p className="mt-2 text-xs text-error-400 flex items-center gap-1.5">
                      <AlertCircle className="w-3.5 h-3.5" />
                      {errors.subject}
                    </p>
                  )}
                </div>

                {/* Category and Priority */}
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <label htmlFor="category" className="block text-sm font-medium text-gray-300 mb-2">
                      Category *
                    </label>
                    <select
                      id="category"
                      value={formData.category}
                      onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                      className={`input-base w-full px-4 py-3 text-sm appearance-none cursor-pointer ${
                        errors.category ? 'border-error-500/50 bg-error-500/5' : ''
                      }`}
                    >
                      <option value="" className="bg-surface-800">Select a category...</option>
                      {CATEGORIES.map(cat => (
                        <option key={cat.value} value={cat.value} className="bg-surface-800">{cat.label}</option>
                      ))}
                    </select>
                    {errors.category && (
                      <p className="mt-2 text-xs text-error-400 flex items-center gap-1.5">
                        <AlertCircle className="w-3.5 h-3.5" />
                        {errors.category}
                      </p>
                    )}
                  </div>
                  <div>
                    <label htmlFor="priority" className="block text-sm font-medium text-gray-300 mb-2">
                      Priority
                    </label>
                    <select
                      id="priority"
                      value={formData.priority}
                      onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
                      className="input-base w-full px-4 py-3 text-sm appearance-none cursor-pointer"
                    >
                      {PRIORITIES.map(p => (
                        <option key={p.value} value={p.value} className="bg-surface-800">{p.label}</option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* Message */}
                <div>
                  <label htmlFor="message" className="block text-sm font-medium text-gray-300 mb-2">
                    Your Message *
                  </label>
                  <textarea
                    id="message"
                    value={formData.message}
                    onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                    rows={6}
                    className={`input-base w-full px-4 py-3 text-sm resize-none ${
                      errors.message ? 'border-error-500/50 bg-error-500/5' : ''
                    }`}
                    placeholder="Please describe your issue in detail..."
                  />
                  <div className="flex justify-between items-center mt-2">
                    {errors.message ? (
                      <p className="text-xs text-error-400 flex items-center gap-1.5">
                        <AlertCircle className="w-3.5 h-3.5" />
                        {errors.message}
                      </p>
                    ) : (
                      <p className="text-xs text-gray-500">Minimum 10 characters</p>
                    )}
                    <p className={`text-xs ${formData.message.length < 10 ? 'text-error-400' : 'text-gray-500'}`}>
                      {formData.message.length} characters
                    </p>
                  </div>
                </div>

                {/* Channel Selection */}
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-3">
                    Preferred Contact Method
                  </label>
                  <div className="grid grid-cols-3 gap-3">
                    <ChannelOption
                      id="channel-email"
                      name="channel"
                      value="email"
                      icon={Mail}
                      label="Email"
                      selected={formData.channel}
                      onChange={(value) => setFormData({ ...formData, channel: value })}
                    />
                    <ChannelOption
                      id="channel-whatsapp"
                      name="channel"
                      value="whatsapp"
                      icon={MessageCircle}
                      label="WhatsApp"
                      selected={formData.channel}
                      onChange={(value) => setFormData({ ...formData, channel: value })}
                    />
                    <ChannelOption
                      id="channel-web"
                      name="channel"
                      value="web_form"
                      icon={Globe}
                      label="Web Form"
                      selected={formData.channel}
                      onChange={(value) => setFormData({ ...formData, channel: value })}
                    />
                  </div>
                </div>

                {/* Typing Indicator */}
                {showTypingIndicator && (
                  <div className="bg-brand-500/5 border border-brand-500/20 rounded-xl p-4 animate-fade-scale">
                    <div className="flex items-center space-x-3">
                      <div className="flex space-x-1">
                        <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                        <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                        <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                      </div>
                      <span className="text-sm text-gray-300 font-medium">AI is analyzing your request...</span>
                    </div>
                    <p className="text-xs text-gray-500 mt-2 ml-11">
                      Searching knowledge base and generating response
                    </p>
                  </div>
                )}

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="button-primary w-full py-4 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center ripple text-sm"
                >
                  {isSubmitting ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Processing your request...
                    </>
                  ) : (
                    <>
                      <Send className="w-4 h-4 mr-2" />
                      Submit Support Request
                    </>
                  )}
                </button>
              </form>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Quick Help */}
            <div className="bg-surface-900 border border-surface-700/50 rounded-2xl shadow-xl p-6">
              <div className="flex items-center space-x-2 mb-4">
                <div className="w-8 h-8 bg-brand-500/10 border border-brand-500/20 rounded-lg flex items-center justify-center">
                  <Bot className="w-4 h-4 text-brand-400" />
                </div>
                <h3 className="font-semibold text-gray-200">Quick Examples</h3>
              </div>
              <ul className="space-y-2">
                {Object.entries(EXAMPLES).map(([key, example]) => (
                  <li key={key}>
                    <button
                      onClick={() => fillExample(key as keyof typeof EXAMPLES)}
                      className="text-left w-full p-3 rounded-lg hover:bg-surface-800/50 hover:text-gray-200 transition-all text-sm text-gray-400 border border-transparent hover:border-surface-700/50"
                    >
                      <p className="font-medium text-gray-300">{example.subject}</p>
                      <p className="text-xs text-gray-500 mt-1 truncate">{example.message}</p>
                    </button>
                  </li>
                ))}
              </ul>
            </div>

            {/* Status Card */}
            <div className="relative overflow-hidden bg-gradient-to-br from-success-500/10 to-success-600/5 border border-success-500/20 rounded-2xl shadow-xl p-6">
              <div className="flex items-center space-x-3 mb-3">
                <div className="relative">
                  <div className="w-3 h-3 bg-success-400 rounded-full"></div>
                  <div className="absolute inset-0 w-3 h-3 bg-success-400 rounded-full animate-ping opacity-75"></div>
                </div>
                <span className="font-semibold text-success-300">AI Online</span>
              </div>
              <p className="text-success-400/70 text-sm">
                Average response time: &lt;30 seconds
              </p>
            </div>

            {/* Contact Info */}
            <div className="bg-surface-900 border border-surface-700/50 rounded-2xl shadow-xl p-6">
              <h3 className="font-semibold text-gray-200 mb-4">Other Contact Options</h3>
              <ul className="space-y-3 text-sm">
                <li className="flex items-center space-x-3 text-gray-400 hover:text-brand-400 transition-colors group">
                  <Mail className="w-4 h-4 text-gray-500 group-hover:text-brand-400" />
                  <span>support@techcorp-api.com</span>
                </li>
                <li className="flex items-center space-x-3 text-gray-400 hover:text-success-400 transition-colors group">
                  <MessageCircle className="w-4 h-4 text-gray-500 group-hover:text-success-400" />
                  <span>+1 (415) 555-0123</span>
                </li>
                <li className="flex items-center space-x-3 text-success-400">
                  <CheckCircle className="w-4 h-4" />
                  <span>24/7 AI Support Available</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function ChannelOption({ id, name, value, icon: Icon, label, selected, onChange }: {
  id: string
  name: string
  value: string
  icon: any
  label: string
  selected: string
  onChange: (value: string) => void
}) {
  return (
    <label
      htmlFor={id}
      className={`relative flex flex-col items-center p-4 rounded-xl border-2 cursor-pointer transition-all duration-300 ${
        selected === value
          ? 'border-brand-500/50 bg-brand-500/10 shadow-lg shadow-brand-500/10 scale-105'
          : 'border-surface-700/50 bg-surface-800/30 hover:border-surface-600/50 hover:bg-surface-800/50 hover:scale-[1.02]'
      }`}
    >
      <input
        type="radio"
        id={id}
        name={name}
        value={value}
        checked={selected === value}
        onChange={(e) => onChange(e.target.value)}
        className="sr-only"
      />
      <Icon className={`w-6 h-6 mb-2 transition-colors ${selected === value ? 'text-brand-400' : 'text-gray-500'}`} />
      <span className={`text-sm font-medium transition-colors ${selected === value ? 'text-brand-300' : 'text-gray-400'}`}>
        {label}
      </span>
      {selected === value && (
        <div className="absolute -top-1 -right-1 w-5 h-5 bg-brand-500 rounded-full flex items-center justify-center border-2 border-surface-900">
          <CheckCircle className="w-3 h-3 text-white" />
        </div>
      )}
    </label>
  )
}
