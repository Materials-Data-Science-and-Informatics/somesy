"""Tests for reading SPDX license expressions from project files."""

import pytest

from somesy.core.writer import split_license_expression


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("MIT", ["MIT"]),
        ("MIT OR Apache-2.0", ["MIT", "Apache-2.0"]),
        ("(MIT OR Apache-2.0)", ["MIT", "Apache-2.0"]),
        ("MIT or Apache-2.0", ["MIT", "Apache-2.0"]),
        (["MIT", "Apache-2.0 OR MIT"], ["MIT", "Apache-2.0"]),
    ],
)
def test_split_license_expression(value, expected):
    """One or several licenses are returned as a list of SPDX ids."""
    assert split_license_expression(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "MIT AND Apache-2.0",
        "GPL-2.0-only WITH Classpath-exception-2.0",
        "Not-A-License",
        "((MIT OR Apache-2.0))",
        {"type": "MIT", "url": "x"},
        ["MIT", {"type": "MIT", "url": "x"}],
    ],
)
def test_split_license_expression_rejects_unsupported(value):
    """Unsupported expressions give a short error without the SPDX id list."""
    with pytest.raises(ValueError) as error:
        split_license_expression(value)

    message = str(error.value)
    assert "OR" in message
    assert len(message) < 200
    assert "0BSD" not in message
