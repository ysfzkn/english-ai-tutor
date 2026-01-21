"""Initial database schema with all tables.

Revision ID: 001_initial
Revises: 
Create Date: 2026-01-20

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable UUID extension
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    
    # Users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, 
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('email', sa.String(255), unique=True, nullable=False, index=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('password_hash', sa.Text, nullable=False),
        sa.Column('native_language', sa.String(10), server_default='tr'),
        sa.Column('is_active', sa.Boolean, server_default='true'),
        sa.Column('is_verified', sa.Boolean, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), 
                  onupdate=sa.func.now(), nullable=False),
    )

    # User profiles table
    op.create_table(
        'user_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), 
                  sa.ForeignKey('users.id', ondelete='CASCADE'), unique=True),
        sa.Column('current_level', sa.String(10), server_default='A1'),
        sa.Column('target_level', sa.String(10), nullable=True),
        sa.Column('target_exam', sa.String(50), nullable=True),
        sa.Column('weak_areas', postgresql.JSONB, server_default='[]'),
        sa.Column('learning_preferences', postgresql.JSONB, server_default='{}'),
        sa.Column('daily_goal_minutes', sa.Integer, server_default='30'),
        sa.Column('timezone', sa.String(50), server_default='Europe/Istanbul'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )

    # User progress table
    op.create_table(
        'user_progress',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE')),
        sa.Column('skill', sa.String(50), nullable=False),
        sa.Column('level', sa.String(10), server_default='A1'),
        sa.Column('accuracy', sa.Float, server_default='0'),
        sa.Column('total_exercises', sa.Integer, server_default='0'),
        sa.Column('correct_answers', sa.Integer, server_default='0'),
        sa.Column('streak_days', sa.Integer, server_default='0'),
        sa.Column('last_practice', sa.DateTime(timezone=True), nullable=True),
        sa.Column('detailed_metrics', postgresql.JSONB, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
        sa.UniqueConstraint('user_id', 'skill', name='uq_user_progress_skill'),
    )

    # Exercises table
    op.create_table(
        'exercises',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('type', sa.String(50), nullable=False),
        sa.Column('skill', sa.String(50), nullable=False),
        sa.Column('level', sa.String(10), nullable=False),
        sa.Column('topic', sa.String(100), nullable=True),
        sa.Column('content', postgresql.JSONB, nullable=False),
        sa.Column('correct_answer', postgresql.JSONB, nullable=True),
        sa.Column('hints', postgresql.JSONB, server_default='[]'),
        sa.Column('difficulty', sa.Integer, server_default='5'),
        sa.Column('times_used', sa.Integer, server_default='0'),
        sa.Column('avg_accuracy', sa.Float, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )
    op.create_index('idx_exercises_level_skill', 'exercises', ['level', 'skill'])

    # Learning sessions table
    op.create_table(
        'learning_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE')),
        sa.Column('session_type', sa.String(50), nullable=False),
        sa.Column('module', sa.String(100), nullable=True),
        sa.Column('skill', sa.String(50), nullable=True),
        sa.Column('level', sa.String(10), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('ended_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('duration_seconds', sa.Integer, nullable=True),
        sa.Column('status', sa.String(20), server_default='active'),
        sa.Column('trace_id', sa.String(100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
    )
    op.create_index('idx_sessions_user_date', 'learning_sessions', ['user_id', 'started_at'])

    # Session interactions table
    op.create_table(
        'session_interactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('session_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('learning_sessions.id', ondelete='CASCADE')),
        sa.Column('exercise_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('exercises.id'), nullable=True),
        sa.Column('interaction_type', sa.String(50), nullable=False),
        sa.Column('user_response', postgresql.JSONB, nullable=True),
        sa.Column('expected_response', postgresql.JSONB, nullable=True),
        sa.Column('is_correct', sa.Boolean, nullable=True),
        sa.Column('score', sa.Float, nullable=True),
        sa.Column('feedback', postgresql.JSONB, nullable=True),
        sa.Column('time_spent_ms', sa.Integer, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('idx_interactions_session', 'session_interactions', ['session_id'])

    # Session summaries table
    op.create_table(
        'session_summaries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('session_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('learning_sessions.id', ondelete='CASCADE'), unique=True),
        sa.Column('overall_score', sa.Float, nullable=True),
        sa.Column('skill_scores', postgresql.JSONB, server_default='{}'),
        sa.Column('mistakes_summary', postgresql.JSONB, server_default='[]'),
        sa.Column('recommendations', postgresql.JSONB, server_default='[]'),
        sa.Column('xp_earned', sa.Integer, server_default='0'),
    )

    # Vocabulary cards table (SM-2 spaced repetition)
    op.create_table(
        'vocabulary_cards',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE')),
        sa.Column('word', sa.String(100), nullable=False),
        sa.Column('definition', sa.Text, nullable=False),
        sa.Column('examples', postgresql.JSONB, server_default='[]'),
        sa.Column('pronunciation_url', sa.Text, nullable=True),
        sa.Column('image_url', sa.Text, nullable=True),
        sa.Column('part_of_speech', sa.String(50), nullable=True),
        sa.Column('phonetic', sa.String(100), nullable=True),
        # SM-2 algorithm fields
        sa.Column('ease_factor', sa.Float, server_default='2.5'),
        sa.Column('interval_days', sa.Integer, server_default='1'),
        sa.Column('repetitions', sa.Integer, server_default='0'),
        sa.Column('next_review', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
        sa.UniqueConstraint('user_id', 'word', name='uq_user_vocabulary_word'),
    )
    op.create_index('idx_vocabulary_next_review', 'vocabulary_cards', ['user_id', 'next_review'])

    # Card reviews table
    op.create_table(
        'card_reviews',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('card_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('vocabulary_cards.id', ondelete='CASCADE')),
        sa.Column('quality', sa.Integer, nullable=False),  # 0-5 SM-2 rating
        sa.Column('time_spent_ms', sa.Integer, nullable=True),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index('idx_card_reviews_card', 'card_reviews', ['card_id'])

    # Weekly plans table
    op.create_table(
        'weekly_plans',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE')),
        sa.Column('week_start', sa.Date, nullable=False),
        sa.Column('daily_tasks', postgresql.JSONB, nullable=False),
        sa.Column('goals', postgresql.JSONB, server_default='[]'),
        sa.Column('completion_rate', sa.Float, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(),
                  onupdate=sa.func.now(), nullable=False),
        sa.UniqueConstraint('user_id', 'week_start', name='uq_user_week'),
    )

    # Achievement definitions table
    op.create_table(
        'achievement_definitions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('name', sa.String(100), nullable=False, unique=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('type', sa.String(50), nullable=False),  # streak, milestone, mastery
        sa.Column('criteria', postgresql.JSONB, nullable=False),
        sa.Column('points', sa.Integer, server_default='10'),
        sa.Column('icon', sa.String(50), nullable=True),
        sa.Column('is_secret', sa.Boolean, server_default='false'),
    )

    # User achievements table
    op.create_table(
        'user_achievements',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True,
                  server_default=sa.text('uuid_generate_v4()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('users.id', ondelete='CASCADE')),
        sa.Column('achievement_id', postgresql.UUID(as_uuid=True),
                  sa.ForeignKey('achievement_definitions.id')),
        sa.Column('earned_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('metadata', postgresql.JSONB, server_default='{}'),
        sa.UniqueConstraint('user_id', 'achievement_id', name='uq_user_achievement'),
    )


def downgrade() -> None:
    op.drop_table('user_achievements')
    op.drop_table('achievement_definitions')
    op.drop_table('weekly_plans')
    op.drop_index('idx_card_reviews_card', table_name='card_reviews')
    op.drop_table('card_reviews')
    op.drop_index('idx_vocabulary_next_review', table_name='vocabulary_cards')
    op.drop_table('vocabulary_cards')
    op.drop_table('session_summaries')
    op.drop_index('idx_interactions_session', table_name='session_interactions')
    op.drop_table('session_interactions')
    op.drop_index('idx_sessions_user_date', table_name='learning_sessions')
    op.drop_table('learning_sessions')
    op.drop_index('idx_exercises_level_skill', table_name='exercises')
    op.drop_table('exercises')
    op.drop_table('user_progress')
    op.drop_table('user_profiles')
    op.drop_table('users')
    op.execute('DROP EXTENSION IF EXISTS "uuid-ossp"')
