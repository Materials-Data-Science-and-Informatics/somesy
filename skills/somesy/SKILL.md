---
name: somesy
description: Install and run somesy to keep a software project's metadata (name, version, description, license, authors, URLs) in one somesy config and sync it into CITATION.cff, codemeta.json and language/build files such as pyproject.toml, package.json or Cargo.toml. Use when asked to use somesy, to set up, update or verify project metadata, citation or CodeMeta files, or when starting a project that needs them.
---

# somesy

somesy treats its config as the single source of truth and updates the enabled
target files from it. Edit the config, then run `somesy sync`; do not hand-edit
managed fields in `CITATION.cff`, `codemeta.json` or other targets.

## When to use it

- The user says "use somesy for my metadata" or asks for FAIR software metadata.
- A project needs `CITATION.cff`, `codemeta.json` or consistent metadata in a
  language/build file.
- Version, license, authors or URLs must change in several files at once.

## Install

Requires Python `>=3.10`.

```bash
pip install somesy
somesy --version
```

If somesy is only used as a pre-commit hook, no manual install is needed:
pre-commit installs it.

## Set up a project

Never invent people, emails, ORCIDs or a license: take them from the project
(files, Git history) or ask the user.

### Where the config goes

Without `--input-file` / `-i`, somesy uses the first file in the current
directory, in this order, that holds a somesy config:

| File | Section |
| --- | --- |
| `.somesy.toml`, `somesy.toml` | `[project]`, `[config]` |
| `pyproject.toml` | `[tool.somesy.project]`, `[tool.somesy.config]` |
| `package.json` | top-level `"somesy"` object |
| `Project.toml`, `fpm.toml` | `[tool.somesy.project]`, `[tool.somesy.config]` |
| `Cargo.toml` | `[package.metadata.somesy.project]`, `[package.metadata.somesy.config]` |

**Check for an existing config first.** If one of these already holds a somesy
config, edit it and run `somesy sync`; do not run `somesy init`. A new
`somesy.toml` would shadow a config in `pyproject.toml`, `package.json`,
`Project.toml`, `fpm.toml` or `Cargo.toml`.

For a new config, prefer a standalone `somesy.toml`: `somesy init` writes one,
and `somesy set` only works on it.

### Existing project: `somesy init`

Run in the project root:

```bash
somesy init                    # interactive
somesy init --non-interactive  # never prompts, warns about missing values
```

`somesy init` harvests metadata from supported project files and the `HEAD` Git
history, merges it, and writes `somesy.toml`. Interactively it only asks for
required values it could not find: project name, description, SPDX license and
one author (person or organization). Existing project files become sync
targets; absent ones are disabled in `[config]`.

- `--output-file` / `-o PATH` chooses another path; `--overwrite` replaces an
  existing file (otherwise init fails if it exists).
- Every Git committer with a name of two or more words becomes an author;
  one-word names and bots are skipped.
- If `init` fails on the license (e.g. `MIT OR Apache-2.0`), write
  `somesy.toml` by hand with a license list (see the pitfalls).
- Then run `somesy sync` and list the authors, name and version for the user
  to confirm (drive-by committers, missing authors, what `--non-interactive`
  warned about). If they change, edit `somesy.toml` and sync again.

`somesy init config` asks for sync options interactively and merges them into
the existing config (or creates `somesy.toml`). It prompts, so in unattended
runs edit `[config]` directly instead.

### New or empty project: write `somesy.toml` by hand

```toml
[project]
name = "my-amazing-project"
version = "0.1.0"
description = "Brief description of my amazing software."
license = "MIT"
repository = "https://github.com/username/my-amazing-project"

[[project.people]]
given-names = "Jane"
family-names = "Doe"
email = "j.doe@example.com"
author = true      # required: at least one person/entity must be an author
maintainer = true
```

`name`, `description`, `license` and at least one author are required. Other
`[project]` keys: `abstract` (long text, only for `CITATION.cff`), `keywords`,
`homepage`, `documentation`, `doi`. People and `[[project.entities]]`
(organizations: `name`, optional `website`, `rorid`) take `author`,
`maintainer`, `publication_author` and contribution fields; people may have an
`orcid`.

`[config]` keys mirror CLI options, for example `no_sync_pyproject = true`,
`pyproject_file = "pyproject.toml"`, `merge_codemeta = true`,
`pass_validation = true`, `packages = ["pkg-a", "pkg-b"]`. Each target has
`no_sync_<target>` and `<target>_file` options for `cff`, `codemeta`,
`pyproject`, `package_json`, `julia`, `fortran`, `pom_xml`, `mkdocs` and `rust`.

## Daily use

```bash
somesy sync
```

This updates all enabled targets. By default it creates or updates
`CITATION.cff` and `codemeta.json`; language/build files are updated only when
they exist. Files are written only when their metadata changes, so formatting
and unmanaged fields are kept. A sync writes all files or none.

```bash
somesy sync --merge                 # merge into an existing codemeta.json
somesy sync --overwrite             # recreate codemeta.json (default)
somesy sync --pass-validation       # allow incomplete input (-V)
somesy sync --no-sync-pyproject     # disable one target (-P)
somesy sync --packages pkg-a pkg-b  # monorepo packages with their own config (-k)
somesy sync --input-file other.toml # explicit input file (-i)
somesy sync --help
```

Command line options override `[config]` only when given explicitly.

Change one scalar value in `somesy.toml`, then sync:

```bash
somesy set version 1.2.3
```

`set` supports `name`, `description`, `abstract`, `version`, `license`,
`homepage`, `repository` and `documentation`. Edit the TOML for keywords,
people and entities.

Render a Jinja2 template with the metadata (available as `project`):

```bash
somesy fill --template template.md --output-file AUTHORS.md
```

`fill` reads stdin without `--template` and writes stdout without `--output-file`.

## Pre-commit hook

Add to `.pre-commit-config.yaml` (use the latest somesy release as `rev`):

```yaml
repos:
  - repo: https://github.com/Materials-Data-Science-and-Informatics/somesy
    rev: 'v0.10.0'
    hooks:
      - id: somesy
```

Then run `pre-commit install`. The hook runs `somesy sync` when the somesy
config or a supported project file changes. If somesy changes files during a
commit, `git add` them and run the commit again.

## Files somesy reads and writes

Reads as input: `.somesy.toml`, `somesy.toml`, `pyproject.toml` (PEP 621 or
Poetry), `package.json`, `Project.toml`, `fpm.toml`, `Cargo.toml`, and Git
history when initializing or enriching CodeMeta.

Writes as targets: `CITATION.cff`, `codemeta.json`, `pyproject.toml`,
`package.json`, `Project.toml`, `fpm.toml`, `pom.xml`, `mkdocs.yml`,
`Cargo.toml`. Not every metadata field exists in every target format.

## Verify

- `somesy sync` exits 0. With logging on (`somesy -v sync` or `verbose = true`
  in `[config]`) it lists the targets and ends with "Metadata synchronization
  completed."
- `somesy init` prints `Created <path>`.
- Inspect the changed files, e.g. `git diff -- CITATION.cff codemeta.json`.
- A second `somesy sync` makes no further changes.

On error somesy logs the cause and exits 1: fix the config, not the targets.

## Pitfalls and limits

- `description` is a one-line summary (a warning above 512 characters). Put long
  text in `abstract`; it is written only to `CITATION.cff`.
- `license` takes one SPDX id or a list, not an SPDX expression:
  `license = ["MIT", "Apache-2.0"]` means MIT OR Apache-2.0 and is written as
  an `A OR B` expression to `pyproject.toml`, `package.json`, `Cargo.toml` and
  `fpm.toml`.
- Incomplete metadata fails validation. Use `--pass-validation` or
  `pass_validation = true` only when that is intended.
- `package.json` and `fpm.toml` hold one author; `package.json` lists further
  authors in `contributors`, `fpm.toml` uses the first author and maintainer.
- `pom.xml` has no maintainers and treats a name containing a space as a
  person, otherwise as an entity.
- `mkdocs.yml` is updated only if it exists and is enabled.
- PEP 621 `dynamic` fields are skipped with a warning. `license = { file = ... }`
  and `license-files` are left untouched.
- The default `--overwrite` recreates `codemeta.json`; use `--merge` or
  `merge_codemeta = true` to keep hand-added CodeMeta fields.
- With `packages`, each package uses its own config and gets its own
  `CITATION.cff` and `codemeta.json` unless disabled.
