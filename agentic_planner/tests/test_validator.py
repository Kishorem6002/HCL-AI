import pytest
from pydantic import ValidationError

from agentic_planner.utils.validators import validate_query


def test_validate_query_trims_input():
    assert validate_query("  hello  ").text == "hello"


def test_validate_query_rejects_empty_input():
    with pytest.raises(ValidationError):
        validate_query("   ")
