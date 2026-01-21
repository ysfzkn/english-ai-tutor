"""Tests for SM-2 Spaced Repetition Algorithm."""

import pytest

from src.services.spaced_repetition import SM2Algorithm


class TestSM2Algorithm:
    """Test cases for SM-2 algorithm calculations."""

    def test_perfect_recall_first_review(self):
        """Perfect recall on first review should set interval to 1."""
        result = SM2Algorithm.calculate(
            quality=5,
            repetitions=0,
            ease_factor=2.5,
            interval=0,
        )
        assert result.interval_days == 1
        assert result.repetitions == 1
        assert result.ease_factor >= 2.5

    def test_perfect_recall_second_review(self):
        """Perfect recall on second review should set interval to 6."""
        result = SM2Algorithm.calculate(
            quality=5,
            repetitions=1,
            ease_factor=2.5,
            interval=1,
        )
        assert result.interval_days == 6
        assert result.repetitions == 2

    def test_perfect_recall_subsequent(self):
        """Subsequent perfect recalls should multiply interval by ease factor."""
        result = SM2Algorithm.calculate(
            quality=5,
            repetitions=2,
            ease_factor=2.5,
            interval=6,
        )
        assert result.interval_days == 15  # 6 * 2.5 = 15
        assert result.repetitions == 3

    def test_failed_recall_resets_progress(self):
        """Quality < 3 should reset repetitions and interval."""
        result = SM2Algorithm.calculate(
            quality=2,
            repetitions=5,
            ease_factor=2.5,
            interval=30,
        )
        assert result.interval_days == 1
        assert result.repetitions == 0

    def test_ease_factor_minimum(self):
        """Ease factor should not drop below 1.3."""
        result = SM2Algorithm.calculate(
            quality=0,
            repetitions=0,
            ease_factor=1.3,
            interval=1,
        )
        assert result.ease_factor >= SM2Algorithm.MIN_EASE_FACTOR

    def test_ease_factor_increases_on_easy(self):
        """Easy recalls should increase ease factor."""
        result = SM2Algorithm.calculate(
            quality=5,
            repetitions=0,
            ease_factor=2.5,
            interval=0,
        )
        assert result.ease_factor > 2.5

    def test_ease_factor_decreases_on_hard(self):
        """Hard recalls should decrease ease factor."""
        result = SM2Algorithm.calculate(
            quality=3,
            repetitions=0,
            ease_factor=2.5,
            interval=0,
        )
        assert result.ease_factor < 2.5

    def test_invalid_quality_raises_error(self):
        """Quality outside 0-5 should raise ValueError."""
        with pytest.raises(ValueError, match="Quality must be between 0 and 5"):
            SM2Algorithm.calculate(
                quality=6,
                repetitions=0,
                ease_factor=2.5,
                interval=0,
            )

        with pytest.raises(ValueError, match="Quality must be between 0 and 5"):
            SM2Algorithm.calculate(
                quality=-1,
                repetitions=0,
                ease_factor=2.5,
                interval=0,
            )

    @pytest.mark.parametrize(
        "quality,expected_reset",
        [
            (0, True),
            (1, True),
            (2, True),
            (3, False),
            (4, False),
            (5, False),
        ],
    )
    def test_quality_threshold(self, quality: int, expected_reset: bool):
        """Test quality threshold for success/failure."""
        result = SM2Algorithm.calculate(
            quality=quality,
            repetitions=3,
            ease_factor=2.5,
            interval=10,
        )
        if expected_reset:
            assert result.repetitions == 0
            assert result.interval_days == 1
        else:
            assert result.repetitions == 4
