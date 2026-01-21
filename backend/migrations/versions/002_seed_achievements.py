"""Seed initial achievement definitions.

Revision ID: 002_seed_achievements
Revises: 001_initial
Create Date: 2026-01-20

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import json

# revision identifiers, used by Alembic.
revision: str = '002_seed_achievements'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Achievement definitions
ACHIEVEMENTS = [
    # Streak achievements
    {
        'name': 'First Step',
        'description': 'Complete your first learning session',
        'type': 'milestone',
        'criteria': {'sessions_completed': 1},
        'points': 10,
        'icon': '🎯',
        'is_secret': False,
    },
    {
        'name': '3-Day Streak',
        'description': 'Practice 3 days in a row',
        'type': 'streak',
        'criteria': {'streak_days': 3},
        'points': 20,
        'icon': '🔥',
        'is_secret': False,
    },
    {
        'name': '7-Day Streak',
        'description': 'Practice 7 days in a row',
        'type': 'streak',
        'criteria': {'streak_days': 7},
        'points': 50,
        'icon': '🔥',
        'is_secret': False,
    },
    {
        'name': '30-Day Streak',
        'description': 'Practice 30 days in a row',
        'type': 'streak',
        'criteria': {'streak_days': 30},
        'points': 200,
        'icon': '🏆',
        'is_secret': False,
    },
    {
        'name': '100-Day Streak',
        'description': 'Practice 100 days in a row',
        'type': 'streak',
        'criteria': {'streak_days': 100},
        'points': 500,
        'icon': '👑',
        'is_secret': False,
    },
    # Vocabulary achievements
    {
        'name': 'Word Collector',
        'description': 'Learn 50 new words',
        'type': 'milestone',
        'criteria': {'words_learned': 50},
        'points': 30,
        'icon': '📚',
        'is_secret': False,
    },
    {
        'name': 'Vocabulary Builder',
        'description': 'Learn 100 new words',
        'type': 'milestone',
        'criteria': {'words_learned': 100},
        'points': 75,
        'icon': '📖',
        'is_secret': False,
    },
    {
        'name': 'Vocabulary Master',
        'description': 'Learn 500 new words',
        'type': 'mastery',
        'criteria': {'words_learned': 500},
        'points': 300,
        'icon': '🎓',
        'is_secret': False,
    },
    # Skill achievements
    {
        'name': 'Speaking Star',
        'description': 'Complete 20 speaking exercises',
        'type': 'milestone',
        'criteria': {'speaking_exercises': 20},
        'points': 50,
        'icon': '🎤',
        'is_secret': False,
    },
    {
        'name': 'Writing Wizard',
        'description': 'Complete 20 writing exercises',
        'type': 'milestone',
        'criteria': {'writing_exercises': 20},
        'points': 50,
        'icon': '✍️',
        'is_secret': False,
    },
    {
        'name': 'Reading Champion',
        'description': 'Complete 20 reading exercises',
        'type': 'milestone',
        'criteria': {'reading_exercises': 20},
        'points': 50,
        'icon': '📰',
        'is_secret': False,
    },
    {
        'name': 'Listening Pro',
        'description': 'Complete 20 listening exercises',
        'type': 'milestone',
        'criteria': {'listening_exercises': 20},
        'points': 50,
        'icon': '🎧',
        'is_secret': False,
    },
    # Accuracy achievements
    {
        'name': 'Perfect Score',
        'description': 'Get 100% on any exercise',
        'type': 'milestone',
        'criteria': {'perfect_score': True},
        'points': 25,
        'icon': '⭐',
        'is_secret': False,
    },
    {
        'name': 'Accuracy King',
        'description': 'Maintain 90% accuracy over 50 exercises',
        'type': 'mastery',
        'criteria': {'accuracy': 0.9, 'min_exercises': 50},
        'points': 100,
        'icon': '🏅',
        'is_secret': False,
    },
    # Level achievements
    {
        'name': 'Level Up: A2',
        'description': 'Reach A2 level',
        'type': 'milestone',
        'criteria': {'level': 'A2'},
        'points': 100,
        'icon': '📈',
        'is_secret': False,
    },
    {
        'name': 'Level Up: B1',
        'description': 'Reach B1 level',
        'type': 'milestone',
        'criteria': {'level': 'B1'},
        'points': 150,
        'icon': '📈',
        'is_secret': False,
    },
    {
        'name': 'Level Up: B2',
        'description': 'Reach B2 level',
        'type': 'milestone',
        'criteria': {'level': 'B2'},
        'points': 200,
        'icon': '📈',
        'is_secret': False,
    },
    {
        'name': 'Level Up: C1',
        'description': 'Reach C1 level',
        'type': 'milestone',
        'criteria': {'level': 'C1'},
        'points': 300,
        'icon': '🚀',
        'is_secret': False,
    },
    {
        'name': 'Level Up: C2',
        'description': 'Reach C2 level - Mastery!',
        'type': 'mastery',
        'criteria': {'level': 'C2'},
        'points': 500,
        'icon': '🎖️',
        'is_secret': False,
    },
    # Secret achievements
    {
        'name': 'Night Owl',
        'description': 'Practice after midnight',
        'type': 'milestone',
        'criteria': {'practice_after_midnight': True},
        'points': 15,
        'icon': '🦉',
        'is_secret': True,
    },
    {
        'name': 'Early Bird',
        'description': 'Practice before 6 AM',
        'type': 'milestone',
        'criteria': {'practice_before_6am': True},
        'points': 15,
        'icon': '🐦',
        'is_secret': True,
    },
]


def upgrade() -> None:
    # Insert achievement definitions
    achievement_table = sa.table(
        'achievement_definitions',
        sa.column('name', sa.String),
        sa.column('description', sa.Text),
        sa.column('type', sa.String),
        sa.column('criteria', postgresql.JSONB),
        sa.column('points', sa.Integer),
        sa.column('icon', sa.String),
        sa.column('is_secret', sa.Boolean),
    )

    op.bulk_insert(
        achievement_table,
        [
            {
                'name': a['name'],
                'description': a['description'],
                'type': a['type'],
                'criteria': json.dumps(a['criteria']),
                'points': a['points'],
                'icon': a['icon'],
                'is_secret': a['is_secret'],
            }
            for a in ACHIEVEMENTS
        ]
    )


def downgrade() -> None:
    # Delete all seeded achievements
    op.execute("DELETE FROM achievement_definitions")
