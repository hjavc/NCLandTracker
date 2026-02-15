"""Tests for geo utilities."""

from app.services.geo import haversine_miles


class TestHaversine:
    def test_same_point(self):
        assert haversine_miles(35.0, -79.0, 35.0, -79.0) == 0.0

    def test_liberty_to_raleigh(self):
        # Liberty, NC to Raleigh, NC – approximately 70-80 miles
        dist = haversine_miles(35.8532, -79.5717, 35.7796, -78.6382)
        assert 50 < dist < 90

    def test_liberty_to_pittsboro(self):
        # Liberty to Pittsboro – roughly 25-35 miles
        dist = haversine_miles(35.8532, -79.5717, 35.7201, -79.1773)
        assert 15 < dist < 40

    def test_symmetry(self):
        d1 = haversine_miles(35.0, -79.0, 36.0, -80.0)
        d2 = haversine_miles(36.0, -80.0, 35.0, -79.0)
        assert abs(d1 - d2) < 0.01
