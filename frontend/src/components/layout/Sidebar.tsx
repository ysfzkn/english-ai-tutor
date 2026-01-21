import { NavLink } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Mic, 
  PenTool, 
  BookOpen, 
  BarChart3,
  GraduationCap,
  Settings,
  Flame
} from 'lucide-react'
import { clsx } from 'clsx'
import { useAuthStore } from '@/stores/authStore'

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'Speaking', href: '/speaking', icon: Mic },
  { name: 'Writing', href: '/writing', icon: PenTool },
  { name: 'Vocabulary', href: '/vocabulary', icon: BookOpen },
  { name: 'Progress', href: '/progress', icon: BarChart3 },
]

/** Sidebar navigation with streak display */
export default function Sidebar() {
  const user = useAuthStore((state) => state.user)

  return (
    <div className="hidden lg:fixed lg:inset-y-0 lg:z-50 lg:flex lg:w-72 lg:flex-col">
      <div className="flex grow flex-col gap-y-5 overflow-y-auto bg-white border-r border-gray-200 px-6 pb-4">
        {/* Logo */}
        <div className="flex h-16 shrink-0 items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-primary-500 to-accent-500">
            <GraduationCap className="h-6 w-6 text-white" />
          </div>
          <span className="text-xl font-bold text-gradient">English AI</span>
        </div>

        {/* Streak Card */}
        <div className="rounded-xl bg-gradient-to-r from-orange-500 to-red-500 p-4 text-white">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-white/20">
              <Flame className="h-7 w-7 animate-pulse-slow" />
            </div>
            <div>
              <p className="text-2xl font-bold">15</p>
              <p className="text-sm opacity-90">Day Streak</p>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex flex-1 flex-col">
          <ul role="list" className="flex flex-1 flex-col gap-y-7">
            <li>
              <ul role="list" className="-mx-2 space-y-1">
                {navigation.map((item) => (
                  <li key={item.name}>
                    <NavLink
                      to={item.href}
                      className={({ isActive }) =>
                        clsx(
                          'group flex gap-x-3 rounded-lg p-3 text-sm font-medium transition-all duration-200',
                          isActive
                            ? 'bg-primary-50 text-primary-600'
                            : 'text-gray-700 hover:bg-gray-50 hover:text-gray-900'
                        )
                      }
                    >
                      {({ isActive }) => (
                        <>
                          <item.icon
                            className={clsx(
                              'h-5 w-5 shrink-0 transition-colors',
                              isActive ? 'text-primary-500' : 'text-gray-400 group-hover:text-gray-600'
                            )}
                          />
                          {item.name}
                        </>
                      )}
                    </NavLink>
                  </li>
                ))}
              </ul>
            </li>

            {/* User Profile */}
            <li className="mt-auto">
              <div className="flex items-center gap-3 rounded-lg bg-gray-50 p-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary-100 text-primary-600 font-semibold">
                  {user?.name?.charAt(0).toUpperCase() || 'U'}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {user?.name || 'User'}
                  </p>
                  <p className="text-xs text-gray-500">
                    Level: {user?.level || 'B1'}
                  </p>
                </div>
                <button className="p-2 rounded-lg hover:bg-gray-200 transition-colors">
                  <Settings className="h-5 w-5 text-gray-400" />
                </button>
              </div>
            </li>
          </ul>
        </nav>
      </div>
    </div>
  )
}
