"""Tests for the metadata initialization command."""

import json
import subprocess
import warnings

import pytest
from typer.testing import CliRunner

from somesy.core.core import get_input_content
from somesy.core.models import SomesyConfig, SomesyInput
from somesy.git.models import GitAuthor, GitMetadata
from somesy.main import app

runner = CliRunner()


def test_init_harvests_project_file_and_git_authors(
    tmp_path, create_files, file_types, monkeypatch
):
    """Create Somesy metadata from a project file and Git history."""
    create_files({(file_types.POETRY, "pyproject.toml")})
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(
        ["git", "config", "user.name", "Git Author"], cwd=tmp_path, check=True
    )
    subprocess.run(
        ["git", "config", "user.email", "git@example.com"],
        cwd=tmp_path,
        check=True,
    )
    subprocess.run(
        ["git", "config", "commit.gpgsign", "false"], cwd=tmp_path, check=True
    )
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "initial"], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["init"])

    assert result.exit_code == 0, result.stdout
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"]["name"] == "test-package"
    assert "entities" not in content["project"]
    assert any(
        person["email"] == "git@example.com" for person in content["project"]["people"]
    )
    assert "no_sync_cff" not in content["config"]
    assert "no_sync_codemeta" not in content["config"]
    assert "no_sync_pyproject" not in content["config"]
    assert content["config"]["no_sync_package_json"] is True


def test_init_prompts_for_missing_required_metadata(tmp_path, monkeypatch):
    """Prompt only for required fields absent from harvested metadata."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("somesy.cli.init.harvest_sources", lambda _: [])
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)

    result = runner.invoke(
        app,
        ["init"],
        input="example\nA project\nMIT\nperson\nJane\nDoe\n\n",
    )

    assert result.exit_code == 0, result.stdout
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"]["name"] == "example"
    assert content["project"]["license"] == "MIT"
    assert content["project"]["people"][0]["given-names"] == "Jane"


def test_init_prompts_for_entity_author_and_partial_metadata(tmp_path, monkeypatch):
    """Prompt only for missing fields and support an organization author."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "somesy.cli.init.harvest_sources",
        lambda _: [(tmp_path / "pyproject.toml", {"name": "harvested"})],
    )
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)

    result = runner.invoke(
        app,
        ["init"],
        input="A project\nMIT\nentity\nExample Org\norg@example.com\n",
    )

    assert result.exit_code == 0, result.stdout
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"]["name"] == "harvested"
    assert content["project"]["description"] == "A project"
    assert content["project"]["entities"][0]["name"] == "Example Org"
    assert content["project"]["entities"][0]["email"] == "org@example.com"


def test_init_non_interactive_writes_partial_metadata(tmp_path, monkeypatch, caplog):
    """Write harvested metadata without prompting and warn about missing fields."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "somesy.cli.init.harvest_sources",
        lambda _: [(tmp_path / "pyproject.toml", {"name": "harvested"})],
    )
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)
    monkeypatch.setattr(
        "somesy.cli.init.typer.prompt",
        lambda *_, **__: (_ for _ in ()).throw(AssertionError("unexpected prompt")),
    )

    result = runner.invoke(app, ["init", "--non-interactive"])

    assert result.exit_code == 0, result.stdout
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"] == {"name": "harvested"}
    assert "pass_validation" not in content["config"]
    assert [
        record.message for record in caplog.records if record.levelname == "WARNING"
    ] == [
        "Missing required metadata: description",
        "Missing required metadata: license",
        "Missing required metadata: author",
    ]


def test_init_non_interactive_recognizes_git_author(tmp_path, monkeypatch, caplog):
    """Do not warn when Git supplies the required author."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "somesy.cli.init.harvest_sources",
        lambda _: [
            (
                tmp_path / "pyproject.toml",
                {"name": "project", "description": "description", "license": "MIT"},
            )
        ],
    )
    monkeypatch.setattr(
        "somesy.cli.init.harvest_git",
        lambda _: GitMetadata(authors=[GitAuthor(name="Jane Doe")]),
    )

    result = runner.invoke(app, ["init", "--non-interactive"])

    assert result.exit_code == 0, result.stdout
    assert not [record for record in caplog.records if record.levelname == "WARNING"]
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"]["people"][0]["author"] is True


def test_non_interactive_partial_init_can_sync_codemeta(tmp_path, monkeypatch, caplog):
    """Normalize harvested values and sync dependencies without a description."""
    package_json = tmp_path / "package.json"
    package_json.write_text(
        json.dumps(
            {
                "name": "pipeline-project",
                "version": "1.2.3",
                "license": "MIT",
                "dependencies": {"chalk": "^5.4.1", "lodash": "^4.17.21"},
                "engines": {"node": ">=20"},
            }
        )
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "somesy.cli.init.harvest_git",
        lambda _: GitMetadata(authors=[GitAuthor(name="Jane Doe")]),
    )

    with warnings.catch_warnings():
        warnings.filterwarnings("error", message="Pydantic serializer warnings.*")
        initialized = runner.invoke(app, ["init", "--non-interactive"])
        strict_sync = runner.invoke(app, ["sync"])
        synced = runner.invoke(app, ["sync", "--pass-validation"])

    assert initialized.exit_code == 0, initialized.stdout
    assert strict_sync.exit_code == 1
    assert synced.exit_code == 0, synced.stdout
    assert [record.message for record in caplog.records].count(
        "Missing required metadata: description"
    ) == 1
    codemeta = json.loads((tmp_path / "codemeta.json").read_text())
    assert "description" not in codemeta
    assert "abstract" not in codemeta
    assert {dependency["name"] for dependency in codemeta["softwareRequirements"]} == {
        "chalk",
        "lodash",
    }


def test_non_interactive_init_without_author_can_sync(tmp_path, monkeypatch):
    """Load and sync partial metadata without reapplying the author invariant."""
    (tmp_path / "package.json").write_text(
        json.dumps({"name": "pipeline-project", "license": "MIT"})
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)

    initialized = runner.invoke(app, ["init", "--non-interactive"])
    synced = runner.invoke(app, ["sync", "--pass-validation"])

    assert initialized.exit_code == 0, initialized.stdout
    assert synced.exit_code == 0, synced.stdout
    codemeta = json.loads((tmp_path / "codemeta.json").read_text())
    assert codemeta["author"] == []


def test_partial_input_still_rejects_unknown_top_level_sections(tmp_path):
    path = tmp_path / "somesy.toml"
    path.write_text(
        "[project]\nname = 'project'\n\n[config]\npass_validation = true\n"
        "\n[unexpected]\nvalue = true\n"
    )

    with pytest.raises(ValueError):
        SomesyInput.from_input_file(path)


def test_init_harvests_pep621_project_without_poetry(
    tmp_path, create_files, file_types, monkeypatch
):
    """A uv project is harvested from its [project] table, not skipped."""
    create_files({(file_types.UV, "pyproject.toml")})
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)

    result = runner.invoke(app, ["init", "--non-interactive"])

    assert result.exit_code == 0, result.stdout
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"]["name"] == "test-package"
    assert content["project"]["people"][0]["email"] == "john.doe@example.com"
    assert "no_sync_pyproject" not in content["config"]


def test_init_config_writes_valid_config(
    tmp_path, create_files, file_types, monkeypatch
):
    """`init config` must only write keys that SomesyConfig accepts."""
    create_files({(file_types.SOMESY, "somesy.toml")})
    monkeypatch.chdir(tmp_path)
    # `init config` sets the global log level; restore it after the test
    monkeypatch.setattr("somesy.core.log._log_level", None)

    result = runner.invoke(app, ["init", "config"], input="\n" * 30)

    assert result.exit_code == 0, result.stdout
    config = get_input_content(tmp_path / "somesy.toml")["config"]
    assert "sync_package_json" not in config
    assert SomesyConfig.model_validate(config).no_sync_package_json is True


def test_init_fails_fast_if_output_exists(
    tmp_path, create_files, file_types, monkeypatch
):
    """Existing output without --overwrite fails before any prompt."""
    create_files({(file_types.SOMESY, "somesy.toml")})
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["init"])

    assert result.exit_code == 1
    assert "already exists" in result.output
    assert "?" not in result.output  # no prompt was shown


def test_init_abort_is_not_reported_as_empty_error(tmp_path, monkeypatch):
    """EOF at a prompt aborts cleanly instead of printing an empty error."""
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["init"], input="")

    assert result.exit_code != 0
    assert "Aborted" in result.output
    assert "Error: " not in result.output


# ---- state handling regressions -------------------------------------------


@pytest.fixture
def _log_level_reset(monkeypatch):
    monkeypatch.setattr("somesy.core.log._log_level", None)


def test_init_config_keeps_existing_config_keys(
    tmp_path, monkeypatch, _log_level_reset
):
    """Prompted options are merged into, not replacing, the [config] table."""
    (tmp_path / "somesy.toml").write_text(
        "[project]\nname = 'p'\n\n[config]\nmerge_codemeta = true\n"
        "pass_validation = true\npackages = ['a']\n"
    )
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["init", "config"], input="\n" * 30)

    assert result.exit_code == 0, result.output
    config = get_input_content(tmp_path / "somesy.toml")["config"]
    assert config["merge_codemeta"] is True
    assert config["pass_validation"] is True
    assert config["packages"] == ["a"]
    assert "no_sync_cff" in config


def test_init_config_on_pyproject_without_tool_somesy(
    tmp_path, monkeypatch, _log_level_reset
):
    """A pyproject.toml without [tool.somesy] gets one created."""
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'p'\n")
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(
        app, ["init", "config"], input="pyproject.toml\n" + "\n" * 30
    )

    assert result.exit_code == 0, result.output
    content = tomlkit_load(tmp_path / "pyproject.toml")
    assert "no_sync_cff" in content["tool"]["somesy"]["config"]
    assert content["project"]["name"] == "p"


def tomlkit_load(path):
    import tomlkit

    return tomlkit.loads(path.read_text(encoding="utf-8")).unwrap()


def test_init_config_creates_file_when_none_exists(
    tmp_path, monkeypatch, _log_level_reset
):
    """First-time `init config` works without any input file."""
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["init", "config"], input="\n" * 30)

    assert result.exit_code == 0, result.output
    assert "no_sync_cff" in tomlkit_load(tmp_path / "somesy.toml")["config"]


def test_init_config_rejects_missing_target_before_prompting(
    tmp_path, monkeypatch, _log_level_reset
):
    """A non-existent pyproject.toml is reported before the other prompts."""
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(app, ["init", "config"], input="nope/pyproject.toml\n")

    assert result.exit_code == 1
    assert "CITATION" not in result.output
    assert "nope/pyproject.toml" in result.output


def test_init_warns_when_options_ignored_by_subcommand(
    tmp_path, monkeypatch, caplog, _log_level_reset
):
    """Options of `init` are not silently dropped for `init config`."""
    monkeypatch.chdir(tmp_path)

    with caplog.at_level("WARNING", logger="somesy"):
        result = runner.invoke(app, ["init", "--overwrite", "config"], input="\n" * 30)

    assert result.exit_code == 0, result.output
    assert any("ignored" in r.getMessage().lower() for r in caplog.records)


def test_init_reads_spdx_license_expression_from_pyproject(tmp_path, monkeypatch):
    """A PEP 639 `A OR B` license becomes a license list in somesy.toml."""
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "0.1.0"\n'
        'description = "Demo."\nlicense = "MIT OR Apache-2.0"\n'
        'authors = [{ name = "Jane Doe", email = "jane@example.org" }]\n'
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)

    result = runner.invoke(app, ["init", "--non-interactive"])

    assert result.exit_code == 0, result.stdout
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"]["license"] == ["MIT", "Apache-2.0"]


def test_init_reads_spdx_license_expression_from_cargo(tmp_path, monkeypatch):
    """A Cargo.toml `A OR B` license becomes a license list in somesy.toml."""
    (tmp_path / "Cargo.toml").write_text(
        '[package]\nname = "demo"\nversion = "0.1.0"\n'
        'description = "Demo."\nlicense = "MIT OR Apache-2.0"\n'
        'authors = ["Jane Doe <jane@example.org>"]\n'
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)

    result = runner.invoke(app, ["init", "--non-interactive"])

    assert result.exit_code == 0, result.stdout
    content = get_input_content(tmp_path / "somesy.toml")
    assert content["project"]["license"] == ["MIT", "Apache-2.0"]


def test_init_drops_legacy_package_json_license_object(tmp_path, monkeypatch, caplog):
    """A legacy license object is dropped with a warning instead of crashing."""
    (tmp_path / "package.json").write_text(
        json.dumps(
            {
                "name": "demo",
                "version": "0.1.0",
                "description": "d",
                "license": {"type": "MIT", "url": "x"},
                "author": "Jane Doe <jane@example.org>",
            }
        )
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("somesy.cli.init.harvest_git", lambda _: None)

    result = runner.invoke(app, ["init", "--non-interactive"])

    assert result.exit_code == 0, result.stdout
    warnings = [record.message for record in caplog.records]
    assert any(
        "package.json" in message and "field 'license'" in message
        for message in warnings
    )
    content = get_input_content(tmp_path / "somesy.toml")
    assert "license" not in content["project"]
