import { useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { BookOpen, CheckCircle2, Circle, Clock, ArrowRight } from 'lucide-react'

const lessonContent = {
  technical: {
    title: 'Technical English - APIs',
    description: 'Learn vocabulary and expressions for discussing APIs and web services',
    duration: '25 min',
    level: 'B2',
    sections: [
      { id: 1, title: 'Introduction to API Terminology', completed: true },
      { id: 2, title: 'REST vs GraphQL Vocabulary', completed: true },
      { id: 3, title: 'Common API Error Messages', completed: false },
      { id: 4, title: 'Practice Exercises', completed: false },
    ],
  },
}

/** Lesson player page with sections and exercises */
export default function LessonPage() {
  const { moduleId } = useParams<{ moduleId: string }>()
  const lesson = lessonContent.technical // In real app, fetch based on moduleId

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-in">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="card p-6"
      >
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="badge-primary">{lesson.level}</span>
              <span className="flex items-center text-sm text-gray-500">
                <Clock className="h-4 w-4 mr-1" />
                {lesson.duration}
              </span>
            </div>
            <h1 className="text-2xl font-bold text-gray-900">{lesson.title}</h1>
            <p className="mt-2 text-gray-500">{lesson.description}</p>
          </div>
          <div className="p-3 rounded-xl bg-primary-50">
            <BookOpen className="h-8 w-8 text-primary-500" />
          </div>
        </div>

        {/* Progress */}
        <div className="mt-6">
          <div className="flex justify-between text-sm mb-2">
            <span className="text-gray-500">Progress</span>
            <span className="font-medium text-gray-900">50%</span>
          </div>
          <div className="progress-bar h-2">
            <div className="progress-bar-fill" style={{ width: '50%' }} />
          </div>
        </div>
      </motion.div>

      {/* Sections */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="card divide-y divide-gray-100"
      >
        {lesson.sections.map((section, index) => (
          <div
            key={section.id}
            className={`p-5 flex items-center justify-between cursor-pointer
                      transition-colors hover:bg-gray-50
                      ${section.completed ? 'opacity-60' : ''}`}
          >
            <div className="flex items-center gap-4">
              {section.completed ? (
                <CheckCircle2 className="h-6 w-6 text-green-500" />
              ) : (
                <Circle className="h-6 w-6 text-gray-300" />
              )}
              <div>
                <span className="text-sm text-gray-500">Section {index + 1}</span>
                <h3 className="font-medium text-gray-900">{section.title}</h3>
              </div>
            </div>
            <ArrowRight className="h-5 w-5 text-gray-400" />
          </div>
        ))}
      </motion.div>

      {/* Continue Button */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="flex justify-center"
      >
        <button className="btn-primary btn-lg">
          Continue Learning
          <ArrowRight className="h-5 w-5 ml-2" />
        </button>
      </motion.div>
    </div>
  )
}
