'use client'

import { Bot, Zap, Clock, Repeat, CheckCircle, ArrowRight, MessageSquare } from 'lucide-react'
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
    // Animate stats on mount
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
      <section className="gradient-primary text-white py-20 md:py-32">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div className="animate-fade-in">
              <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold mb-6 leading-tight">
                24/7 AI-Powered Customer Support
              </h1>
              <p className="text-xl text-primary-100 mb-8 leading-relaxed">
                Get instant answers to your questions. Our AI assistant is available around the clock to help you with APIFlow products and services.
              </p>
              <div className="flex flex-col sm:flex-row gap-4">
                <Link
                  href="/support"
                  className="inline-flex items-center justify-center px-8 py-4 bg-white text-primary-600 rounded-xl font-semibold hover:bg-primary-50 transition-all transform hover:scale-105 shadow-lg"
                >
                  <MessageSquare className="w-5 h-5 mr-2" />
                  Get Support
                </Link>
                <Link
                  href="/track"
                  className="inline-flex items-center justify-center px-8 py-4 bg-primary-700 text-white rounded-xl font-semibold hover:bg-primary-600 transition-all transform hover:scale-105 border-2 border-white/30"
                >
                  Track Ticket
                </Link>
              </div>
            </div>
            <div className="hidden md:block animate-slide-in">
              <div className="bg-white/10 backdrop-blur-sm rounded-3xl p-8 border border-white/20">
                <div className="bg-white rounded-2xl p-6 shadow-2xl">
                  <div className="flex items-center space-x-3 mb-4">
                    <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse-slow"></div>
                    <span className="text-gray-700 font-semibold">AI Assistant Online</span>
                  </div>
                  <div className="space-y-3">
                    <div className="bg-gray-100 rounded-lg p-3">
                      <p className="text-gray-700 text-sm">How can I help you today?</p>
                    </div>
                    <div className="bg-primary-100 rounded-lg p-3 ml-8">
                      <p className="text-primary-700 text-sm">I need help with my API key</p>
                    </div>
                    <div className="bg-gray-100 rounded-lg p-3">
                      <p className="text-gray-700 text-sm">I can help with that! Let me guide you through the process...</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            <StatCard
              icon={MessageSquare}
              label="Tickets Handled"
              value={stats.tickets}
              suffix=""
              color="bg-blue-500"
            />
            <StatCard
              icon={Clock}
              label="Avg Response Time"
              value={stats.responseTime}
              suffix="s"
              color="bg-green-500"
            />
            <StatCard
              icon={CheckCircle}
              label="Satisfaction Rate"
              value={stats.satisfaction}
              suffix="%"
              color="bg-purple-500"
            />
            <StatCard
              icon={Zap}
              label="Uptime"
              value={stats.uptime}
              suffix="%"
              color="bg-yellow-500"
            />
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Why Choose Our AI Support?
            </h2>
            <p className="text-xl text-gray-600">
              Fast, accurate, and available 24/7
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <FeatureCard
              icon={Zap}
              title="Instant Responses"
              description="Get answers in seconds, not hours. Our AI processes your questions instantly."
              color="bg-blue-500"
            />
            <FeatureCard
              icon={Clock}
              title="24/7 Availability"
              description="No waiting for business hours. Our AI assistant works around the clock."
              color="bg-green-500"
            />
            <FeatureCard
              icon={Repeat}
              title="Multi-Channel"
              description="Contact us via Email, WhatsApp, or Web Form. We're everywhere you are."
              color="bg-purple-500"
            />
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              How It Works
            </h2>
            <p className="text-xl text-gray-600">
              Get help in 3 simple steps
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <StepCard
              number={1}
              title="Submit Your Question"
              description="Fill out our support form with your question or issue"
            />
            <StepCard
              number={2}
              title="AI Processes Request"
              description="Our AI analyzes your question and searches our knowledge base"
            />
            <StepCard
              number={3}
              title="Get Instant Help"
              description="Receive a helpful response within seconds"
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="gradient-primary py-20">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-6">
            Ready to Get Help?
          </h2>
          <p className="text-xl text-primary-100 mb-8">
            Our AI assistant is standing by to help you with any questions
          </p>
          <Link
            href="/support"
            className="inline-flex items-center px-8 py-4 bg-white text-primary-600 rounded-xl font-semibold hover:bg-primary-50 transition-all transform hover:scale-105 shadow-lg"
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
    <div className="text-center card-hover">
      <div className={`${color} w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg`}>
        <Icon className="w-8 h-8 text-white" />
      </div>
      <h3 className="text-4xl font-bold text-gray-900 mb-2">
        {value}{suffix}
      </h3>
      <p className="text-gray-600">{label}</p>
    </div>
  )
}

function FeatureCard({ icon: Icon, title, description, color }: {
  icon: any
  title: string
  description: string
  color: string
}) {
  return (
    <div className="bg-white rounded-2xl p-8 shadow-sm card-hover border border-gray-100">
      <div className={`${color} w-14 h-14 rounded-xl flex items-center justify-center mb-6 shadow-md`}>
        <Icon className="w-7 h-7 text-white" />
      </div>
      <h3 className="text-xl font-bold text-gray-900 mb-3">{title}</h3>
      <p className="text-gray-600 leading-relaxed">{description}</p>
    </div>
  )
}

function StepCard({ number, title, description }: {
  number: number
  title: string
  description: string
}) {
  return (
    <div className="text-center">
      <div className="bg-primary-600 text-white w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6 text-2xl font-bold shadow-lg">
        {number}
      </div>
      <h3 className="text-xl font-bold text-gray-900 mb-3">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </div>
  )
}
