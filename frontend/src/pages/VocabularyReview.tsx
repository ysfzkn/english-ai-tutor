import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Volume2, RotateCcw, Check, X, ChevronLeft, ChevronRight } from 'lucide-react'

interface VocabularyCard {
  id: string
  word: string
  phonetic: string
  definition: string
  examples: string[]
  partOfSpeech: string
}

const sampleCards: VocabularyCard[] = [
  {
    id: '1',
    word: 'Ephemeral',
    phonetic: '/ɪˈfem(ə)r(ə)l/',
    definition: 'Lasting for a very short time; transitory',
    examples: [
      'Fame in the modern world is often ephemeral.',
      'The ephemeral beauty of cherry blossoms.',
    ],
    partOfSpeech: 'adjective',
  },
  {
    id: '2',
    word: 'Ubiquitous',
    phonetic: '/juːˈbɪkwɪtəs/',
    definition: 'Present, appearing, or found everywhere',
    examples: [
      'Smartphones have become ubiquitous in modern society.',
      'The ubiquitous presence of social media.',
    ],
    partOfSpeech: 'adjective',
  },
  {
    id: '3',
    word: 'Pragmatic',
    phonetic: '/præɡˈmætɪk/',
    definition: 'Dealing with things sensibly and realistically',
    examples: [
      'We need a pragmatic approach to the problem.',
      'She was pragmatic about her career choices.',
    ],
    partOfSpeech: 'adjective',
  },
]

const qualityButtons = [
  { quality: 1, label: 'Again', color: 'bg-red-500', time: '<1m' },
  { quality: 2, label: 'Hard', color: 'bg-orange-500', time: '<10m' },
  { quality: 3, label: 'Good', color: 'bg-blue-500', time: '1d' },
  { quality: 4, label: 'Easy', color: 'bg-green-500', time: '4d' },
]

/** Vocabulary review with spaced repetition flashcards */
export default function VocabularyReview() {
  const [currentIndex, setCurrentIndex] = useState(0)
  const [isFlipped, setIsFlipped] = useState(false)
  const [completedCount, setCompletedCount] = useState(0)

  const currentCard = sampleCards[currentIndex]
  const totalCards = sampleCards.length

  const handleFlip = () => {
    setIsFlipped(!isFlipped)
  }

  const handleQuality = (quality: number) => {
    setIsFlipped(false)
    setCompletedCount((c) => c + 1)
    
    // Move to next card
    setTimeout(() => {
      if (currentIndex < totalCards - 1) {
        setCurrentIndex(currentIndex + 1)
      }
    }, 300)
  }

  const handlePrevious = () => {
    if (currentIndex > 0) {
      setIsFlipped(false)
      setCurrentIndex(currentIndex - 1)
    }
  }

  const handleNext = () => {
    if (currentIndex < totalCards - 1) {
      setIsFlipped(false)
      setCurrentIndex(currentIndex + 1)
    }
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6 animate-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Vocabulary Review</h1>
          <p className="mt-1 text-gray-500">
            {totalCards} cards • {totalCards - completedCount} remaining
          </p>
        </div>
        <div className="text-right">
          <p className="text-2xl font-bold text-primary-600">{completedCount}/{totalCards}</p>
          <p className="text-sm text-gray-500">reviewed</p>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="progress-bar h-2">
        <motion.div
          className="progress-bar-fill bg-gradient-to-r from-primary-500 to-accent-500"
          initial={{ width: 0 }}
          animate={{ width: `${(completedCount / totalCards) * 100}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>

      {/* Flashcard */}
      <div className="perspective-1000">
        <motion.div
          className="relative w-full h-80 cursor-pointer"
          onClick={handleFlip}
          style={{ transformStyle: 'preserve-3d' }}
          animate={{ rotateY: isFlipped ? 180 : 0 }}
          transition={{ duration: 0.6 }}
        >
          {/* Front of card */}
          <div
            className="absolute inset-0 card flex flex-col items-center justify-center p-8
                      backface-hidden"
            style={{ backfaceVisibility: 'hidden' }}
          >
            <span className="badge-primary mb-4">{currentCard.partOfSpeech}</span>
            <h2 className="text-4xl font-bold text-gray-900 mb-2">{currentCard.word}</h2>
            <p className="text-lg text-gray-500 mb-4">{currentCard.phonetic}</p>
            <button
              onClick={(e) => {
                e.stopPropagation()
                // Play audio
              }}
              className="btn-ghost btn-sm text-primary-600"
            >
              <Volume2 className="h-5 w-5" />
            </button>
            <p className="mt-6 text-sm text-gray-400">Tap to reveal definition</p>
          </div>

          {/* Back of card */}
          <div
            className="absolute inset-0 card flex flex-col items-center justify-center p-8
                      backface-hidden"
            style={{ 
              backfaceVisibility: 'hidden',
              transform: 'rotateY(180deg)',
            }}
          >
            <h3 className="text-xl font-semibold text-gray-900 mb-4">Definition</h3>
            <p className="text-lg text-gray-700 text-center mb-6">
              {currentCard.definition}
            </p>
            <div className="w-full">
              <h4 className="text-sm font-medium text-gray-500 mb-2">Examples:</h4>
              <ul className="space-y-2">
                {currentCard.examples.map((example, i) => (
                  <li key={i} className="text-sm text-gray-600 italic">
                    "{example}"
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Quality Buttons */}
      <AnimatePresence>
        {isFlipped && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="space-y-4"
          >
            <p className="text-center text-sm text-gray-500">How well did you know this?</p>
            <div className="grid grid-cols-4 gap-3">
              {qualityButtons.map((btn) => (
                <button
                  key={btn.quality}
                  onClick={() => handleQuality(btn.quality)}
                  className={`${btn.color} text-white rounded-xl py-4 px-3 
                            hover:opacity-90 transition-opacity`}
                >
                  <div className="text-lg font-semibold">{btn.label}</div>
                  <div className="text-xs opacity-80">{btn.time}</div>
                </button>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Navigation */}
      <div className="flex items-center justify-between">
        <button
          onClick={handlePrevious}
          disabled={currentIndex === 0}
          className="btn-ghost btn-md disabled:opacity-50"
        >
          <ChevronLeft className="h-5 w-5 mr-1" />
          Previous
        </button>
        <span className="text-sm text-gray-500">
          {currentIndex + 1} / {totalCards}
        </span>
        <button
          onClick={handleNext}
          disabled={currentIndex === totalCards - 1}
          className="btn-ghost btn-md disabled:opacity-50"
        >
          Next
          <ChevronRight className="h-5 w-5 ml-1" />
        </button>
      </div>
    </div>
  )
}
