'use client'

import { useState, useRef, useEffect } from 'react'
import { Send, Bot, CheckCircle, Loader2, Mail, MessageCircle, Globe, AlertCircle } from 'lucide-react'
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
        toast.success('✅ Ticket submitted successfully!', {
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
      <div className="bg-white py-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-white rounded-2xl shadow-xl p-8 md:p-12 animate-fade-in">
            {/* Success Header */}
            <div className="text-center mb-8">
              <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-6 animate-fade-scale">
                <CheckCircle className="w-12 h-12 text-green-600" />
              </div>
              <h1 className="text-3xl font-bold text-gray-900 mb-4">
                Request Processed Successfully!
              </h1>
              <p className="text-xl text-gray-600">
                Our AI assistant has processed your request and provided a response below.
              </p>
            </div>

            {/* Ticket Info */}
            <div className="bg-gradient-to-r from-gray-50 to-gray-100 rounded-xl p-6 mb-8 card-interactive">
              <div className="grid md:grid-cols-3 gap-4">
                <div>
                  <p className="text-gray-600 text-sm mb-1">Ticket ID</p>
                  <p className="text-lg font-bold text-gray-900 font-mono">{ticketId}</p>
                </div>
                <div>
                  <p className="text-gray-600 text-sm mb-1">Status</p>
                  <p className="text-lg font-semibold text-green-600">✓ Resolved</p>
                </div>
                <div>
                  <p className="text-gray-600 text-sm mb-1">Response Time</p>
                  <p className="text-lg font-semibold text-gray-900">Immediate</p>
                </div>
              </div>
            </div>

            {/* Agent Response */}
            <div className="bg-blue-50 border border-blue-200 rounded-xl p-6 mb-8">
              <div className="flex items-center space-x-3 mb-4">
                <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                  <Bot className="w-5 h-5 text-blue-600" />
                </div>
                <div>
                  <h3 className="font-bold text-gray-900">AI Assistant Response</h3>
                  <p className="text-sm text-gray-600">Generated by our AI support agent</p>
                </div>
              </div>
              <div className="bg-white rounded-lg p-6 shadow-sm">
                <p className="text-gray-800 whitespace-pre-wrap leading-relaxed">
                  {agentResponse}
                </p>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <a
                href={`/track?id=${ticketId}`}
                className="button-transition inline-flex items-center justify-center px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold ripple"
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
                className="button-transition inline-flex items-center justify-center px-6 py-3 bg-gray-100 text-gray-700 rounded-lg font-semibold hover:bg-gray-200 ripple"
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
    <div className="bg-white py-12 page-transition">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Main Form */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-2xl shadow-xl p-6 md:p-8 card-interactive">
              <div className="flex items-center space-x-3 mb-6">
                <div className="w-12 h-12 bg-primary-100 rounded-xl flex items-center justify-center">
                  <Bot className="w-6 h-6 text-primary-600" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">Submit Support Request</h1>
                  <p className="text-gray-600">Get help from our AI assistant within seconds</p>
                </div>
              </div>

              <form ref={formRef} onSubmit={handleSubmit} className="space-y-6">
                {/* Name and Email */}
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
                      Your Name *
                    </label>
                    <input
                      type="text"
                      id="name"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                      className={`input-enhanced w-full px-4 py-3 border rounded-lg ${
                        errors.name ? 'border-red-500 bg-red-50' : 'border-gray-300'
                      }`}
                      placeholder="John Doe"
                    />
                    {errors.name && (
                      <p className="mt-1 text-sm text-red-600 flex items-center">
                        <AlertCircle className="w-4 h-4 mr-1" />
                        {errors.name}
                      </p>
                    )}
                  </div>
                  <div>
                    <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-2">
                      Email Address *
                    </label>
                    <input
                      type="email"
                      id="email"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                      className={`input-enhanced w-full px-4 py-3 border rounded-lg ${
                        errors.email ? 'border-red-500 bg-red-50' : 'border-gray-300'
                      }`}
                      placeholder="john@example.com"
                    />
                    {errors.email && (
                      <p className="mt-1 text-sm text-red-600 flex items-center">
                        <AlertCircle className="w-4 h-4 mr-1" />
                        {errors.email}
                      </p>
                    )}
                  </div>
                </div>

                {/* Subject */}
                <div>
                  <label htmlFor="subject" className="block text-sm font-medium text-gray-700 mb-2">
                    Subject *
                  </label>
                  <input
                    type="text"
                    id="subject"
                    value={formData.subject}
                    onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                    className={`input-enhanced w-full px-4 py-3 border rounded-lg ${
                      errors.subject ? 'border-red-500 bg-red-50' : 'border-gray-300'
                    }`}
                    placeholder="Brief summary of your issue"
                  />
                  {errors.subject && (
                    <p className="mt-1 text-sm text-red-600 flex items-center">
                      <AlertCircle className="w-4 h-4 mr-1" />
                      {errors.subject}
                    </p>
                  )}
                </div>

                {/* Category and Priority */}
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <label htmlFor="category" className="block text-sm font-medium text-gray-700 mb-2">
                      Category *
                    </label>
                    <select
                      id="category"
                      value={formData.category}
                      onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                      className={`input-enhanced w-full px-4 py-3 border rounded-lg ${
                        errors.category ? 'border-red-500 bg-red-50' : 'border-gray-300'
                      }`}
                    >
                      <option value="">Select a category...</option>
                      {CATEGORIES.map(cat => (
                        <option key={cat.value} value={cat.value}>{cat.label}</option>
                      ))}
                    </select>
                    {errors.category && (
                      <p className="mt-1 text-sm text-red-600 flex items-center">
                        <AlertCircle className="w-4 h-4 mr-1" />
                        {errors.category}
                      </p>
                    )}
                  </div>
                  <div>
                    <label htmlFor="priority" className="block text-sm font-medium text-gray-700 mb-2">
                      Priority
                    </label>
                    <select
                      id="priority"
                      value={formData.priority}
                      onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
                      className="input-enhanced w-full px-4 py-3 border border-gray-300 rounded-lg"
                    >
                      {PRIORITIES.map(p => (
                        <option key={p.value} value={p.value}>{p.label}</option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* Message */}
                <div>
                  <label htmlFor="message" className="block text-sm font-medium text-gray-700 mb-2">
                    Your Message *
                  </label>
                  <textarea
                    id="message"
                    value={formData.message}
                    onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                    rows={6}
                    className={`input-enhanced w-full px-4 py-3 border rounded-lg resize-none ${
                      errors.message ? 'border-red-500 bg-red-50' : 'border-gray-300'
                    }`}
                    placeholder="Please describe your issue in detail..."
                  />
                  <div className="flex justify-between items-center mt-2">
                    {errors.message ? (
                      <p className="text-sm text-red-600 flex items-center">
                        <AlertCircle className="w-4 h-4 mr-1" />
                        {errors.message}
                      </p>
                    ) : (
                      <p className="text-sm text-gray-500">Minimum 10 characters</p>
                    )}
                    <p className={`text-sm ${formData.message.length < 10 ? 'text-red-600' : 'text-gray-500'}`}>
                      {formData.message.length} characters
                    </p>
                  </div>
                </div>

                {/* Channel Selection */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-3">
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
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 animate-fade-scale">
                    <div className="flex items-center space-x-3">
                      <div className="flex space-x-1">
                        <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                        <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                        <div className="w-2 h-2 bg-primary-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                      </div>
                      <span className="text-sm text-gray-700 font-medium">Agent is analyzing your request...</span>
                    </div>
                    <p className="text-xs text-gray-600 mt-2 ml-11">
                      Searching knowledge base and generating response
                    </p>
                  </div>
                )}

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="button-transition w-full bg-primary-600 text-white py-4 rounded-lg font-semibold disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center ripple"
                >
                  {isSubmitting ? (
                    <>
                      <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                      Processing your request...
                    </>
                  ) : (
                    <>
                      <Send className="w-5 h-5 mr-2" />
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
            <div className="bg-white rounded-2xl shadow-xl p-6 card-interactive">
              <div className="flex items-center space-x-2 mb-4">
                <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center">
                  <Bot className="w-5 h-5 text-primary-600" />
                </div>
                <h3 className="font-bold text-gray-900">Quick Examples</h3>
              </div>
              <ul className="space-y-2">
                {Object.entries(EXAMPLES).map(([key, example]) => (
                  <li key={key}>
                    <button
                      onClick={() => fillExample(key as keyof typeof EXAMPLES)}
                      className="text-left w-full p-3 rounded-lg hover:bg-primary-50 hover:text-primary-700 transition-all text-sm text-gray-700 button-transition"
                    >
                      {example.subject}
                    </button>
                  </li>
                ))}
              </ul>
            </div>

            {/* Status Card */}
            <div className="bg-gradient-success rounded-2xl shadow-xl p-6 text-white card-interactive">
              <div className="flex items-center space-x-3 mb-4">
                <div className="relative">
                  <div className="w-3 h-3 bg-white rounded-full"></div>
                  <div className="absolute inset-0 w-3 h-3 bg-white rounded-full animate-pulse-ring"></div>
                </div>
                <span className="font-semibold">AI Online</span>
              </div>
              <p className="text-green-100 text-sm">
                Average response time: &lt;30 seconds
              </p>
            </div>

            {/* Contact Info */}
            <div className="bg-white rounded-2xl shadow-xl p-6 card-interactive">
              <h3 className="font-bold text-gray-900 mb-4">Other Contact Options</h3>
              <ul className="space-y-3 text-sm text-gray-600">
                <li className="flex items-center space-x-3 hover:text-primary-600 transition-colors">
                  <Mail className="w-4 h-4 text-primary-600" />
                  <span>support@techcorp-api.com</span>
                </li>
                <li className="flex items-center space-x-3 hover:text-green-600 transition-colors">
                  <MessageCircle className="w-4 h-4 text-green-600" />
                  <span>+1 (415) 555-0123</span>
                </li>
                <li className="flex items-center space-x-3">
                  <CheckCircle className="w-4 h-4 text-blue-600" />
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
      className={`relative flex flex-col items-center p-4 rounded-lg border-2 cursor-pointer transition-all duration-300 ${
        selected === value
          ? 'border-primary-600 bg-primary-50 shadow-md scale-105'
          : 'border-gray-200 hover:border-gray-300 hover:scale-102'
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
      <Icon className={`w-6 h-6 mb-2 transition-colors ${selected === value ? 'text-primary-600' : 'text-gray-400'}`} />
      <span className={`text-sm font-medium transition-colors ${selected === value ? 'text-primary-600' : 'text-gray-600'}`}>
        {label}
      </span>
    </label>
  )
}
