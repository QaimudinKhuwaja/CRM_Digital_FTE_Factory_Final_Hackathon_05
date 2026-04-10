'use client'

import { Bot, Zap, Clock, Repeat, CheckCircle, ArrowRight, MessageSquare, Shield, Globe2 } from 'lucide-react'
import Link from 'next/link'
import { useEffect, useState } from 'react'

export default function HomeContent() {
  const [stats, setStats] = useState({
    tickets: 0,
    responseTime: 0,
    satisfaction: 0,
    uptime: 0
  })

  useEffect(() => {
    const timer = setTimeout(() => {
      setStats({
        tickets: 1247,
        responseTime: 28,
        satisfaction: 94,
        uptime: 99.9
      })
    }, 500)
    return () => clearTimeout(timer)
  }, [])

  return (
    <>
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-surface-950">
        {/* Background effects */}
        <div className="absolute inset-0 bg-grid opacity-30" />
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[600px] bg-brand-500/10 rounded-full blur-[120px] pointer-events-none" />
        
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 md:py-32">
          <div className="grid md:grid-cols-2 gap-12 lg:gap-20 items-center">
            {/* Left content */}
            <div className="animate-fade-in">
              {/* Badge */}
              <div className="inline-flex items-center space-x-2 px-4 py-2 rounded-full bg-brand-500/10 border border-brand-500/20 mb-6">
                <span className="w-2 h-2 bg-success-500 rounded-full animate-pulse" />
                <span className="text-sm font-medium text-brand-300">AI Assistant Online 24/7</span>
              </div>
              
              <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold text-gray-100 mb-6 leading-tight">
                Next-Gen{' '}
                <span className="gradient-text">AI Support</span>
                <br />
                That Never Sleeps
              </h1>
              <p className="text-lg md:text-xl text-gray-400 mb-8 leading-relaxed max-w-xl">
                Get instant answers with our intelligent assistant. Available around the clock, resolving tickets in seconds—not hours.
              </p>
              <div className="flex flex-col sm:flex-row gap-4">
                <Link
                  href="/support"
                  className="inline-flex items-center justify-center px-8 py-4 button-primary ripple"
                >
                  <MessageSquare className="w-5 h-5 mr-2" />
                  Get Support
                </Link>
                <Link
                  href="/track"
                  className="inline-flex items-center justify-center px-8 py-4 button-secondary ripple"
                >
                  Track Ticket
                  <ArrowRight className="w-4 h-4 ml-2" />
                </Link>
              </div>
              
              {/* Trust indicators */}
              <div className="flex items-center space-x-6 mt-8 pt-8 border-t border-surface-800">
                <div className="flex items-center space-x-2 text-sm text-gray-500">
                  <Shield className="w-4 h-4 text-success-500" />
                  <span>Enterprise Security</span>
                </div>
                <div className="flex items-center space-x-2 text-sm text-gray-500">
                  <Globe2 className="w-4 h-4 text-info-500" />
                  <span>Multi-Channel</span>
                </div>
              </div>
            </div>

            {/* Right - Chat preview */}
            <div className="hidden md:block animate-slide-in">
              <div className="relative">
                {/* Glow effect */}
                <div className="absolute -inset-4 bg-brand-500/20 rounded-3xl blur-2xl" />
                
                <div className="relative bg-surface-900/80 backdrop-blur-xl rounded-2xl border border-surface-700/50 p-6 shadow-2xl">
                  {/* Chat header */}
                  <div className="flex items-center space-x-3 mb-6 pb-4 border-b border-surface-700/50">
                    <div className="relative">
                      <div className="w-10 h-10 rounded-full bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center">
                        <Bot className="w-5 h-5 text-white" />
                      </div>
                      <div className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-success-500 rounded-full border-2 border-surface-900" />
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-gray-200">AI Support Agent</p>
                      <p className="text-xs text-gray-500">Always online</p>
                    </div>
                  </div>

                  {/* Chat messages */}
                  <div className="space-y-4">
                    {/* Agent message */}
                    <div className="flex items-start space-x-3">
                      <div className="w-8 h-8 rounded-full bg-brand-500/20 flex items-center justify-center flex-shrink-0">
                        <Bot className="w-4 h-4 text-brand-400" />
                      </div>
                      <div className="bg-surface-800/50 rounded-xl rounded-tl-sm px-4 py-3 max-w-[80%]">
                        <p className="text-sm text-gray-300">Hi! How can I help you today?</p>
                      </div>
                    </div>

                    {/* User message */}
                    <div className="flex items-start space-x-3 justify-end">
                      <div className="bg-brand-500/20 border border-brand-500/30 rounded-xl rounded-tr-sm px-4 py-3 max-w-[80%]">
                        <p className="text-sm text-gray-200">I need help with my API key</p>
                      </div>
                    </div>

                    {/* Agent response */}
                    <div className="flex items-start space-x-3">
                      <div className="w-8 h-8 rounded-full bg-brand-500/20 flex items-center justify-center flex-shrink-0">
                        <Bot className="w-4 h-4 text-brand-400" />
                      </div>
                      <div className="bg-surface-800/50 rounded-xl rounded-tl-sm px-4 py-3 max-w-[80%]">
                        <p className="text-sm text-gray-300">I can help with that! Let me guide you through retrieving your API key...</p>
                        <div className="flex items-center space-x-1 mt-2">
                          <div className="typing-indicator">
                            <span />
                            <span />
                            <span />
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="relative py-16 bg-surface-900 border-y border-surface-800/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            <StatCard
              icon={MessageSquare}
              label="Tickets Resolved"
              value={stats.tickets}
              suffix=""
              color="from-brand-500 to-brand-600"
            />
            <StatCard
              icon={Clock}
              label="Avg Response"
              value={stats.responseTime}
              suffix="s"
              color="from-success-500 to-success-600"
            />
            <StatCard
              icon={CheckCircle}
              label="Satisfaction"
              value={stats.satisfaction}
              suffix="%"
              color="from-info-500 to-info-600"
            />
            <StatCard
              icon={Zap}
              label="Uptime"
              value={stats.uptime}
              suffix="%"
              color="from-warning-500 to-warning-600"
            />
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 bg-surface-950">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <div className="inline-flex items-center space-x-2 px-4 py-2 rounded-full bg-brand-500/10 border border-brand-500/20 mb-4">
              <Zap className="w-4 h-4 text-brand-400" />
              <span className="text-sm font-medium text-brand-300">Features</span>
            </div>
            <h2 className="text-3xl md:text-4xl font-bold text-gray-100 mb-4">
              Why Choose Our AI Support?
            </h2>
            <p className="text-lg text-gray-400 max-w-2xl mx-auto">
              Built for speed, reliability, and customer satisfaction
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-6">
            <FeatureCard
              icon={Zap}
              title="Instant Responses"
              description="Get answers in under 30 seconds. Our AI processes questions instantly using advanced language models."
              gradient="from-brand-500 to-brand-600"
            />
            <FeatureCard
              icon={Clock}
              title="24/7 Availability"
              description="No waiting for business hours. Our assistant works around the clock, 365 days a year, without breaks."
              gradient="from-success-500 to-success-600"
            />
            <FeatureCard
              icon={Repeat}
              title="Multi-Channel"
              description="Reach us via Email, WhatsApp, or Web Form. Unified ticket tracking across all channels."
              gradient="from-info-500 to-info-600"
            />
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-24 bg-surface-900 border-y border-surface-800/50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-100 mb-4">
              How It Works
            </h2>
            <p className="text-lg text-gray-400">
              Get help in 3 simple steps
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <StepCard
              number={1}
              title="Submit Your Question"
              description="Describe your issue through our smart form with intelligent category detection"
            />
            <StepCard
              number={2}
              title="AI Analyzes"
              description="Our AI processes your request, searches the knowledge base, and generates a response"
            />
            <StepCard
              number={3}
              title="Get Instant Help"
              description="Receive a detailed, accurate response within seconds. Track your ticket anytime"
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative py-24 bg-surface-950 overflow-hidden">
        <div className="absolute inset-0 bg-brand-500/5" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] bg-brand-500/10 rounded-full blur-[100px]" />
        
        <div className="relative max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-gray-100 mb-6">
            Ready to Experience AI Support?
          </h2>
          <p className="text-lg text-gray-400 mb-8 max-w-2xl mx-auto">
            Join thousands of satisfied customers who get instant help, 24 hours a day
          </p>
          <Link
            href="/support"
            className="inline-flex items-center px-8 py-4 button-primary text-lg ripple"
          >
            Contact Support Now
            <ArrowRight className="w-5 h-5 ml-2" />
          </Link>
        </div>
      </section>
    </>
  )
}

function StatCard({ icon: Icon, label, value, suffix, color }: {
  icon: any
  label: string
  value: number
  suffix: string
  color: string
}) {
  return (
    <div className="text-center group">
      <div className={`w-14 h-14 rounded-xl bg-gradient-to-br ${color} flex items-center justify-center mx-auto mb-4 shadow-lg group-hover:scale-110 transition-transform duration-300`}>
        <Icon className="w-7 h-7 text-white" />
      </div>
      <h3 className="text-3xl md:text-4xl font-bold text-gray-100 mb-2">
        {value}{suffix}
      </h3>
      <p className="text-sm text-gray-400">{label}</p>
    </div>
  )
}

function FeatureCard({ icon: Icon, title, description, gradient }: {
  icon: any
  title: string
  description: string
  gradient: string
}) {
  return (
    <div className="group relative bg-surface-900 rounded-2xl border border-surface-800/50 p-8 hover:border-surface-700/50 transition-all duration-300 hover:-translate-y-1">
      {/* Hover glow */}
      <div className="absolute inset-0 bg-gradient-to-br from-brand-500/5 to-transparent rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
      
      <div className="relative">
        <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${gradient} flex items-center justify-center mb-6 shadow-lg group-hover:scale-110 transition-transform duration-300`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
        <h3 className="text-xl font-bold text-gray-100 mb-3">{title}</h3>
        <p className="text-gray-400 leading-relaxed">{description}</p>
      </div>
    </div>
  )
}

function StepCard({ number, title, description }: {
  number: number
  title: string
  description: string
}) {
  return (
    <div className="relative text-center group">
      {/* Connector line */}
      {number < 3 && (
        <div className="hidden md:block absolute top-10 left-[60%] w-[80%] h-px bg-gradient-to-r from-brand-500/50 to-transparent" />
      )}
      
      <div className="relative">
        <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center mx-auto mb-6 text-2xl font-bold shadow-lg shadow-brand-500/20 group-hover:shadow-brand-500/40 group-hover:scale-110 transition-all duration-300">
          {number}
        </div>
        <h3 className="text-xl font-bold text-gray-100 mb-3">{title}</h3>
        <p className="text-gray-400 max-w-xs mx-auto">{description}</p>
      </div>
    </div>
  )
}
