"""Smoke tests for the scaffold."""

import hoi4_templates


def test_package_importable() -> None:
    assert hoi4_templates.__name__ == "hoi4_templates"


def test_version_defined() -> None:
    assert isinstance(hoi4_templates.__version__, str)
