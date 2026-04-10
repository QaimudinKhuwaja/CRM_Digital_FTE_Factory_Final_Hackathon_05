import { Github, Twitter, Linkedin, Bot, ArrowRight } from 'lucide-react'
import Link from 'next/link'

export default function Footer() {
  return (
    <footer className="relative bg-surface-950 border-t border-surface-800/50">
      {/* Subtle gradient overlay */}
      <div className="absolute inset-0 bg-gradient-to-t from-brand-950/10 to-transparent pointer-events-none" />
      
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Brand */}
          <div className="md:col-span-2">
            <div className="flex items-center space-x-3 mb-4">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center">
                <Bot className="w-5 h-5 text-white" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-gray-100">TechCorp Support</h3>
                <p className="text-xs text-gray-500">Powered by AI</p>
              </div>
            </div>
            <p className="text-gray-400 text-sm leading-relaxed max-w-sm">
              24/7 AI-powered customer support for APIFlow products. Instant responses, intelligent routing, and seamless multi-channel communication.
            </p>
            {/* Social Links */}
            <div className="flex space-x-3 mt-6">
              {[
                { icon: Github, href: '#', label: 'GitHub' },
                { icon: Twitter, href: '#', label: 'Twitter' },
                { icon: Linkedin, href: '#', label: 'LinkedIn' },
              ].map(({ icon: Icon, href, label }) => (
                <a
                  key={label}
                  href={href}
                  aria-label={label}
                  className="w-10 h-10 rounded-lg bg-surface-800/50 border border-surface-700/50 flex items-center justify-center text-gray-400 hover:text-gray-200 hover:bg-surface-700/50 hover:border-surface-600/50 transition-all"
                >
                  <Icon className="w-4 h-4" />
                </a>
              ))}
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="text-sm font-semibold text-gray-200 mb-4 uppercase tracking-wider">Product</h4>
            <ul className="space-y-3">
              {[
                { href: '/support', label: 'Get Support' },
                { href: '/track', label: 'Track Ticket' },
                { href: '/analytics', label: 'Analytics Dashboard' },
              ].map(({ href, label }) => (
                <li key={href}>
                  <Link href={href} className="text-sm text-gray-400 hover:text-gray-200 transition-colors flex items-center group">
                    <ArrowRight className="w-3 h-3 mr-2 opacity-0 -translate-x-1 group-hover:opacity-100 group-hover:translate-x-0 transition-all" />
                    {label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h4 className="text-sm font-semibold text-gray-200 mb-4 uppercase tracking-wider">Contact</h4>
            <ul className="space-y-3 text-sm text-gray-400">
              <li>support@techcorp-api.com</li>
              <li>+1 (415) 555-0123</li>
              <li className="flex items-center text-success-400">
                <span className="w-2 h-2 bg-success-500 rounded-full mr-2 animate-pulse" />
                24/7 AI Support Online
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="pt-8 border-t border-surface-800/50 flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-sm text-gray-500">&copy; 2026 TechCorp SaaS. All rights reserved.</p>
          <div className="flex items-center space-x-4 text-sm text-gray-500">
            <a href="#" className="hover:text-gray-300 transition-colors">Privacy Policy</a>
            <span>•</span>
            <a href="#" className="hover:text-gray-300 transition-colors">Terms of Service</a>
          </div>
        </div>
      </div>
    </footer>
  )
}
