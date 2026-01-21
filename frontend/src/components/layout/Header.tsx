import { Bell, Search, Menu } from 'lucide-react'

/** Top header with search and notifications */
export default function Header() {
  return (
    <header className="sticky top-0 z-40 bg-white/80 backdrop-blur-lg border-b border-gray-200">
      <div className="flex h-16 items-center gap-x-4 px-4 sm:gap-x-6 sm:px-6 lg:px-8">
        {/* Mobile menu button */}
        <button
          type="button"
          className="lg:hidden -m-2.5 p-2.5 text-gray-700"
        >
          <Menu className="h-6 w-6" />
        </button>

        {/* Separator */}
        <div className="h-6 w-px bg-gray-200 lg:hidden" />

        {/* Search */}
        <div className="flex flex-1 gap-x-4 self-stretch lg:gap-x-6">
          <div className="relative flex flex-1 items-center">
            <Search className="pointer-events-none absolute left-3 h-5 w-5 text-gray-400" />
            <input
              type="search"
              placeholder="Search lessons, vocabulary..."
              className="h-10 w-full max-w-md rounded-lg border-0 bg-gray-100 pl-10 pr-4 
                       text-gray-900 placeholder:text-gray-400
                       focus:ring-2 focus:ring-primary-500 focus:bg-white
                       transition-all duration-200"
            />
          </div>

          {/* Right side actions */}
          <div className="flex items-center gap-x-4">
            {/* Daily goal */}
            <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full bg-primary-50">
              <div className="w-24 h-2 rounded-full bg-primary-200 overflow-hidden">
                <div 
                  className="h-full rounded-full bg-primary-500 transition-all duration-500"
                  style={{ width: '75%' }}
                />
              </div>
              <span className="text-xs font-medium text-primary-700">75%</span>
            </div>

            {/* Notifications */}
            <button
              type="button"
              className="relative -m-2.5 p-2.5 text-gray-400 hover:text-gray-500 transition-colors"
            >
              <Bell className="h-6 w-6" />
              <span className="absolute top-1 right-1 h-2.5 w-2.5 rounded-full bg-red-500 ring-2 ring-white" />
            </button>
          </div>
        </div>
      </div>
    </header>
  )
}
