'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import Navbar from '@/components/Navbar'
import Footer from '@/components/Footer'
import AnalyticsDashboard from '@/components/AnalyticsDashboard'
import { Loader2 } from 'lucide-react'

export default function AnalyticsPage() {
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  useEffect(() => {
    // Check if user is logged in
    const isLoggedIn = localStorage.getItem('isLoggedIn')
    const username = localStorage.getItem('username')
    const loginTime = localStorage.getItem('loginTime')

    // Check if session is still valid (24 hours)
    if (isLoggedIn === 'true' && loginTime) {
      const loginDate = new Date(loginTime)
      const now = new Date()
      const hoursSinceLogin = (now.getTime() - loginDate.getTime()) / (1000 * 60 * 60)

      if (hoursSinceLogin < 24) {
        setIsAuthenticated(true)
        console.log(`✅ Authenticated as ${username}`)
      } else {
        // Session expired, redirect to login with redirect back to analytics
        console.log('⚠️ Session expired, redirecting to login')
        localStorage.removeItem('isLoggedIn')
        localStorage.removeItem('username')
        localStorage.removeItem('loginTime')
        router.push('/login?redirect=/analytics')
      }
    } else {
      // Not logged in, redirect to login with redirect back to analytics
      console.log('⚠️ Not authenticated, redirecting to login')
      router.push('/login?redirect=/analytics')
    }

    setIsLoading(false)
  }, [router])

  // Show loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-12 h-12 animate-spin text-primary-600 mx-auto mb-4" />
          <p className="text-gray-600">Verifying authentication...</p>
        </div>
      </div>
    )
  }

  // Show analytics dashboard if authenticated
  if (isAuthenticated) {
    return (
      <main className="min-h-screen bg-gray-50">
        <Navbar />
        <AnalyticsDashboard />
        <Footer />
      </main>
    )
  }

  // Return null while redirecting
  return null
}
