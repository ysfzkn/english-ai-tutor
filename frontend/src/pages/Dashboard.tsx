import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { 
  Mic, 
  PenTool, 
  BookOpen, 
  Headphones,
  ArrowRight,
  Play,
  Trophy,
  Target,
  TrendingUp,
  Clock
} from 'lucide-react'
import { useAuthStore } from '@/stores/authStore'

const modules = [
  {
    id: 'speaking',
    title: 'Speaking Practice',
    description: 'Practice pronunciation and fluency with AI',
    icon: Mic,
    color: 'from-blue-500 to-cyan-500',
    progress: 75,
    href: '/speaking',
  },
  {
    id: 'writing',
    title: 'Writing Workshop',
    description: 'Improve your essays and emails',
    icon: PenTool,
    color: 'from-purple-500 to-pink-500',
    progress: 60,
    href: '/writing',
  },
  {
    id: 'vocabulary',
    title: 'Vocabulary Builder',
    description: 'Learn new words with spaced repetition',
    icon: BookOpen,
    color: 'from-green-500 to-emerald-500',
    progress: 45,
    href: '/vocabulary',
  },
  {
    id: 'listening',
    title: 'Listening Skills',
    description: 'Understand native speakers better',
    icon: Headphones,
    color: 'from-orange-500 to-amber-500',
    progress: 30,
    href: '/lesson/listening',
  },
]

const quickActions = [
  { label: '5-min Speaking', icon: Mic, href: '/speaking' },
  { label: 'Review Cards', icon: BookOpen, href: '/vocabulary' },
  { label: 'Daily Test', icon: Target, href: '/assessment' },
]

const recentActivity = [
  { type: 'lesson', title: 'Technical English - APIs', time: '2 hours ago', score: 85 },
  { type: 'vocabulary', title: 'Reviewed 20 words', time: 'Yesterday', score: 90 },
  { type: 'speaking', title: 'Interview Practice', time: '2 days ago', score: 78 },
]

/** Dashboard with learning overview and quick actions */
export default function Dashboard() {
  const user = useAuthStore((state) => state.user)

  return (
    <div className="space-y-8 animate-in">
      {/* Welcome Section */}
      <section className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-gray-900">
            Good morning, {user?.name?.split(' ')[0] || 'Learner'}! 👋
          </h1>
          <p className="mt-1 text-gray-500">
            Ready to continue your English journey?
          </p>
        </div>
        <div className="flex items-center gap-3">
          <div className="px-4 py-2 rounded-xl bg-primary-50 border border-primary-100">
            <span className="text-sm text-primary-700">
              Level: <strong>{user?.level || 'B1'}</strong> → C1
            </span>
          </div>
        </div>
      </section>

      {/* Stats Cards */}
      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Study Streak', value: '15 days', icon: Trophy, color: 'text-orange-500' },
          { label: 'This Week', value: '4.5 hours', icon: Clock, color: 'text-blue-500' },
          { label: 'Words Learned', value: '247', icon: BookOpen, color: 'text-green-500' },
          { label: 'Accuracy', value: '82%', icon: TrendingUp, color: 'text-purple-500' },
        ].map((stat) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="card p-4"
          >
            <div className="flex items-center gap-3">
              <div className={`p-2 rounded-lg bg-gray-50 ${stat.color}`}>
                <stat.icon className="h-5 w-5" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                <p className="text-sm text-gray-500">{stat.label}</p>
              </div>
            </div>
          </motion.div>
        ))}
      </section>

      {/* Quick Actions */}
      <section>
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Practice</h2>
        <div className="flex gap-3 overflow-x-auto pb-2">
          {quickActions.map((action) => (
            <Link
              key={action.label}
              to={action.href}
              className="flex items-center gap-2 px-4 py-2 rounded-full bg-white border 
                       border-gray-200 hover:border-primary-300 hover:bg-primary-50
                       transition-all duration-200 whitespace-nowrap"
            >
              <action.icon className="h-4 w-4 text-primary-500" />
              <span className="text-sm font-medium text-gray-700">{action.label}</span>
            </Link>
          ))}
        </div>
      </section>

      {/* Learning Modules */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Continue Learning</h2>
          <Link 
            to="/lessons" 
            className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1"
          >
            View all <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {modules.map((module, index) => (
            <motion.div
              key={module.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
            >
              <Link
                to={module.href}
                className="card-hover block p-5 group"
              >
                {/* Icon */}
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${module.color} 
                              flex items-center justify-center mb-4 
                              group-hover:scale-110 transition-transform duration-300`}>
                  <module.icon className="h-6 w-6 text-white" />
                </div>

                {/* Content */}
                <h3 className="font-semibold text-gray-900 mb-1">{module.title}</h3>
                <p className="text-sm text-gray-500 mb-4">{module.description}</p>

                {/* Progress */}
                <div className="space-y-2">
                  <div className="flex justify-between text-xs">
                    <span className="text-gray-500">Progress</span>
                    <span className="font-medium text-gray-700">{module.progress}%</span>
                  </div>
                  <div className="progress-bar">
                    <div 
                      className="progress-bar-fill"
                      style={{ width: `${module.progress}%` }}
                    />
                  </div>
                </div>

                {/* Continue button */}
                <div className="mt-4 flex items-center text-sm font-medium text-primary-600 
                              group-hover:text-primary-700">
                  <Play className="h-4 w-4 mr-1" />
                  Continue
                </div>
              </Link>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Recent Activity */}
      <section>
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h2>
        <div className="card divide-y divide-gray-100">
          {recentActivity.map((activity, index) => (
            <div key={index} className="flex items-center justify-between p-4">
              <div className="flex items-center gap-4">
                <div className="w-10 h-10 rounded-full bg-gray-100 flex items-center justify-center">
                  {activity.type === 'lesson' && <BookOpen className="h-5 w-5 text-gray-600" />}
                  {activity.type === 'vocabulary' && <Target className="h-5 w-5 text-gray-600" />}
                  {activity.type === 'speaking' && <Mic className="h-5 w-5 text-gray-600" />}
                </div>
                <div>
                  <p className="font-medium text-gray-900">{activity.title}</p>
                  <p className="text-sm text-gray-500">{activity.time}</p>
                </div>
              </div>
              <div className="badge-success">
                {activity.score}%
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
