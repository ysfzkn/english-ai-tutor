import { Outlet } from 'react-router-dom'
import { GraduationCap } from 'lucide-react'

/** Layout for authentication pages with split design */
export default function AuthLayout() {
  return (
    <div className="min-h-screen flex">
      {/* Left side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-to-br from-primary-600 via-primary-500 to-accent-500 p-12">
        <div className="flex flex-col justify-between text-white">
          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-white/20">
              <GraduationCap className="h-7 w-7" />
            </div>
            <span className="text-2xl font-bold">English AI Tutor</span>
          </div>

          {/* Hero content */}
          <div className="max-w-lg">
            <h1 className="text-4xl font-bold leading-tight mb-6">
              Master English with AI-Powered Personalized Learning
            </h1>
            <p className="text-lg opacity-90 mb-8">
              Practice speaking, writing, reading and listening with intelligent 
              tutors that adapt to your level and goals.
            </p>

            {/* Features */}
            <div className="space-y-4">
              {[
                'Personalized learning paths',
                'Real-time pronunciation feedback',
                'IELTS & YDS exam preparation',
                'Smart vocabulary builder',
              ].map((feature) => (
                <div key={feature} className="flex items-center gap-3">
                  <div className="flex h-6 w-6 items-center justify-center rounded-full bg-white/20">
                    <svg className="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
                      <path
                        fillRule="evenodd"
                        d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                        clipRule="evenodd"
                      />
                    </svg>
                  </div>
                  <span>{feature}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Footer */}
          <p className="text-sm opacity-75">
            © 2026 English AI Tutor. Learn smarter, not harder.
          </p>
        </div>
      </div>

      {/* Right side - Auth form */}
      <div className="flex-1 flex items-center justify-center p-8 bg-gray-50">
        <div className="w-full max-w-md">
          <Outlet />
        </div>
      </div>
    </div>
  )
}
