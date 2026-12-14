"""Harvest metadata from supported project files."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import ParseError as XMLParseError

from ruamel.yaml import YAMLError

from somesy.core.writer import split_license_expression
from somesy.fortran.writer import Fortran
from somesy.julia.writer import Julia
from somesy.mkdocs.writer import MkDocs
from somesy.package_json.writer import PackageJSON
from somesy.pom_xml.writer import POM
from somesy.pyproject.writer import Pyproject
from somesy.rust.writer import Rust

logger = logging.getLogger("somesy")

_SOURCES = (
    ("pyproject.toml", Pyproject),
    ("package.json", PackageJSON),
    ("Project.toml", Julia),
    ("fpm.toml", Fortran),
    ("Cargo.toml", Rust),
    ("pom.xml", POM),
    ("mkdocs.yml", MkDocs),
)


def _normalize_license(path: Path, content: dict[str, Any]) -> None:
    """Turn a harvested license expression into one SPDX id or a list of ids."""
    value = content.get("license")
    if not value:
        return
    try:
        licenses = split_license_expression(value)
    except ValueError:
        logger.warning(
            "Cannot use license %r from %s (field 'license'): somesy supports "
            "one SPDX id or ids joined with OR. Set the license in somesy.toml "
            "by hand.",
            value,
            path.name,
        )
        content.pop("license", None)
        return
    content["license"] = licenses[0] if len(licenses) == 1 else licenses


def harvest_sources(root: Path) -> list[tuple[Path, dict[str, Any]]]:
    """Read all supported non-generated metadata files under ``root``."""
    sources = []
    for filename, writer_cls in _SOURCES:
        path = root / filename
        if not path.is_file():
            continue
        try:
            writer = writer_cls(path, pass_validation=True)
            content = writer.harvest_metadata()
            _normalize_license(path, content)
            sources.append((path, content))
        except (
            FileNotFoundError,
            KeyError,
            TypeError,
            ValueError,
            XMLParseError,
            YAMLError,
        ) as error:
            logger.warning("Cannot harvest metadata from %s: %s", path, error)
    return sources
