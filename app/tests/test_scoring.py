"""Tests for the scoring module."""

from app.models import EventCategory
from app.services.scoring import compute_event_score


class TestComputeEventScore:
    def test_grant_no_extras(self):
        score = compute_event_score(EventCategory.GRANT, None, None)
        assert score == 20.0

    def test_project_no_extras(self):
        score = compute_event_score(EventCategory.PROJECT, None, None)
        assert score == 30.0

    def test_other_no_extras(self):
        score = compute_event_score(EventCategory.OTHER, None, None)
        assert score == 10.0

    def test_amount_adds_points(self):
        base = compute_event_score(EventCategory.GRANT, None, None)
        with_amount = compute_event_score(EventCategory.GRANT, 5_000_000, None)
        assert with_amount > base

    def test_jobs_adds_points(self):
        base = compute_event_score(EventCategory.GRANT, None, None)
        with_jobs = compute_event_score(EventCategory.GRANT, None, 500)
        assert with_jobs > base

    def test_cap_at_100(self):
        score = compute_event_score(
            EventCategory.PROJECT, 10_000_000_000, 50_000
        )
        assert score <= 100.0

    def test_mega_project(self):
        # Toyota-sized: $13.9B, 5100 jobs, BUSINESS_EXPANSION
        score = compute_event_score(EventCategory.BUSINESS_EXPANSION, 13_900_000_000, 5100)
        assert score >= 70.0  # Should be high
        assert score <= 100.0

    def test_zero_amount_treated_as_none(self):
        score_none = compute_event_score(EventCategory.GRANT, None, None)
        score_zero = compute_event_score(EventCategory.GRANT, 0, 0)
        assert score_none == score_zero
