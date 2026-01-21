import { motion } from 'framer-motion'
import { TrendingUp, Calendar, Target, Award, BookOpen, Mic, PenTool, Headphones } from 'lucide-react'

const skillProgress = [
  { skill: 'Speaking', icon: Mic, level: 'B1', progress: 75, color: 'from-blue-500 to-cyan-500' },
  { skill: 'Writing', icon: PenTool, level: 'B1', progress: 60, color: 'from-purple-500 to-pink-500' },
  { skill: 'Reading', icon: BookOpen, level: 'B2', progress: 85, color: 'from-green-500 to-emerald-500' },
  { skill: 'Listening', icon: Headphones, level: 'A2', progress: 45, color: 'from-orange-500 to-amber-500' },
]

const weeklyData = [
  { day: 'Mon', minutes: 45 },
  { day: 'Tue', minutes: 30 },
  { day: 'Wed', minutes: 60 },
  { day: 'Thu', minutes: 25 },
  { day: 'Fri', minutes: 50 },
  { day: 'Sat', minutes: 40 },
  { day: 'Sun', minutes: 35 },
]

const achievements = [
  { id: 1, name: '7-Day Streak', icon: '🔥', earned: true },
  { id: 2, name: '100 Words', icon: '📚', earned: true },
  { id: 3, name: 'Perfect Score', icon: '⭐', earned: true },
  { id: 4, name: '30-Day Streak', icon: '🏆', earned: false },
  { id: 5, name: 'Vocabulary Master', icon: '🎓', earned: false },
]

/** Progress tracking page with charts and achievements */
export default function Progress() {
  const maxMinutes = Math.max(...weeklyData.map((d) => d.minutes))

  return (
    <div className="space-y-8 animate-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Your Progress</h1>
        <p className="mt-1 text-gray-500">
          Track your learning journey and celebrate achievements
        </p>
      </div>

      {/* Stats Overview */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Total Study Time', value: '24.5 hours', icon: Calendar, change: '+2.5h this week' },
          { label: 'Current Streak', value: '15 days', icon: TrendingUp, change: 'Personal best!' },
          { label: 'Words Mastered', value: '247', icon: Target, change: '+32 this week' },
          { label: 'Achievements', value: '12', icon: Award, change: '3 more to unlock' },
        ].map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="card p-5"
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm text-gray-500">{stat.label}</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</p>
                <p className="text-xs text-green-600 mt-1">{stat.change}</p>
              </div>
              <div className="p-2 rounded-lg bg-primary-50">
                <stat.icon className="h-5 w-5 text-primary-500" />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Weekly Activity */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="card p-6"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-6">Weekly Activity</h3>
          <div className="flex items-end justify-between gap-2 h-40">
            {weeklyData.map((day) => (
              <div key={day.day} className="flex-1 flex flex-col items-center gap-2">
                <div className="w-full bg-gray-100 rounded-t-lg relative" style={{ height: '100%' }}>
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: `${(day.minutes / maxMinutes) * 100}%` }}
                    transition={{ duration: 0.5, delay: 0.3 }}
                    className="absolute bottom-0 w-full bg-gradient-to-t from-primary-500 to-primary-400 
                             rounded-t-lg"
                  />
                </div>
                <span className="text-xs text-gray-500">{day.day}</span>
              </div>
            ))}
          </div>
          <div className="mt-4 text-center">
            <p className="text-sm text-gray-500">
              Total this week: <span className="font-semibold text-gray-900">4h 25m</span>
            </p>
          </div>
        </motion.div>

        {/* Skill Levels */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="card p-6"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-6">Skill Levels</h3>
          <div className="space-y-5">
            {skillProgress.map((skill) => (
              <div key={skill.skill}>
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-lg bg-gradient-to-br ${skill.color}`}>
                      <skill.icon className="h-4 w-4 text-white" />
                    </div>
                    <span className="font-medium text-gray-900">{skill.skill}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm text-gray-500">{skill.progress}%</span>
                    <span className="badge-primary text-xs">{skill.level}</span>
                  </div>
                </div>
                <div className="progress-bar h-2">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${skill.progress}%` }}
                    transition={{ duration: 0.5, delay: 0.4 }}
                    className={`h-full rounded-full bg-gradient-to-r ${skill.color}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Achievements */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="card p-6"
      >
        <h3 className="text-lg font-semibold text-gray-900 mb-6">Achievements</h3>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-4">
          {achievements.map((achievement) => (
            <div
              key={achievement.id}
              className={`flex flex-col items-center p-4 rounded-xl border-2 transition-all
                        ${
                          achievement.earned
                            ? 'border-primary-200 bg-primary-50'
                            : 'border-gray-200 bg-gray-50 opacity-50'
                        }`}
            >
              <span className="text-4xl mb-2">{achievement.icon}</span>
              <span className="text-sm font-medium text-gray-900 text-center">
                {achievement.name}
              </span>
              {achievement.earned && (
                <span className="text-xs text-primary-600 mt-1">Earned!</span>
              )}
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  )
}
