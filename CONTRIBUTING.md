# Contributing to `DrumScript`

<!--date_created: thurs-03-jul-2025 -->
<!--date_updated: thurs-31-dec-2026-->

---

## Table of Contents

- [The Deterministic Mission](#the-deterministic-mission)
- [Releasing and Publishing (Maintainer Guide)](#releasing-and-publishing-maintainer-guide)
  - [Naming Convention for Tags](#naming-convention-for-tags)
  - [Option 1: Releasing from the Command Line (CLI)](#option-1-releasing-from-the-command-line-cli)
  - [Option 2: Releasing using the GitHub Actions Automator](#option-2-releasing-using-the-github-actions-automator)
- [How to get started](#how-to-get-started)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Reporting Issues](#reporting-issues)
  - [Issue Forms](#issue-forms) 
- [Questions & Support](#questions--support)

First off, thank you for considering contributing to `DrumScript`! :D

We're thrilled to have you join us. Whether you are a drummer, a Python developer, a sound engineer, or all three, your help is vital to making this the standard open-source tool for drum transcription.

This document outlines the project's philosophy, how to set up your environment, and how we manage our releases.

> **Code of Conduct**
> Please note that this project is released with a contributor **`Code of Conduct`**. By participating in this project, you agree to abide by its terms.

---

## The Deterministic Mission
*[back to top](#contributing-to-drumscript)*

*Why we aren't using deep learning (for now).*

**DrumScript is pivoting to a rule-based, deterministic classification engine.**

**Why?**
* **Transparency:** We don't want a "Black Box" that guesses. We want to understand *why* a sound is classified as a Snare vs. a Tom based on physics (frequencies, decay, energy).
* **Hackability:** It is much easier for a contributor to tweak a threshold value in a config file than it is to retrain a massive dataset on a GPU.
* **Precision:** By defining the acoustic "fingerprint" of drum hits mathematically, we aim for predictable, reproducible results.

> **Where we need you:**
We have the skeleton (stem splitting, tempo detection, onset detection). We need help building the **Classifier Logic**. If you can look at a spectrogram and say *"That's a ride cymbal because it has high energy above 8kHz and a long decay,"* we need you to help us write that rule into code!

---
## `CODEOWNERS`

We use the GitHub tool of assigning code 'owners' to the `DrumScript` repository. In the earliest release phases for the library only founding users will be on the `CODEOWNERS` documentation; but as people volunteer to contribute we will expand the scope of the `CODEOWNERS` doc. See [GitHub CODEOWNERS guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) for more information, or if this will be your first time contributing to an open-source project.

---

##  How to Get Started
*[back to top](#contributing-to-drumscript)*

### 1. Prerequisites

Before you begin, ensure you have the following installed:

* **Git:** For version control.
* **Python 3.10+:** The language `DrumScript` is built with.
* **`uv`:** A fast Python package installer and dependency resolver.
    * *Install:* `curl -LsSf https://astral.sh/uv/install.sh | sh` (macOS/Linux) or see [uv docs](https://astral.sh/uv/install/).
* **`ffmpeg`:** Required for audio processing.
> **We provide a utility script for installing `ffmpeg` in [`.drumscript/utils/ffmpeg_installer.py`](https://github.com/DrumScript/DrumScript/blob/main/drumscript/utils/ffmpeg_installer.py)**. See also **[`ffmpeg` guidance](https://www.ffmpeg.org/download.html)**

### 2. Clone the Repository

Start by cloning the `DrumScript` repository to your local machine:

```zsh
git clone https://github.com/DrumScript/DrumScript.git
cd DrumScript
```

### 3. Set Up Your Development Environment

We use `uv` to manage our virtual environment and dependencies. We recommend installing the package in **editable mode** so changes you make are immediately reflected when you run tests.

```zsh
# 1. Create a virtual environment
uv venv

# 2. Activate the virtual environment
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

# 3. Install dependencies AND the package in editable mode
uv pip install -e .

# 4. Install pre-commit hooks (for automatic formatting)
uv pip install pre-commit
pre-commit install
```

> It's best practise to run `uv sync --all-groups` even when working in `[dev]` mode on a branch or PR as this will keep all the project dependencies in sync. It will update `uv.lock`, which you commit to your branch as you would any other change

**Install dependencies AND the package in editable mode**

1. Install `[dev]` dependencies:

> For simplicity **all** of the dependencies you will need for contributing to `DrumScript` have been grouped into one clean dependency group, which we have called `[dev]`. You might not need everything, ie `sphinx` (which is for the documentation website), or `ipykernel` (for running Jupyter notebooks), but nevertheless it simplifies the development process by having all the optionals in one place.

```zsh
uv pip install -e ".[dev]"
```

### 4. Verify Setup

Run the local interface test to ensure your environment handles imports correctly:

```zsh
uv run python local_tests/drumscript_lite/test_local_interface.py
```

---



## Development Workflow

We follow a **Feature Branch** workflow. We generally do not commit directly to `main`.

1.  **Sync with Main:**
    ```zsh
    git checkout main
    git pull origin main
    ```
2.  **Create a Branch:**
    Name it descriptively (`feature/`, `fix/`, `docs/`, `build/`).
    ```zsh
    git checkout -b feature/improve-hihat-detection
    ```
3.  **Code & Test:**
    Make your changes. Run tests frequently.
4.  **Publish on remote:**
    Push your local branch to the remote

    ```zsh
    push origin -u feature/improve-hihat-detection
    ```
5. **When you have made your first commit on the branch, [open a PR](https://github.com/DrumScript/DrumScript/compare)**

6. **When you feel you are ready to merge your changes into main branch *request a review from a drumscript-admin***




---

## Forking `DrumScript`


You can also contribute to `DrumScript` using forks [main repository](http://github.com/DrumScript/DrumScript/) on GitHub:

1. Fork the [project repository](http://github.com/DrumScript/DrumScript/): 
    * click on the 'Fork' button near the top of the page. This creates a copy of the code under your account on the GitHub server.

2. Clone this copy to your local machine:

          $ git clone --recursive git@github.com:YourLogin/DrumScript.git
          $ cd DrumScript 
          $ git pull --recurse-submodules

    These commands will clone the main `DrumScript` repository.

3. Set the upstream remote to DrumScript's repo:

          $ git remote add upstream git@github.com:DrumScript/DrumScript.git 

4. Create a new `uv` environment to install dependencies:

```zsh
uv venv
source .venv/bin/activate # activate venv
uv pip install -e . # install venv in 'editable' mode
```

> We use `uv` to manage dependencies as standard. 

<!--4. Create a new conda environment in order to install dependencies:

          $ conda create -n librosa-dev python=3.9

          $ conda env update -n librosa-dev --file .github/environment-ci.yml

          $ conda activate librosa-dev

          $ python -m pip install -e '.[tests]'-->

5. Create a branch to hold your changes:

          ```zsh
          git switch -c <TYPE/BRANCH_NAME>
          # ie `git switch -c feature/improve-
          # or 

          git checkout -b <>
          ```

   and start making changes. Never work in the `main` branch!

6. Work on this copy on your machine using Git to do the version control. You can check your modified files using:

        ```zsh
        git status
        ```

7. When you're done editing, do:

        ```zsh
        git add <PATH_NAME>
        ```
        # or 

        ```zsh
        git add . # stages all current modifications to git at once
        ```
        
        ```zsh
        git commit -m "<COMMIT-MESSAGE>"
        ```

   to record your changes in Git, then push them to GitHub with:

        ```zsh
        git push --set-upstream origin <NAME-NEW-BRANCH>
        ```

8. Go to the web page of your fork of the `DrumScript` repo, and click 'Pull request' to review your changes and add a description of what you did. 

Finally, click 'Create pull request' to send your changes to the maintainers for review. This will send an email to the committers.

(If any of the above seems like magic to you, then look up the [Git documentation](http://git-scm.com/documentation) on the web.)


---

## Version Management & Release Strategy

We strive to keep `DrumScript` stable for users. To achieve this, we follow **Semantic Versioning (SemVer)** and a grouped release strategy.

### How we number releases (X.Y.Z)

  * **Major (X.0.0):** Breaking changes. (e.g., Changing the function name from `stem_split` to `extract_stems`).
  * **Minor (0.Y.0):** New features that don't break existing code. (e.g., Adding a new detection algorithm for Crash Cymbals).
  * **Patch (0.0.Z):** Bug fixes and documentation updates.

### When do we release?

We do **not** publish a new PyPI package for every single bug fix.

1.  **Development:** Fixes and features are merged into `main` continuously.
2.  **Staging:** When enough fixes (or a significant feature) are ready, we tag a **Release Candidate** (e.g., `v0.1.2-rc1`) for testing.
3.  **Release:** Once validated, we publish the official version.

**For Contributors:**
You don't need to worry about bumping the version number in `pyproject.toml`. The maintainers will handle versioning upon release. Just ensure your PR description clearly states *what* you fixed so we can classify it (Patch vs Minor).

---

## Releasing and Publishing
*[back to top](#contributing-to-drumscript)*


This section explains how to create a new release of `DrumScript` and publish it to PyPI. 

There are two ways to do this. You can use your command line interface (CLI) to tag manually, or you can use the automated GitHub Action (`release.yml`).

The version is defined in `drumscript/__init__.py` and propagates automatically to `pyproject.toml`, documentation, and PyPI.

**We are currently looking to add new maintainers!** If you are interested in becoming a maintainer, please contact admins at hello.drumscript@gmail.com!

### Naming Convention for Tags
*[back to top](#contributing-to-drumscript)*
Whenever you create a release, you must use a specific naming format for the tag. The format is `vX.Y.Z`.
* `v` stands for version.
* `X` is the major version (e.g., 1 for a big stable release).
* `Y` is the minor version (e.g., 2 for new features or minor bumps).
* `Z` is the patch version (e.g., 0 for small bug fixes).
* Example: `v0.2.0` or `v1.0.4`.

### Option 1: Releasing from the Command Line (CLI)
*[back to top](#contributing-to-drumscript)*
Use these simple steps if you want to manually tag your code from your terminal and trigger the `publish.yml` workflow.

1. **Check your branch:** Make sure you are on the `main` branch and your code is fully up to date.
   ```bash
   git checkout main
   git pull origin main

```

2. **Tag the version:** Create a tag on your computer using the naming convention above.
```bash
git tag v0.2.0

```


3. **Push the tag to GitHub:** Send this tag to the remote repository.
```bash
git push origin v0.2.0

```


4. **Publish to PyPI:**
* Go to the `DrumScript` repository on the GitHub website.
* Click on **Releases** on the right side of the screen.
* Click **Draft a new release**.
* Choose your new tag (e.g., `v0.2.0`) from the dropdown menu.
* Add a title and notes, then click **Publish release**.
* *Note: Once you click Publish, the `publish.yml` workflow will automatically run and upload your new package to PyPI!*




### Option 2: Releasing using the GitHub Actions Automator
*[back to top](#contributing-to-drumscript)*

Use this option if you want GitHub to do the version bumping and tagging for you, using your `release.yml` file.

1. Go to the `DrumScript` repository on GitHub.
2. Click on the **Actions** tab at the top.
3. On the left side, click on the workflow named **Create Release**.
4. Click the **Run workflow** button on the right.
5. Type in the new version number (e.g., `0.2.0`), choose the release type, and add a short summary.
6. Click **Run workflow**.
* *Note: This will automatically update your version files, tag the code, create the GitHub release, and then trigger `publish.yml` to send it to PyPI.*


--

## Pull Request Process
*[back to top](#contributing-to-drumscript)*

1. Create a new branch (e.g., `feature/snare-detection` or `fix/tempo-bug`).
2. Make your changes.
3. Write or update tests in the `tests/` directory.
4. Run the test suite: `pytest tests/`
5. Submit a PR against the `main` branch.

We enforce **[Sphinx reST formatting DocString conventions](https://www.sphinx-doc.org/en/master/usage/restructuredtext/basics.html)** in developing our documentation and guidance. All contributed code must follow this.

---

## Before you submit a pull request

Please run the test suite and the linter locally, and tell us what you ran. The
[pull request template](https://github.com/DrumScript/DrumScript/blob/main/.github/PULL_REQUEST_TEMPLATE.md) asks for this, and we do read it.

```bash
uv sync --all-extras
pytest                                    # the whole suite, including the slow Demucs tier
ruff check . && ruff format --check .
```

`pytest -m "not slow"` is fine for a quick loop, but it skips every test that needs Demucs,
which is a large part of what DrumScript does. CI runs the fast tier only, so if you have not
run the slow tier, nobody has.

Please also:

* Say which Python version and operating system you tested on.
* Say plainly if you could not run something, and why. That is genuinely more useful than silence,
  and it is never held against you.
* Add a changelog entry under `[Unreleased]`.
* Strip output from any notebooks (`nbstripout`).

## How pull requests are reviewed

Every pull request is read line by line before it is merged, and the maintainer runs it locally
as well. This applies to everyone, maintainers included. It is not a comment on any contributor.

Changes to these get read with particular care, because a mistake there is expensive to undo:

* `.github/workflows/` - anything that runs in CI
* `uv.lock` and the dependency lists in `pyproject.toml` - anything that changes what gets installed

Expect questions. They are about understanding the change, not about doubting you.

---

## Coding Standards

To maintain consistency, please adhere to the following:

  * **Python Style:** Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/).
  * **Formatting:** We use `ruff`. The pre-commit hooks set up in step 3 will handle this automatically.
      * *Manual run:* `uv run ruff format .`
  * **Docstrings:** Every function must have a docstring.**`DrumScript` uses the [`Sphinx reStructuredText`](https://www.sphinx-doc.org/en/master/usage/restructuredtext/index.html) DocString convention**. All contributed code must follow this.

---

## Reporting Issues
*[back to top](#contributing-to-drumscript)*

If you find a bug, please open an issue on the [GitHub Issues page](https://github.com/DrumScript/DrumScript/issues).

  * **Be Specific:** "The code crashed" is hard to fix. "The code crashed with `ValueError` when inputting a 48kHz WAV file" is helpful!

  * **Provide Context:** Tell us your OS (Mac/Windows/Ubuntu/Linux) and Python version.  This information can be found by running the following code snippet:

  ```python
  import platform; print(platform.platform())
  import sys; print("Python", sys.version)
  import numpy; print("NumPy", numpy.__version__)
  import scipy; print("SciPy", scipy.__version__)
  import librosa; print("librosa", librosa.__version__)
  ```


It is recommended to check that your issue complies with the following rules before submitting:

-  Verify that your issue is not being currently addressed by other [issues](https://github.com/DrumScript/DrumScript/issues)
 or [pull requests](https://github.com/DrumScript/DrumScript/pulls).

-  Please ensure all code snippets and error messages are formatted in appropriate code blocks. See [Creating and highlighting code blocks](https://help.github.com/articles/creating-and-highlighting-code-blocks).

### Issue forms

We have drafted custom issue templates to help you submit feedback. 

- **[Open an Issue](https://github.com/DrumScript/DrumScript/issues/new)** for bugs or feature requests.
Please use the links below to submit your input:

  - **[Report a Bug](https://github.com/DrumScript/DrumScript/issues/new?template=bug_report.yml)**: Tell us if something is broken or behaving unexpectedly.
  - **[Request a Feature](https://github.com/DrumScript/DrumScript/issues/new?template=feature_request.yml)**: Suggest a new capability or improvement.
  - **[Submit Results](https://github.com/DrumScript/DrumScript/issues/new?template=submit_results.yml)**: Share a DrumScript output file to help improve the model or score generation.

- **[Submit a Pull Request](https://github.com/DrumScript/DrumScript/pulls)** for code changes.
- **[Discussions](https://github.com/orgs/DrumScript/discussions)** for discussions



---

## Similar Projects

No affiliation as yet, however. 

- **[librosa](https://librosa.org/)** - The spectral analysis library that powers DrumScript's onset detection and feature extraction.
- **[Demucs](https://github.com/adefossez/demucs)** - The stem separation model we use for isolating drums from full mixes.
- **[tepreece/drumscript (Golang)](https://github.com/tepreece/drumscript)** - A `(Go)lang` MIDI drum pattern scripting language by Tom Preece. Different use case (composing drum patterns via script), different technology (MIDI output rather than audio transcription). If you're looking to *write* drum patterns programmatically, check it out. Maintained by [@tepreece](https://github.com/tepreece)
- **[basic-pitch](https://github.com/spotify/basic-pitch)** - A lightweight yet powerful audio-to-MIDI converter with pitch bend detection (better for non-percussive audio). Maintained by Spotify.
- **[mir_eval](https://github.com/mir-evaluation/mir_eval)** - Standard evaluation metrics for music information retrieval tasks.
- **[onset_db](https://github.com/CPJKU/onset_db)** - Provides a dataset of annotated musical onsets for tuning and evaluating audio detection algorithms. Maintained by JKU Linz.

## Questions & Support
*[back to top](#contributing-to-drumscript)*

If you have questions, feel free to reach out at **[hello.drumscript@gmail.com](mailto:hello.drumscript@gmail.com)**.

Thank you for helping us build `DrumScript`! 🥁🚀 :D

---

<!--END-->