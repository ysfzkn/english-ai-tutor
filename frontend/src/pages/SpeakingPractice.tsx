import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Mic, MicOff, Play, RotateCcw, Volume2, CheckCircle2, AlertCircle } from 'lucide-react'

interface FeedbackScore {
  label: string
  score: number
  status: 'good' | 'warning' | 'error'
}

/** Speaking practice page with audio recording and AI feedback */
export default function SpeakingPractice() {
  const [isRecording, setIsRecording] = useState(false)
  const [hasRecording, setHasRecording] = useState(false)
  const [showFeedback, setShowFeedback] = useState(false)

  const prompt = {
    text: "Can you describe your ideal work environment and explain why it helps you be productive?",
    duration: "30-60 seconds",
    level: "B2",
  }

  const mockFeedback: FeedbackScore[] = [
    { label: 'Pronunciation', score: 85, status: 'good' },
    { label: 'Fluency', score: 72, status: 'warning' },
    { label: 'Grammar', score: 92, status: 'good' },
    { label: 'Vocabulary', score: 80, status: 'good' },
  ]

  const handleRecord = () => {
    if (isRecording) {
      setIsRecording(false)
      setHasRecording(true)
    } else {
      setIsRecording(true)
      setHasRecording(false)
      setShowFeedback(false)
    }
  }

  const handleSubmit = () => {
    setShowFeedback(true)
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8 animate-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Speaking Practice</h1>
        <p className="mt-1 text-gray-500">
          Practice your pronunciation and fluency with AI feedback
        </p>
      </div>

      {/* Prompt Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="card p-6"
      >
        <div className="flex items-start justify-between mb-4">
          <div className="badge-primary">Level: {prompt.level}</div>
          <div className="text-sm text-gray-500">{prompt.duration}</div>
        </div>

        <div className="flex items-start gap-4">
          <div className="p-3 rounded-xl bg-primary-100">
            <Volume2 className="h-6 w-6 text-primary-600" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Speaking Prompt</h3>
            <p className="text-gray-700 leading-relaxed">{prompt.text}</p>
          </div>
        </div>

        <button className="mt-4 btn-ghost btn-sm text-primary-600">
          <Volume2 className="h-4 w-4 mr-2" />
          Listen to prompt
        </button>
      </motion.div>

      {/* Recording Area */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="card p-8"
      >
        <div className="flex flex-col items-center">
          {/* Record Button */}
          <button
            onClick={handleRecord}
            className={`w-24 h-24 rounded-full flex items-center justify-center
                      transition-all duration-300 ${
                        isRecording
                          ? 'bg-red-500 shadow-lg shadow-red-500/30 scale-110'
                          : 'bg-primary-500 hover:bg-primary-600 shadow-lg shadow-primary-500/30 hover:scale-105'
                      }`}
          >
            {isRecording ? (
              <MicOff className="h-10 w-10 text-white" />
            ) : (
              <Mic className="h-10 w-10 text-white" />
            )}
          </button>

          {/* Status Text */}
          <p className="mt-4 text-lg font-medium text-gray-900">
            {isRecording ? (
              <span className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-red-500 animate-pulse" />
                Recording...
              </span>
            ) : hasRecording ? (
              'Recording complete'
            ) : (
              'Click to start recording'
            )}
          </p>

          {/* Timer */}
          {isRecording && (
            <p className="mt-2 text-3xl font-mono text-gray-600">0:23</p>
          )}

          {/* Actions */}
          {hasRecording && !showFeedback && (
            <div className="mt-6 flex gap-4">
              <button
                onClick={() => setHasRecording(false)}
                className="btn-secondary btn-md"
              >
                <RotateCcw className="h-4 w-4 mr-2" />
                Re-record
              </button>
              <button onClick={handleSubmit} className="btn-primary btn-md">
                <Play className="h-4 w-4 mr-2" />
                Analyze
              </button>
            </div>
          )}
        </div>
      </motion.div>

      {/* Feedback Section */}
      <AnimatePresence>
        {showFeedback && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="card p-6 space-y-6"
          >
            <h3 className="text-lg font-semibold text-gray-900">Analysis Results</h3>

            {/* Scores */}
            <div className="grid sm:grid-cols-2 gap-4">
              {mockFeedback.map((item) => (
                <div key={item.label} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700">{item.label}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-bold text-gray-900">{item.score}%</span>
                      {item.status === 'good' ? (
                        <CheckCircle2 className="h-4 w-4 text-green-500" />
                      ) : (
                        <AlertCircle className="h-4 w-4 text-amber-500" />
                      )}
                    </div>
                  </div>
                  <div className="progress-bar">
                    <div
                      className={`progress-bar-fill ${
                        item.status === 'good'
                          ? 'bg-green-500'
                          : item.status === 'warning'
                          ? 'bg-amber-500'
                          : 'bg-red-500'
                      }`}
                      style={{ width: `${item.score}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>

            {/* Tips */}
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
              <h4 className="font-medium text-amber-900 mb-2">💡 Tips for improvement</h4>
              <ul className="text-sm text-amber-800 space-y-1">
                <li>• Try to reduce filler words like "um" and "uh"</li>
                <li>• Practice linking words between sentences</li>
                <li>• Great vocabulary usage - keep it up!</li>
              </ul>
            </div>

            {/* Model Answer */}
            <div>
              <button className="btn-outline btn-sm">
                <Volume2 className="h-4 w-4 mr-2" />
                Listen to model answer
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
