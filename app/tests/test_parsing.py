"""Tests for parsing utilities."""

from app.services.parsing import (
    classify_category,
    extract_county,
    extract_location,
    parse_amount_usd,
    parse_jobs,
)


class TestParseAmountUSD:
    def test_millions(self):
        assert parse_amount_usd("a $7.2 million investment") == 7_200_000

    def test_billions(self):
        assert parse_amount_usd("$13.9B project") == 13_900_000_000
        assert parse_amount_usd("a $1.5 billion facility") == 1_500_000_000

    def test_thousands(self):
        assert parse_amount_usd("$250,000 grant") == 250_000

    def test_plain_number(self):
        assert parse_amount_usd("$500,000") == 500_000

    def test_no_amount(self):
        assert parse_amount_usd("no money mentioned") is None

    def test_empty(self):
        assert parse_amount_usd("") is None
        assert parse_amount_usd(None) is None

    def test_multiple_amounts_returns_max(self):
        assert parse_amount_usd("$2 million plus $5 million") == 5_000_000

    def test_thousand_suffix(self):
        assert parse_amount_usd("$500 thousand") == 500_000


class TestParseJobs:
    def test_basic(self):
        assert parse_jobs("will create 5,000 jobs") == 5000

    def test_new_jobs(self):
        assert parse_jobs("200 new jobs") == 200

    def test_positions(self):
        assert parse_jobs("hiring for 150 positions") == 150

    def test_create(self):
        assert parse_jobs("expected to create 300") == 300

    def test_no_jobs(self):
        assert parse_jobs("no employment mentioned") is None

    def test_empty(self):
        assert parse_jobs("") is None
        assert parse_jobs(None) is None


class TestExtractLocation:
    def test_in_town_nc(self):
        assert extract_location("new facility in Pittsboro, North Carolina") == "Pittsboro"

    def test_in_town_nc_abbrev(self):
        assert extract_location("opening in Asheboro, NC") == "Asheboro"

    def test_county(self):
        assert extract_location("project in Randolph County") == "Randolph"

    def test_no_location(self):
        assert extract_location("general announcement about growth") is None

    def test_empty(self):
        assert extract_location("") is None
        assert extract_location(None) is None


class TestExtractCounty:
    def test_basic(self):
        assert extract_county("located in Chatham County") == "Chatham"

    def test_no_county(self):
        assert extract_county("located in Pittsboro") is None


class TestClassifyCategory:
    def test_grant(self):
        assert classify_category("GREAT Grant awarded") == "GRANT"

    def test_infrastructure(self):
        assert classify_category("Water and sewer infrastructure project") == "INFRASTRUCTURE"

    def test_expansion(self):
        assert classify_category("Company to expand facility") == "BUSINESS_EXPANSION"

    def test_planning(self):
        assert classify_category("Rezoning approved for mixed-use") == "PLANNING"

    def test_project(self):
        assert classify_category("New development project announced") == "PROJECT"

    def test_other(self):
        assert classify_category("General announcement") == "OTHER"
