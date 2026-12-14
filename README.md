[
![Docs](https://img.shields.io/badge/read-docs-success)
](https://materials-data-science-and-informatics.github.io/somesy)
[
![CI](https://img.shields.io/github/actions/workflow/status/Materials-Data-Science-and-Informatics/somesy/ci.yml?branch=main&label=ci)
](https://github.com/Materials-Data-Science-and-Informatics/somesy/actions/workflows/ci.yml)
[
![Test Coverage](https://materials-data-science-and-informatics.github.io/somesy/main/coverage_badge.svg)
](https://materials-data-science-and-informatics.github.io/somesy/main/coverage)
[
![Docs Coverage](https://materials-data-science-and-informatics.github.io/somesy/main/interrogate_badge.svg)
](https://materials-data-science-and-informatics.github.io/somesy)
[
![PyPIPkgVersion](https://img.shields.io/pypi/v/somesy)
](https://pypi.org/project/somesy/)
[
![OpenSSF Best Practices](https://bestpractices.coreinfrastructure.org/projects/7701/badge)
](https://bestpractices.coreinfrastructure.org/projects/7701)
[
![fair-software.eu](https://img.shields.io/badge/fair--software.eu-%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8F%20%20%E2%97%8F-green)
](https://fair-software.eu)

<!-- --8<-- [start:abstract] -->

<div style="text-align: center;">
    <img alt="HMC Logo" src="https://github.com/Materials-Data-Science-and-Informatics/Logos/raw/main/Somesy/Somesy_Logo_Text.png" style="width: 50%; height: 50%;" />
</div>

# somesy

Somesy (**so**ftware **me**tadata **sy**nc) is a CLI tool to avoid messy software project metadata by keeping it in sync.

## Description

Many development tools either declare or need information about the software project they are used in, such as: the project name, description, version, repository url, license or project authors.
Most such tools come with configuration files and conventions that are specific to the programming language or chosen technology.
Emerging best practices for [FAIR](https://www.go-fair.org/fair-principles/) software metadata require to add even _more_ files where such metadata must be stated.

If good project metadata was a fire-and-forget issue, this would be acceptable, but software is never standing still - maintainers change, contributors come and go, the version number is regularly increased, the project might be moved to a different location.
Properly maintaining this kind of information in various files scattered around the project is usually _tedious, error-prone and time consuming manual labor_.

**Somesy automates the synchronization of software project metadata and frees your time to focus on your _actual_ work**.

<!-- --8<-- [end:abstract] -->

**You can find more information on configuring, using and contributing to `somesy` in the
[documentation](https://materials-data-science-and-informatics.github.io/somesy/main).**

<!-- --8<-- [start:quickstart] -->

## Getting Started

### Platform Support

Starting with version **0.3.0**, `somesy` supports Linux, MacOS and Windows.

Make sure that you use the latest version in order to avoid any problems.

! info

    Poetry changed location of its project metadata with its version 2. Starting with version **0.7.0**, `somesy` supports both major versions of `poetry`, version 1 and 2.

! info

    For `pyproject.toml`, `somesy` works with the *metadata standard*, not with the build backend. Any project that declares its metadata in the standard [PEP 621](https://peps.python.org/pep-0621/) `[project]` table is supported, no matter whether it is built with **uv**, **hatchling**, **flit**, **PDM**, **setuptools** or **Poetry 2.x**. Poetry is the exception that needs its own handling, because Poetry 1.x keeps metadata in `[tool.poetry]` and Poetry 2.x still extends the `[project]` table with Poetry-specific conventions. A leftover `[tool.poetry]` section in a project built with another backend is treated as what it is, configuration rather than metadata. Backend-specific settings such as `[tool.uv]`, `[tool.hatch]` or `[dependency-groups]` are never modified by `somesy`.

### Installing somesy

Somesy requires Python `>=3.10`. To get a first impression, you can install the
latest stable version of somesy from PyPI using `pip`:

```bash
pip install somesy
```

> **Note**
>
> If you use somesy as a pre-commit hook, you don't have to install somesy on your PC nor add it as a dependency in your Python project. Pre-commit will handle the installation automatically.

### Configuring somesy

Yes, somesy is _another_ tool with its own configuration. However, for your
project metadata it is hopefully the last file you need, and the only one you
have to think about, `somesy` will take care of the others for you!

To get started, create a file named `somesy.toml`:

<!-- --8<-- [start:somesytoml] -->

```toml
[project]
name = "my-amazing-project"
version = "0.1.0"
description = "Brief description of my amazing software."

keywords = ["some", "descriptive", "keywords"]
license = ["MIT", "Apache-2.0"]
repository = "https://github.com/username/my-amazing-project"

# This is you, the proud author of your project:
[[project.people]]
given-names = "Jane"
family-names = "Doe"
email = "j.doe@example.com"
orcid = "https://orcid.org/0000-0000-0000-0001"
author = true      # is a full author of the project (i.e. appears in citations)
maintainer = true  # currently maintains the project (i.e. is a contact person)

# this person is an acknowledged contributor, but not author or maintainer:
[[project.people]]
given-names = "Another"
family-names = "Contributor"
email = "a.contributor@example.com"
orcid = "https://orcid.org/0000-0000-0000-0002"
# ... but for scientific publications, this contributor should be listed as author:
publication_author = true

# add an organization as a maintainer
[[project.entities]]
name = "My Super Organization"
email = "info@my-super-org.com"
website = "https://my-super-org.com"
rorid = "https://ror.org/02nv7yv05" # highly recommended set a ror id for your organization

[config]
verbose = true     # show detailed information about what somesy is doing
```

<!-- --8<-- [end:somesytoml] -->

As Helmholtz Metadata Collaboration (HMC), our goal is to increase usage of metadata and improve metadata quality. Therefore, some fields in `somesy.toml` are set as required fields. This is to increase rigour and completeness of metadata recorded with `somesy` .

Alternatively, you can also add the somesy configuration to an existing
`pyproject.toml`, `package.json`, `Project.toml`, or `fpm.toml` file. The somesy [manual](https://materials-data-science-and-informatics.github.io/somesy/main/manual/#somesy-input-file) contains examples showing how to do that.

### Initialize a project

For an existing project, `somesy init` harvests metadata from supported project
files and Git history, merges it, and creates `somesy.toml`:

```bash
somesy init
```

The command asks only for required metadata that could not be harvested: project
name, description, SPDX license, and one author. An author can be a person or an
organization. Existing project files are enabled as sync targets; absent files
are disabled. Use `--output-file` to choose another path or `--overwrite` to
replace an existing file.

For scripts, `somesy init --non-interactive` never prompts. It writes the
harvested metadata and warns about missing required values. To synchronize an
incomplete file, explicitly use `somesy sync --pass-validation` or set
`pass_validation = true` in the config.

```bash
somesy init --output-file somesy.toml --overwrite
```

For manual configuration of sync options, use `somesy init config`. It merges
into the existing config and creates `somesy.toml` if there is none.

Update a scalar project-metadata value with `somesy set`:

```bash
somesy set version 1.2.3
```

### Using somesy

Once somesy is installed and configured, somesy can take over and manage your project metadata.
Now you can run `somesy` simply by using

```bash
somesy sync
```

The information in your `somesy.toml` is used as the **primary and
authoritative** source for project metadata, which is used to update all
supported (and enabled) _target files_. You can find an overview of supported
formats further below.

By default, `somesy` will create (if they did not exist) or update `CITATION.cff` and `codemeta.json` files in your repository.
When generating `codemeta.json`, Somesy retains metadata managed in `somesy.toml` and fills missing runtime, dependency, project-URL, and Git-history fields from enabled project files. See the [CodeMeta enrichment details](https://materials-data-science-and-informatics.github.io/somesy/main/manual/#codemeta-enrichment).
If you happen to use

- `pyproject.toml` (in Python projects),
- `package.json` (in JavaScript projects),
- `Project.toml` (in Julia projects),
- `fpm.toml` (in Fortran projects),
- `pom.xml` (in Java projects),
- `mkdocs.yml` (in projects using MkDocs),
- `Cargo.toml` (in Rust projects)

then somesy would also update the respective information there.

You can see call available options with `somesy --help`,
all of these can also be conveniently set in your `somesy.toml` file. Options given
on the command line override the file only when passed explicitly (e.g. `--overwrite`
overrides `merge_codemeta = true`). Files are written atomically, and only if all
targets could be synced.

### Somesy as a pre-commit hook

<!-- --8<-- [start:precommit] -->

We highly recommend to use `somesy` as a [pre-commit hook](https://pre-commit.com/).
A pre-commit hook runs on every commit to automatically point out issues or fix them on the spot,
so if you do not use pre-commit in your project yet, you should start today!
When used this way, `somesy` can fix most typical issues with your project
metadata even before your changes can leave your computer.

To add `somesy` as a pre-commit hook, add it to your `.pre-commit-config.yaml`
file in the root folder of your repository:

```yaml
repos:
    # ... (your other hooks) ...
    - repo: https://github.com/Materials-Data-Science-and-Informatics/somesy
      rev: 'v0.10.0'
      hooks:
          - id: somesy
```

> **Note**
>
> Please add the latest version of Somesy to your project. You can update the version of Somesy in your config file now and later to use the newest versions as they become available.

The hook runs when `.somesy.toml`, `somesy.toml`, `pyproject.toml`, `package.json`, `Project.toml`, `Cargo.toml` or `fpm.toml` change, also in subfolders.

Note that `pre-commit` gives `somesy` the [staged](https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F) version of files,
so when using `somesy` with pre-commit, keep in mind that

- if `somesy` changed some files, you need to `git add` them again (and rerun pre-commit)
- if you explicitly run `pre-commit`, make sure to `git add` all changed files (just like before a commit)

<!-- --8<-- [end:precommit] -->

### Somesy with coding agents

somesy ships an [Agent Skill](https://agentskills.io/) in
[`skills/somesy`](https://github.com/Materials-Data-Science-and-Informatics/somesy/tree/main/skills/somesy).
It teaches a coding agent how to install somesy, set up a somesy config and run `somesy sync`,
so you can simply ask it to "use somesy for my project metadata".

Copy the `skills/somesy` folder (with its `SKILL.md`) into the skills folder of your agent:

| Agent | In one project | For all your projects |
| ----- | -------------- | --------------------- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/somesy/` | `~/.claude/skills/somesy/` |
| [Codex](https://developers.openai.com/codex/skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills), [Pi](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/skills.md) | `.agents/skills/somesy/` | `~/.agents/skills/somesy/` |

Other agents that read Agent Skills have their own skills folder; see their documentation.

## Supported File Formats

Here is an overview of all the currently supported files and formats.

| Input Formats  | Status |     | Target Formats                           | Status |
| -------------- | ------ | --- | ---------------------------------------- | ------ |
| (.)somesy.toml | ✓      |     | -                                        | ✓      |
| pyproject.toml | ✓      |     | pyproject.toml _(PEP 621 `[project]` and Poetry)_ | ✓(1.)  |
| package.json   | ✓      |     | package.json _(JavaScript)_              | ✓(2.)  |
| Project.toml   | ✓      |     | Project.toml _(Julia)_                   | ✓      |
| fpm.toml       | ✓      |     | fpm.toml _(Fortran)_                     | ✓(3.)  |
|                | ✓      |     | pom.toml _(Java)_                        | ✓(4.)  |
| Cargo.toml     | ✓      |     | Cargo.toml _(Rust)_                      | ✓      |
|                |        |     | mkdocs.yml                               | ✓(5.)  |
|                |        |     | CITATION.cff                             | ✓      |
|                |        |     | codemeta.json                            | ✓(6.)  |

**Notes:**

1. `pyproject.toml` support is based on the metadata standard, not on the build backend: the PEP 621 `[project]` table is handled for **uv**, **hatchling**, **flit**, **PDM**, **setuptools** and **Poetry 2.x**, while **Poetry 1.x** is handled through its own `[tool.poetry]` table. `somesy` also supports PEP 621 `dynamic` fields — every synced field listed in `dynamic` (e.g. `version`, `authors`, `urls`) is not overwritten during sync, and `description` is optional. A `license` given as `{ file = ... }` or `license-files` is left untouched with a warning
2. `package.json` only supports one author, so `somesy` will pick the _first_ listed author; further authors are listed in `contributors` (maintainers are written)
3. `fpm.toml` only supports one author and maintainer, so `somesy` will pick the _first_ listed author and maintainer
4. `pom.xml` has no concept of `maintainers`, but it can have multiple licenses. It also does not distinguish persons from organizations, so `somesy` treats a name containing a space as a person and any other name as an entity
5. `mkdocs.yml` is a bit special, as it is not a project file, but a documentation file. `somesy` will only update it if it exists and is enabled in the configuration
6. For handling `codemeta.json` different options exists: Either (A) `somesy` removes any prior existing `codemata.json` files and re-creates it anew, or (B) `somesy` merges an existing `codemeta.json` with the information handled by `somesy`. See the [user manual](https://materials-data-science-and-informatics.github.io/somesy/main/manual/#codemeta) for additional details about CodeMeta handling.

<!-- --8<-- [end:quickstart] -->

<!-- --8<-- [start:citation] -->

## How to Cite

If you want to cite this project in your scientific work,
please use the [citation file](https://citation-file-format.github.io/)
in the [repository](https://github.com/Materials-Data-Science-and-Informatics/somesy/blob/main/CITATION.cff).

<!-- --8<-- [end:citation] -->
<!-- --8<-- [start:acknowledgements] -->

## Acknowledgements

We kindly thank all
[authors and contributors](https://materials-data-science-and-informatics.github.io/somesy/latest/credits).

<div>
<img style="vertical-align: middle;" alt="HMC Logo" src="https://github.com/Materials-Data-Science-and-Informatics/Logos/raw/main/HMC/HMC_Logo_M.png" width=50% height=50% />
&nbsp;&nbsp;
<img style="vertical-align: middle;" alt="FZJ Logo" src="https://github.com/Materials-Data-Science-and-Informatics/Logos/raw/main/FZJ/FZJ.png" width=30% height=30% />
</div>
<br />

This project was developed at the Institute for Materials Data Science and Informatics
(IAS-9) of the Jülich Research Center and funded by the Helmholtz Metadata Collaboration
(HMC), an incubator-platform of the Helmholtz Association within the framework of the
Information and Data Science strategic initiative.

<!-- --8<-- [end:acknowledgements] -->
