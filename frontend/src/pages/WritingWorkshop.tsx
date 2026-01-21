import { useState } from 'react'
import { motion } from 'framer-motion'
import { PenTool, Send, Sparkles, AlertCircle, CheckCircle2, BookOpen } from 'lucide-react'

/** Writing workshop with real-time feedback and IELTS scoring */
export default function WritingWorkshop() {
  const [text, setText] = useState('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [feedback, setFeedback] = useState<null | {
    score: number
    criteria: { name: string; score: number }[]
    suggestions: string[]
  }>(null)

  const task = {
    type: 'IELTS Task 2',
    prompt: 'Some people believe that technology has made our lives more complicated. Others think it has made life easier. Discuss both views and give your own opinion.',
    wordLimit: '250-300 words',
    timeLimit: '40 minutes',
  }

  const wordCount = text.trim().split(/\s+/).filter(Boolean).length

  const handleSubmit = async () => {
    setIsAnalyzing(true)
    // Simulate API call
    await new Promise((resolve) => setTimeout(resolve, 2000))
    setFeedback({
      score: 6.5,
      criteria: [
        { name: 'Task Achievement', score: 7 },
        { name: 'Coherence & Cohesion', score: 6 },
        { name: 'Lexical Resource', score: 7 },
        { name: 'Grammar', score: 6 },
      ],
      suggestions: [
        'Consider using more sophisticated linking phrases',
        'Vary your sentence structures for a higher band score',
        'Good use of topic-specific vocabulary',
      ],
    })
    setIsAnalyzing(false)
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6 animate-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Writing Workshop</h1>
        <p className="mt-1 text-gray-500">
          Practice essay writing with AI-powered IELTS band scoring
        </p>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Writing Area */}
        <div className="lg:col-span-2 space-y-4">
          {/* Task Card */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="card p-5"
          >
            <div className="flex items-center gap-2 mb-3">
              <span className="badge-primary">{task.type}</span>
              <span className="text-sm text-gray-500">{task.wordLimit}</span>
            </div>
            <p className="text-gray-800 leading-relaxed">{task.prompt}</p>
          </motion.div>

          {/* Text Editor */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="card"
          >
            <div className="p-4 border-b border-gray-100 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <PenTool className="h-5 w-5 text-gray-400" />
                <span className="font-medium text-gray-900">Your Essay</span>
              </div>
              <div className={`text-sm ${wordCount >= 250 ? 'text-green-600' : 'text-gray-500'}`}>
                {wordCount} / 300 words
              </div>
            </div>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Start writing your essay here..."
              className="w-full h-96 p-4 resize-none focus:outline-none text-gray-800 
                       placeholder-gray-400 leading-relaxed"
            />
            <div className="p-4 border-t border-gray-100 flex justify-end">
              <button
                onClick={handleSubmit}
                disabled={wordCount < 50 || isAnalyzing}
                className="btn-primary btn-md"
              >
                {isAnalyzing ? (
                  <>
                    <Sparkles className="h-4 w-4 mr-2 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Send className="h-4 w-4 mr-2" />
                    Get Feedback
                  </>
                )}
              </button>
            </div>
          </motion.div>
        </div>

        {/* Feedback Panel */}
        <div className="space-y-4">
          {feedback ? (
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="card p-5 space-y-5"
            >
              {/* Overall Score */}
              <div className="text-center">
                <div className="inline-flex items-center justify-center w-20 h-20 
                              rounded-full bg-gradient-to-br from-primary-500 to-accent-500">
                  <span className="text-3xl font-bold text-white">{feedback.score}</span>
                </div>
                <p className="mt-2 text-sm text-gray-500">IELTS Band Score</p>
              </div>

              {/* Criteria Breakdown */}
              <div className="space-y-3">
                {feedback.criteria.map((criterion) => (
                  <div key={criterion.name}>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-gray-600">{criterion.name}</span>
                      <span className="font-medium">{criterion.score}</span>
                    </div>
                    <div className="progress-bar">
                      <div
                        className="progress-bar-fill"
                        style={{ width: `${(criterion.score / 9) * 100}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              {/* Suggestions */}
              <div>
                <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                  <Sparkles className="h-4 w-4 text-amber-500" />
                  Suggestions
                </h4>
                <ul className="space-y-2">
                  {feedback.suggestions.map((suggestion, i) => (
                    <li key={i} className="text-sm text-gray-600 flex items-start gap-2">
                      {suggestion.includes('Good') ? (
                        <CheckCircle2 className="h-4 w-4 text-green-500 shrink-0 mt-0.5" />
                      ) : (
                        <AlertCircle className="h-4 w-4 text-amber-500 shrink-0 mt-0.5" />
                      )}
                      {suggestion}
                    </li>
                  ))}
                </ul>
              </div>
            </motion.div>
          ) : (
            <div className="card p-5 text-center">
              <BookOpen className="h-12 w-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500 text-sm">
                Write at least 50 words to get AI feedback
              </p>
            </div>
          )}

          {/* Tips Card */}
          <div className="card p-5 bg-primary-50 border-primary-100">
            <h4 className="font-medium text-primary-900 mb-2">✨ Writing Tips</h4>
            <ul className="text-sm text-primary-800 space-y-1">
              <li>• Plan your structure before writing</li>
              <li>• Use clear topic sentences</li>
              <li>• Support ideas with examples</li>
              <li>• Check your conclusion addresses the question</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
