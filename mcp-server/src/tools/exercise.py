"""Exercise generation tool for language practice."""

import random
from typing import Any

# Exercise templates organized by level and type
FILL_BLANK_TEMPLATES = {
    "A1": [
        {"sentence": "I ___ a student.", "answer": "am", "options": ["am", "is", "are"]},
        {"sentence": "She ___ to school every day.", "answer": "goes", "options": ["go", "goes", "going"]},
        {"sentence": "They ___ playing football.", "answer": "are", "options": ["is", "am", "are"]},
        {"sentence": "He ___ a book now.", "answer": "is reading", "options": ["is reading", "reads", "read"]},
        {"sentence": "We ___ breakfast at 8 AM.", "answer": "have", "options": ["have", "has", "having"]},
    ],
    "A2": [
        {"sentence": "I ___ to London last year.", "answer": "went", "options": ["go", "went", "gone"]},
        {"sentence": "She has ___ here for two years.", "answer": "lived", "options": ["live", "living", "lived"]},
        {"sentence": "If it rains, I ___ stay home.", "answer": "will", "options": ["will", "would", "can"]},
        {"sentence": "The book ___ written by Shakespeare.", "answer": "was", "options": ["is", "was", "were"]},
        {"sentence": "I ___ never been to Japan.", "answer": "have", "options": ["have", "has", "had"]},
    ],
    "B1": [
        {"sentence": "If I ___ rich, I would travel the world.", "answer": "were", "options": ["am", "was", "were"]},
        {"sentence": "By next year, I ___ graduated.", "answer": "will have", "options": ["will", "will have", "have"]},
        {"sentence": "The meeting ___ postponed until Monday.", "answer": "has been", "options": ["has", "has been", "is being"]},
        {"sentence": "I wish I ___ more time to study.", "answer": "had", "options": ["have", "had", "would have"]},
        {"sentence": "He acts as if he ___ everything.", "answer": "knew", "options": ["knows", "knew", "knowing"]},
    ],
    "B2": [
        {"sentence": "Had I known, I ___ helped you.", "answer": "would have", "options": ["will have", "would have", "could"]},
        {"sentence": "The project ___ completed by the deadline.", "answer": "should be", "options": ["should be", "should have", "will"]},
        {"sentence": "Not until later ___ the truth.", "answer": "did I realize", "options": ["I realized", "did I realize", "I did realize"]},
        {"sentence": "___ the circumstances, we decided to postpone.", "answer": "Given", "options": ["Given", "Giving", "To give"]},
        {"sentence": "Rarely ___ such dedication.", "answer": "have I seen", "options": ["I have seen", "have I seen", "I saw"]},
    ],
}

MULTIPLE_CHOICE_TEMPLATES = {
    "A1": [
        {
            "question": "What is the plural of 'child'?",
            "options": ["childs", "children", "childrens", "child"],
            "answer": "children",
        },
        {
            "question": "Which word means 'happy'?",
            "options": ["sad", "angry", "joyful", "tired"],
            "answer": "joyful",
        },
    ],
    "A2": [
        {
            "question": "Which sentence is correct?",
            "options": [
                "She don't like coffee.",
                "She doesn't likes coffee.",
                "She doesn't like coffee.",
                "She not like coffee.",
            ],
            "answer": "She doesn't like coffee.",
        },
    ],
    "B1": [
        {
            "question": "Choose the correct word: 'The news ___ very surprising.'",
            "options": ["were", "was", "are", "have been"],
            "answer": "was",
        },
    ],
    "B2": [
        {
            "question": "Which sentence uses the subjunctive correctly?",
            "options": [
                "I suggest he goes to the doctor.",
                "I suggest he go to the doctor.",
                "I suggest he went to the doctor.",
                "I suggest he to go to the doctor.",
            ],
            "answer": "I suggest he go to the doctor.",
        },
    ],
}


class ExerciseTool:
    """Generates language learning exercises."""

    async def generate(self, args: dict[str, Any]) -> dict[str, Any]:
        """Generate exercises based on parameters.

        Args:
            args: Parameters including type, level, topic, skill, count.

        Returns:
            Generated exercises with answers and explanations.
        """
        exercise_type = args.get("type", "fill_blank")
        level = args.get("level", "B1")
        count = min(args.get("count", 5), 10)
        skill = args.get("skill", "grammar")
        topic = args.get("topic")

        generators = {
            "fill_blank": self._generate_fill_blank,
            "multiple_choice": self._generate_multiple_choice,
            "matching": self._generate_matching,
            "reorder": self._generate_reorder,
            "transform": self._generate_transform,
        }

        generator = generators.get(exercise_type, self._generate_fill_blank)
        exercises = await generator(level, count, skill, topic)

        return {
            "type": exercise_type,
            "level": level,
            "skill": skill,
            "topic": topic,
            "count": len(exercises),
            "exercises": exercises,
        }

    async def _generate_fill_blank(
        self,
        level: str,
        count: int,
        skill: str,
        topic: str | None,
    ) -> list[dict[str, Any]]:
        """Generate fill-in-the-blank exercises."""
        templates = FILL_BLANK_TEMPLATES.get(level, FILL_BLANK_TEMPLATES["B1"])
        selected = random.sample(templates, min(count, len(templates)))

        exercises = []
        for i, template in enumerate(selected, 1):
            exercises.append({
                "id": i,
                "sentence": template["sentence"],
                "options": random.sample(template["options"], len(template["options"])),
                "correct_answer": template["answer"],
                "hint": f"Think about the verb form needed here.",
            })

        return exercises

    async def _generate_multiple_choice(
        self,
        level: str,
        count: int,
        skill: str,
        topic: str | None,
    ) -> list[dict[str, Any]]:
        """Generate multiple choice questions."""
        templates = MULTIPLE_CHOICE_TEMPLATES.get(level, MULTIPLE_CHOICE_TEMPLATES["B1"])
        selected = random.sample(templates, min(count, len(templates)))

        exercises = []
        for i, template in enumerate(selected, 1):
            shuffled_options = random.sample(template["options"], len(template["options"]))
            exercises.append({
                "id": i,
                "question": template["question"],
                "options": shuffled_options,
                "correct_answer": template["answer"],
            })

        return exercises

    async def _generate_matching(
        self,
        level: str,
        count: int,
        skill: str,
        topic: str | None,
    ) -> list[dict[str, Any]]:
        """Generate matching exercises (word-definition pairs)."""
        word_pairs = {
            "A1": [
                ("happy", "feeling or showing pleasure"),
                ("sad", "feeling or showing sorrow"),
                ("big", "of considerable size"),
                ("small", "of limited size"),
                ("fast", "moving quickly"),
            ],
            "B1": [
                ("abundant", "existing in large quantities"),
                ("scarce", "insufficient for the demand"),
                ("diligent", "showing care and effort"),
                ("negligent", "failing to take proper care"),
                ("eloquent", "fluent and persuasive in speaking"),
            ],
        }

        pairs = word_pairs.get(level, word_pairs["B1"])
        selected = random.sample(pairs, min(count, len(pairs)))

        words = [p[0] for p in selected]
        definitions = [p[1] for p in selected]
        random.shuffle(definitions)

        return [{
            "words": words,
            "definitions": definitions,
            "correct_pairs": {p[0]: p[1] for p in selected},
        }]

    async def _generate_reorder(
        self,
        level: str,
        count: int,
        skill: str,
        topic: str | None,
    ) -> list[dict[str, Any]]:
        """Generate sentence reordering exercises."""
        sentences = {
            "A1": [
                "I go to school every day.",
                "She likes to read books.",
                "They are playing in the park.",
            ],
            "B1": [
                "Despite the rain, we decided to continue our journey.",
                "Having finished his homework, he went out to play.",
                "The more I practice, the better I become.",
            ],
        }

        level_sentences = sentences.get(level, sentences["B1"])
        selected = random.sample(level_sentences, min(count, len(level_sentences)))

        exercises = []
        for i, sentence in enumerate(selected, 1):
            words = sentence.replace(".", "").replace(",", "").split()
            shuffled = words.copy()
            random.shuffle(shuffled)

            exercises.append({
                "id": i,
                "shuffled_words": shuffled,
                "correct_sentence": sentence,
            })

        return exercises

    async def _generate_transform(
        self,
        level: str,
        count: int,
        skill: str,
        topic: str | None,
    ) -> list[dict[str, Any]]:
        """Generate sentence transformation exercises."""
        transformations = {
            "A2": [
                {
                    "original": "She plays tennis.",
                    "instruction": "Make this sentence negative.",
                    "answer": "She doesn't play tennis.",
                },
                {
                    "original": "They went to the cinema.",
                    "instruction": "Change to a question.",
                    "answer": "Did they go to the cinema?",
                },
            ],
            "B1": [
                {
                    "original": "People say that he is very rich.",
                    "instruction": "Rewrite using passive voice.",
                    "answer": "He is said to be very rich.",
                },
                {
                    "original": "I didn't have breakfast, so I'm hungry.",
                    "instruction": "Rewrite using 'If'.",
                    "answer": "If I had had breakfast, I wouldn't be hungry.",
                },
            ],
        }

        level_transforms = transformations.get(level, transformations["B1"])
        selected = random.sample(level_transforms, min(count, len(level_transforms)))

        exercises = []
        for i, transform in enumerate(selected, 1):
            exercises.append({
                "id": i,
                "original_sentence": transform["original"],
                "instruction": transform["instruction"],
                "correct_answer": transform["answer"],
            })

        return exercises
