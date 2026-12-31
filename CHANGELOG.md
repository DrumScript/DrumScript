# **Changelog**

<!--date_added:thurs-28-may-2026-->
<!--date_updated:weds-23-december-2026-->


* All notable changes related to the repository and pypi distribution of `DrumScript` will be documented here
* Format follows **[Keep a Changelog](https://keepachangelog.com/en/1.0.0/)** and **[Semantic Versioning](https://semver.org/)**.
>
  > **[Keep a Changelog](https://keepachangelog.com/en/1.0.0/)** standard defines this order for naming items in a **`Changelog`**:
  > - **Added** - new features
  > - **Changed** - changes to existing functionality
  > - **Deprecated** - soon-to-be removed features
  > - **Removed** - removed features
  > - **Fixed** - bug fixes
  > - **Security** - vulnerability fixes


- **[Unreleased](#unreleased)**
- **[Released](#released)**
- **[Planned](#planned)**
<!--- **[Future releases](#future-releases)**-->

---
## ***Unreleased***
*[back](#changelog)*

*forthcoming/in progress*

> Items listed below are **currently in development** but **have not been distributed on PyPi**

> ### *Additions*
* Backing track directories are now named from the input audio filename instead of the hardcoded test_track_1.[#380](https://github.com/DrumScript/DrumScript/pull/380) by [@Daniel-X2](https://github.com/Daniel-X2)
* Pull request checks now reject commit messages carrying an AI co-author trailer. A line such as `Co-authored-by: Claude <noreply@anthropic.com>` adds that tool to the repository's contributor list, and GitHub copies those lines into the commit it creates on a squash merge, so they spread. The new step names the offending commit and fails the job, and a matching item has been added to the pull request template. [385](https://github.com/DrumScript/DrumScript/pull/385) (picked up in [381](https://github.com/DrumScript/DrumScript/pull/381))
* Extensive unit tests added for rudiment event classification, covering instrument thresholds, boundary cases, gating, transient checks, and lockout behavior. [#390](https://github.com/DrumScript/DrumScript/pull/390) by [@ducc13](https://github.com/ducc13)
  

> ### *Changes*
* `docs/development/contributor_guidance.md` is now a symlink to `CONTRIBUTING.md`, so there is a single contributor guide to maintain. The content that was only in the summary version has been merged into it. ([#315](https://github.com/DrumScript/DrumScript/issues/315))
* Integration test skip guards switched from `shutil.which("demucs")` to `importlib.util.find_spec("demucs")` in `tests/integration/test_stem_splitter_real.py` and `tests/integration/test_transcribe_real.py` ([#362](https://github.com/DrumScript/DrumScript/pull/362) by [@ashenthefox](https://github.com/ashenthefox)). The PATH check stopped matching how DrumScript invokes Demucs when the call moved to `python -m demucs`, so the guards could skip on a machine where the module was importable, or let the tests run on one where it was not.
* `separate_audio()` now raises `RuntimeError` rather than `FileNotFoundError` when the Python interpreter itself cannot be started ([#362](https://github.com/DrumScript/DrumScript/pull/362)). This is a rare path, reachable only if `sys.executable` is missing or unrunnable, but any caller catching `FileNotFoundError` around `separate_audio()` will no longer see it. `extract_drum_stem()` still raises `FileNotFoundError` in the same situation, so the two paths currently disagree.
* Updated the development dependency Ruff from 0.15.22 to 0.17.7 in uv.lock. Lint and formatting checks passed with the new version. [#386](https://github.com/DrumScript/DrumScript/pull/386)


> ### *Fixes*

* `separate_audio()` now reports a missing Demucs install clearly instead of dumping a raw traceback ([#359](https://github.com/DrumScript/DrumScript/issues/359), [#362](https://github.com/DrumScript/DrumScript/pull/362) by [@ashenthefox](https://github.com/ashenthefox)). Running Demucs as a module means an absent install surfaces as a non-zero exit from `subprocess`, not as `FileNotFoundError`, so the old handler fell through to the generic branch. It now checks stderr for `No module named demucs` and returns the same install guidance `extract_drum_stem()` already gave.
* Roadmap links repaired in `docs/index.md` and `docs/about.md` ([#354](https://github.com/DrumScript/DrumScript/issues/354), [#369](https://github.com/DrumScript/DrumScript/pull/369) by [@ashenthefox](https://github.com/ashenthefox)). Both read `./docs/guide/roadmap.md`, which resolves to `docs/docs/guide/roadmap.md` from a page already inside `docs/` and 404s on the published site. Corrected to `guide/roadmap.md`.
* `extract_drum_stem()` now raises `RuntimeError` rather than `FileNotFoundError` when the Python interpreter cannot be started, matching `separate_audio()` ([#373](https://github.com/DrumScript/DrumScript/issues/373)). Both call sites run Demucs as `[sys.executable, "-m", "demucs", ...]`, so a missing Demucs exits non-zero and is handled by the branch above. The only way to reach this handler is an interpreter that will not run, and the old message told users to reinstall DrumScript, which does not fix that. Six assertions in `tests/unit/test_stem_splitter_cleanup.py` updated, and `test_demucs_not_installed` renamed to `test_python_interpreter_cannot_be_started`.
* Four broken docs links reported by the Sphinx build repaired ([#375](https://github.com/DrumScript/DrumScript/issues/375), [#381](https://github.com/DrumScript/DrumScript/pull/381) by [@noureend](https://github.com/noureend)). `troubleshooting.md` had a link with an empty target, `glossary.md` wrapped the librosa URL in doubled parentheses, and `roadmap.md` linked to two anchors that no heading generates. The changelog links in `announcements.md`, `configuration.md`, `troubleshooting.md` and `usage.md` now use the `{doc}` role: Sphinx follows the `docs/changelog.md` symlink to the root `CHANGELOG.md`, outside the docs source folder, so a Markdown link to it could not be resolved.
* Corrected CLI documentation for MIDI filenames, invalid --ts warnings, and standalone stem_splitter flags [#392](https://github.com/DrumScript/DrumScript/pull/392) by [@ducc13](https://github.com/ducc13)


> ### *Tests*

* `TestSeparateAudioDemucsErrors` added to `tests/unit/test_stem_splitter_cleanup.py` ([#362](https://github.com/DrumScript/DrumScript/pull/362)). Three cases: a missing module gives actionable guidance, an unrelated Demucs failure keeps its exit code and stderr for debugging, and an unstartable interpreter is not misdiagnosed as a missing CLI. Each also asserts the user's files survived.
* `tests/unit/test_docs_roadmap_links.py` added ([#369](https://github.com/DrumScript/DrumScript/pull/369)). Parametrised over `index.md` and `about.md`, it resolves every markdown `[roadmap](...)` link against its source page and asserts it lands on `docs/guide/roadmap.md`, so this class of broken link cannot return silently.
* `tests.yml` now removes the runner's `packages.microsoft.com` apt source before `apt-get update`, so a 403 from a repository DrumScript installs nothing from can no longer exit 100 and fail the whole test matrix. `fail-fast: false` added at the same time, so one matrix job stops cancelling the other four. ([385](https://github.com/DrumScript/DrumScript/pull/385))(Picked up in [381](https://github.com/DrumScript/DrumScript/pull/381))

<!--* Migration of dependencies to python 3.13-->


---

## ***Planned***
*[back](#changelog)*

* *in development* **DrumScript-web:** free-to-use browser-based UI


--- 

## **Roadmap**
see also https://drumscript.github.io/DrumScript/latest/guide/roadmap.html
<!--#### ***August 2026 and beyond***-->

##### **[1.0.0] - Beta release - Target: late-2026**
>
###### *Additions*
- `output_midi`, `output_json`, `output_xml` flags to be added to `transcribe()` for multi-format export
- Code-to-DrumScript label mapping expanded beyond `KD`/`SD`/`HH` to cover full-kit classes (toms, crash, ride)
- Repository statistics badge (shields.io endpoint) for README and docs homepage: extend `repo-stats.yml` to write a small JSON (`schemaVersion`, `label`, `message`, `color`) to the `github-repo-stats` branch on each daily run, so shields.io can render live view/clone counts rather than a static link #296
<!-- SUPERSEDED: Python 3.13 support added in Unreleased (#303).
- Check compatibility for Python 3.13 (#299)
-->
<!-- SUPERSEDED: shipped ahead of 1.0.0 as `midi_only` on `transcribe()`, see the Unreleased
     section above. The remaining `output_midi`/`output_json`/`output_xml` work above still stands.
- Added `export_midi()` support for transcribing audio files directly to MIDI without generating PDF or JSON output, along with the CLI `--midi-only` flag.
-->
>
###### *Changes*
- Transcription function docstrings to be updated to make clear that drum-only audio is expected as standard input
- README to be updated to clarify expected input for transcription functions
- Example notebooks to be updated to reflect expected drum-only audio input
- Better audio samples needed for runbooks - not synthetic, which has created messy outputs
- Runbook presentation to be tidied: one variable per line, properly tested
- Improve documentation: clearer docstrings for the `rudiment` flag/functionality
- Check if `is_rudiment` applies to `score_builder` function - is it relevant, per `drumscript/main.py`?
- Refactor `main.py` argparse block into a `build_parser()` function so `tests/unit/test_cli_args.py` can import the real parser instead of mirroring it
- Clarify in docs/docstrings that input format is not limited to .wav/.mp3 - any format librosa (+ ffmpeg) supports works. ffmpeg is only required for MP3 input decoding and MP3 stem output
>
  *(breaking)*
  *  `full` parameter removed entirely from `transcribe()`, `extract_stems()`, and `detect_tempo()`. Users must use `verbose` instead. 
  *  This was implemented as a deprecation shim in [v0.1.6 release](#016---june-2026)
  *  Deprecation warning for `--full= flag` will be removed
  *  `tests/unit/test_deprecation_warnings.py` deleted (or flipped to assert `full` now raises `TypeError`)
  *  From 1.0.0 (beta) the flag `verbose=` will provide dictionary-based outputs, ie for cli-users and developers.
  *  This change, originally, was made in  [v0.1.6 release](#016---june-2026) to prevent confusion between `--full` flag outputting verbose in drumscript wrappers and the `full=true` functionality for specifying within `transcribe()` function that the input audio is polyphonic (non-drum-only) and therefore requires Demucs extraction *prior* to applying DrumScript's deterministic classification model for transcription. 
  *  As a side note, and for completeness, DrumScript functions default to drum-audio only inputs. User must indicate if the input_audio is not solo drum audio.
  *  `_TranscribeResult` string compatibility removed - `transcribe()` returns a plain `dict`
  *  `docs/guide/usage.md`: the silent 4/4 fallback in `pdf_exporter.py` line 138 is a code smell independent of the docs - a user typo like `--ts 44` also silently becomes 4/4. A `print` warning in that `except ValueError` would be a small improvement on documentation #297
>
###### *Fixes*
- Cymbal and hi-hat stem rendering: note tails and heads correctly aligned
- `main.py` structural bug: duplicated pipeline inside `except` block needs removing, error handling needs restructuring
- `ds.transcribe()` return value only references PDF path, but `score_builder.build_score()` silently writes JSON + MIDI too. Output behaviour needs documenting clearly and aligning between CLI and Python API
- `ds.extract_stems(verbose=True)` does not return the backing-track path (#266). It calls `separate_audio()`, whose dict includes the backing-track path under `mix`, but then discards that dict and builds its own (`status`, `drum_stem_path`, `original_file`, `output_directory`) - dropping the one path the user asked for when calling with `drumless=True`. The backing track is created on disk but its location is never reported, so the caller has to reconstruct it from `output_directory` plus the `<input>_no_drums.<ext>` naming convention. Fix: carry the path through from `separate_audio()` under a readable key, `backing_track_path` (rather than reintroducing the terse `mix`), and update the README backing-track example to use it. Keeps the readable key names introduced in v0.2.0 while restoring the missing path (#298)
>
###### *Tests*
- **Onset timing precision**: investigate user feedback on score generation. Though quantisation is used, look at the extent to which slight imperfections in onset detection cause notes to be placed at incorrect positions in the score (e.g. snare hit at 0.503s instead of 0.500s generates spurious rests). https://github.com/DrumScript/DrumScript/issues/274
>

---
>
> ## **Released**
*[back](#changelog)*

Items listed below are fully implemented and **published to pypi** under an official version

### **[0.4.0] - November 2026**
>

> **Minor-version bump.** Adds Python 3.13 support by migrating to numpy 2.x, and
> announces the deprecation of Python 3.9.
>

> ### *Changes*

**Dependencies:**
* **Python 3.13 support, via the numpy 2.x migration** ([#303](https://github.com/DrumScript/DrumScript/issues/303), [#355](https://github.com/DrumScript/DrumScript/pull/355) by [@yucheng-du](https://github.com/yucheng-du)). `numpy<2` relaxed to `numpy<3`, and `requires-python` raised from `<3.13` to `<3.14`. numpy 1.x has no cp313 wheels on PyPI, which is why the two were always a single linked task. No source changes were needed for numpy 2: `ruff check --select NPY201` and a search for removed numpy 1.x APIs found nothing to fix.
* Added `audioop-lts` as a dependency on Python 3.13 and above only. Python 3.13 removed the stdlib `audioop` module (PEP 594), which `pydub` imports at import time, so `import drumscript` fails on 3.13 without it. It does arrive indirectly through `librosa`, but DrumScript imports `pydub` directly and should declare what it needs rather than rely on a transitive dependency.
* `librosa` capped to `<1`. librosa 1.0 removed the `audioread` fallback, so a missing file raises `soundfile.LibsndfileError` rather than `FileNotFoundError`, which `tests/unit/test_audio_loader.py::TestLoadAudio::test_raises_on_missing_file` asserts. This is a holding measure rather than the intended end state ([#365](https://github.com/DrumScript/DrumScript/issues/365)). On Python 3.13 the cap also keeps `audioread`, `standard-aifc`, `standard-chunk` and `standard-sunau` in the dependency tree, all PEP 594 "dead battery" redistributions.
* `uv.lock` regenerated.

**CI and documentation:**
* Python 3.13 added to the test matrix in `tests.yml` and to the classifiers in `pyproject.toml`. The supported-range line updated in `README.md`, `docs/index.md` and `docs/about.md`, and the `audioread` row in `docs/guide/troubleshooting.md` rewritten to explain the 3.13 backport packages.
* `tests.yml` pinned to `ubuntu-24.04`. The `ubuntu-latest` label moved to Ubuntu 26.04 in October 2026, and `actions/python-versions` has no 26.04 build for Python 3.9 because it is end of life, so the 3.9 matrix entry could no longer start. 3.10 through 3.13 all have 26.04 builds, so this pin comes out as soon as 3.9 is dropped ([#364](https://github.com/DrumScript/DrumScript/issues/364)).

> ### *Deprecated*
* **Python 3.9 support will be removed in a future release** ([#364](https://github.com/DrumScript/DrumScript/issues/364)). 3.9 reached end of life in October 2025. Supporting it caps numpy at 2.0 (2.1 requires 3.10, 2.3 requires 3.11, 2.5 requires 3.12), it is the only version where the Demucs integration tests fail, it requires a lameenc downgrade because the locked 1.8.2 has no macOS wheel for 3.9, and it now forces the CI runner to stay on an older Ubuntu image.

### **[0.3.0] - November 2026**
>

> **Minor-version bump.** Adds MIDI-only export, a transcription regression
> harness, and expanded benchmark dataset coverage.
>

> ### *Additions*

**API/CLI:**
* Added `export_midi(..., from_audio=True)` to export audio directly to MIDI without generating PDF or JSON files, and introduced the `--midi-only` CLI flag.
-->
* Added a `midi_only` option to `transcribe()` and a matching `--midi-only` CLI flag, which write the MIDI file and skip the PDF and JSON exports. The transcription itself is unchanged: onsets are still detected and hits still classified, because a MIDI file of drum notes cannot be produced without that work. Only the two other writes are suppressed, so there is still one transcription pipeline rather than two.
* Added `midi_only` to `score_builder.build_score()`, which is the single place that decides which files get written. Both the CLI and the Python API pass the flag straight through to it.
* Fixed MIDI export when the output filename has no parent directory. `os.path.dirname()` returns an empty string for a bare filename such as `my_drums.mid`, and `os.makedirs("")` raises `FileNotFoundError`. Carried over from [#348](https://github.com/DrumScript/DrumScript/pull/348).

**Documentation:** 
* Added blurb to `README.md`, `docs/index.md` and `docs/about.md` about build process and current development people
* Added troubleshooting page to documentation, with navigation tab for known dependency issues/errors impacting DrumScript
* Added issue forms for `bug_report`, `feature_request` and `submit_results` to make giving feedback easier
* Added PyPI version and monthly download badges to the badge blocks in `README.md` and `docs/index.md`, both served live by [shields.io](https://shields.io) so neither needs a workflow or a manual bump. The version badge tracks the latest published release; the downloads badge reads [pypistats.org](https://pypistats.org/packages/drumscript), which excludes mirror and bot traffic. Mirror-inclusive counts run roughly 2.3x higher, so the mirror-excluded figure was chosen as the honest one.
* Added additional docstring to lines 23, 39-41 of `drumscript/notation_generator/score_builder.py` to indicate default behaviour for time signature (4/4 is default) and to specify non-zero constraint on quantization_subdivision

**Testing:**
* Added a transcription regression harness at `tests/regression/`, replacing the manual before/after routine. One file, `test_regression.py`, is both a pytest module and a command-line tool with `run`, `compare` and `verify` subcommands. `run` transcribes every file in the config, verifies the outputs and archives them to a dated folder with a `manifest.json` recording the commit, whether the tree was dirty, per-entry timings and results. `compare` diffs two archives and reports what moved. `verify` re-checks an archived folder against the current expectations.
* Two kinds of check, driven by one config. A `track` entry has no known-correct transcription, so it is compared against a previous run. A `single_hit` entry is an isolated drum or cymbal recording with a known answer, so it is asserted: a kick sample must classify as `kick`. The `kind` field distinguishes them.
* Added `tests/regression/songs.example.json`, a committed template documenting the config schema. The working copy, `songs.json`, is gitignored, so nobody's audio file list is published. Without it the pytest tests skip and the CLI prints setup instructions, so a fresh clone is never broken by its absence.
* Added `scripts/check_harness.sh`, a smoke test for the harness itself. Runs the cheapest checks first, with `--full` and `--prove` for the slower ones. Per-step logs go to `scripts/logs/check_harness/<timestamp>/`.
* Added `tests/regression/README.md` documenting the config schema, every flag, the exit codes and how to substitute your own audio.

> ### *Changes*
**Benchmarks:**
*  Updated the IDMT benchmark dataset layout and documentation, including local dataset storage under `benchmarks/datasets/`, expanded setup guidance, and a template for adding future benchmark datasets. [#321](https://github.com/DrumScript/DrumScript/pull/321)
* Added MDB-Drums full-kit benchmark support with dataset mappings, documentation, and adapter tests. [#330](https://github.com/DrumScript/DrumScript/pull/330)
* Added diagnostic modes to `drumscript/utils/research/analyze_idmt_dataset.py`: per-onset pipeline-stage attribution (`--diagnose-kick`), capture of features for all detected onsets, and a threshold grid sweep scoring candidate rules by precision, recall and F-measure (`--sweep-csv`, `--top`).
<!--* Added `drumscript/utils/research/analyze_mdb_dataset.py`: full-kit stage attribution, per-class confusion reporting, and per-class feature distributions for MDB-Drums.UNCOMMENT WHEN WORK IS DONE-->
* Added ENST-Drums full-kit benchmark adapter (`drumscript/datasets/enst.py`), registered in `benchmarks/run.py`. Follows the MDB "direct notation equivalent or exclude" mapping; tom labels are left unmapped pending a decision, and are logged rather than silently dropped. First run pending.
* Added `drumscript/utils/research/analyze_enst_dataset.py`: ENST-Drums equivalent of the MDB diagnostics script (stage attribution, confusion reporting, per-class feature distributions), with `--audio` and `--subset` flags.
* Expanded benchmark dataset coverage (ENST-Drums, MDB-Drums) building on the IDMT-SMT-Drums V2 foundation shipped in v0.1.6.
  
**Classification:**
* **Kick drum detection threshold recalibrated.** `KICK_LFER_MIN` lowered from `0.32` to `0.08` in `constants.py`. The original value was derived from isolated drum stems; because LFER is a ratio of sub-150Hz energy to total energy, simultaneous hi-hat energy in mixed audio suppresses it, so the threshold sat above the median LFER of a genuine kick (0.213 across 5,387 annotated IDMT onsets). Mean kick F-measure on IDMT-SMT-Drums V2 rose from a rule firing on 27.9% of reference kicks to one firing on 86.3%, with zero-scoring tracks falling from 31/95 to 0/95. On MDB-Drums, mean kick F-measure rose from 0.397 to 0.721. No other instrument class changed on either dataset. Frequency bounds (`KICK_FREQ_MIN`, `KICK_FREQ_MAX`) deliberately left unchanged to avoid widening the kick band into the snare and tom ranges.
-  *fix in progress* **Known issue:** Tom, ride and crash rules currently produce zero predictions against MDB-Drums (835 ride and 64 tom reference hits, 0 estimates). These are unreachable rules rather than mis-tuned thresholds.  
* Tidied up branch tree on remote #311

**Benchmarks:**
* *(breaking, benchmark CLI only)* Each adapter's `DATASET_NAME` now matches the dataset's native unzipped folder name under `benchmarks/datasets/` (`IDMT-SMT-DRUMS-V2`, `MDBDrums-master`, `ENST-drums-public`), so datasets no longer need renaming. The `run.py` subcommands and the `outputs/benchmarks/<dataset>/` archive folders change to match (e.g. `run.py idmt` becomes `run.py IDMT-SMT-DRUMS-V2`). Earlier runs remain under the old folder names.
* Adapter attribute `CODE_TO_DRUMSCRIPT` renamed to `DRUMSCRIPT_DICT` across the IDMT and MDB adapters, `benchmarks/run.py`, `analyze_mdb_dataset.py` and the adapter contract test.
* `benchmarks/README.md`, `tests/README.md`, `tests/tree_tests.txt`, the root `README.md` and `tree.txt` updated for the ENST adapter, the renamed dataset folders and the current test counts (142 unit tests).

**Testing:**
<!--* `scripts/backup.sh` now runs without prompting when `E2E_TIMING`, `E2E_REASON` and `E2E_BACKUP_NUM` are set, so the harness can call it unattended. Any variable left unset still prompts exactly as before, so running it by hand is unchanged. The three original `read -r -p` lines are commented out above the new block rather than deleted, per project convention.-->
* Renamed the "Regression tests" section to "Behaviour-locking unit tests" in both `tests/README.md` and `docs/development/testing_guidance.md`. Those are ordinary unit tests pinning previously-fixed behaviour, and the old name collided with the new `tests/regression/` harness. Both sections now cross-reference each other so the two cannot be confused.
* `docs/development/testing_guidance.md`: the Suite Layout tree printed `tests/` twice, nested inside itself, and omitted `test_pdf_time_signature.py`. Replaced with a single correct tree including `regression/`. The Test Pyramid's bottom row, previously an unoccupied "End-to-end" entry, now describes the transcription regression tier.
* `tests/tree_tests.txt` regenerated for the new folder.
* Added `tests/unit/test_stem_splitter_cleanup.py` (10 tests) pinning the [#356](https://github.com/DrumScript/DrumScript/issues/356) behaviour: no error path deletes anything DrumScript did not create, including a directory the caller named explicitly; partial and empty Demucs output is still cleaned up; a non-empty folder of the same name is left alone; and Demucs is invoked as a module. Demucs, torch and audio are all stubbed out, so the file needs none of them and runs in the fast loop. Documented in `tests/README.md` and `docs/development/testing_guidance.md` under "Behaviour-locking unit tests". reported by [@TakeoIschiFan]
* Unit case count updated to 180 across 15 files in `tests/README.md`, `docs/development/testing_guidance.md` and the root `README.md`. Superseded figures commented out rather than deleted, per project convention.

> ### *Fixes*
   [#356](https://github.com/DrumScript/DrumScript/issues/356). All three error paths in `extract_drum_stem()` ended in `shutil.rmtree(temp_output_dir)`. `temp_output_dir` is the caller's `output_dir`, which defaults to `Path.cwd()`, so `drumscript song.flac --full-song` run from a folder with Demucs unavailable deleted that folder and everything in it. The variable name was left over from an earlier version that genuinely did use `tempfile.mkdtemp()`, and kept implying the directory was disposable long after it had stopped being so. Cleanup now goes through a new `_cleanup_demucs_output()` helper, which removes only `<output_dir>/htdemucs/<input stem>/`, the folder Demucs itself created, then removes the `htdemucs/` parent with `rmdir()` so an empty folder left behind by a failed run is tidied while a non-empty folder of the same name is never touched. The three original `shutil.rmtree` calls are commented out above the replacements rather than deleted, per project convention.
* **Demucs not found on `PATH` after `uv tool install`.** Demucs is now invoked as `[sys.executable, "-m", "demucs", ...]` rather than the bare `demucs` console script. `uv tool install drumscript` links DrumScript's own entry point but not Demucs's, so the package was installed and importable while the `demucs` command was absent from `PATH`. That is how the reporter in #356 reached the error path at all. A genuinely missing module now produces a targeted "Demucs is not installed" message rather than a raw Python traceback pasted into the error output.
* warn when an invalid time signature falls back to 4/4 instead of failing silently
* Root `README.md` benchmarking section: the MDB code block was missing its closing fence, so the results paragraph rendered as code; and the IDMT example placed the global `--limit` flag after the dataset name, which `run.py` rejects.
* **Python 3.13 not supported.** DrumScript pins `numpy<2`, and numpy 1.x has no cp313 wheels on PyPI. This caused `pip install drumscript` on Python 3.13 to fall back to a source build (which requires a C toolchain most users don't have), producing a confusing `Compiler cc cannot compile programs` error rather than a clear "unsupported Python version" message. `requires-python` lowered from `<3.14` to `<3.13` in `pyproject.toml`. Python 3.13 support planned once DrumScript migrates to `numpy>=2` (see [#303](https://github.com/DrumScript/DrumScript/issues/303)).
* **E2E runs could fail silently.** `drumscript.main` prints errors but still exits 0, so a failing track did not stop the `&&` chain. In the 19 September before/after comparison, one of the songs failed with `Audio file not found` in *both* halves, so the side-by-side log diff looked clean while that track contributed nothing. `run_e2e.py` checks every audio file exists before running anything (exit 2, nothing run), and afterwards confirms the `.json`, `.pdf` and `.mid` were genuinely written - it never trusts the return code. The underlying exit-code behaviour in `main()` is unchanged and remains open.

> **Known debt being paid down alongside the alpha's fundamental work (model + score generation).** These are treated as bugs to fix, not future features - but they are not allowed to displace the core classification/score-generation work:

* **numpy 2.x migration** - move from the current `numpy<2` pin to `numpy>=2`. This is the blocker for Python 3.13 support: the two are a single linked task (migrate to numpy 2 -> unblocks 3.13 -> add 3.13, and test 3.14, to the CI matrix). Requires cross-checking numba, librosa, and scipy at numpy 2, and fixing any numpy 1.x-only API usage in the codebase (see [#303](https://github.com/DrumScript/DrumScript/issues/303)).
* **pydub `SyntaxWarning` surfacing in the CLI** - pydub has an upstream `SyntaxWarning` on Python 3.12 that currently leaks to users when running the CLI. To be suppressed via `warnings.filterwarnings` targeting `pydub.utils`.

---

### **[0.2.1] - August 2026**
>

> **Patch release.** Fixes a broken install experience on Python 3.13.
>
> ### *Fixes*
>
* `pyproject.toml`: `requires-python` lowered from `<3.14` to `<3.13`. Python 3.13
  installs of v0.2.0 failed with an obscure `Compiler cc cannot compile programs`
  error, because pip fell back to building numpy 1.x from source (numpy 1.x has no
  Python 3.13 wheels). pip now refuses cleanly with a clear message instead.
  Python 3.13 support is tracked in [#303](https://github.com/DrumScript/DrumScript/issues/303).

---

### **[0.2.0] - August 2026**
>

> **First minor-version bump**
> 
> Signals the start of the breaking-change track for --full flag (replaced by --verbose) ahead of v1.0.0 beta.-->
>
> ### *Additions*
>
* Versioned documentation deployment via `docs.yml` GitHub Actions workflow (`docs/versioned-deploy` branch):
  - Documentation now deploys to version-specific folders on `gh-pages` (e.g. `/v0.1.6/`, `/v0.2.0/`)
  - Tag pushes (`v*`) deploy to both `/<tag>/` and `/latest/` folders
  - Main branch pushes deploy to `/dev/` folder (bleeding-edge docs)
  - Root `index.html` auto-generated on tag push, redirects to `/latest/`
  - `keep_files: true` ensures older version folders are never deleted
  - Existing root-level docs remain untouched until explicit cleanup
  - Contributor and Developer updated guidance (#283, #132, #291)
* Added version drop down to shibuya documentation (#183, #281)
* Added [repo-stats.yml](.github/workflows/repo-stats.yml) GitHub Actions workflow: daily (23:00 UTC) collection of repository traffic statistics (views, clones, stars, forks, referrers, popular paths) via [github-repo-stats](https://github.com/jgehrcke/github-repo-stats). Data persisted to `github-repo-stats` branch. Overcomes GitHub's 14-day traffic data retention limit and tracks usage
* Added `Traffic` section to [README](./README.md#traffic) with links to daily-updated repository statistics report (PDF and HTML), generated by `repo-stats.yml` via [github-repo-stats](https://github.com/jgehrcke/github-repo-stats)
* Added CHANGELOG reference to README table of contents (Sphinx docs already linked via symlink)
* `_TranscribeResult` deprecation shim class in `drumscript/__init__.py`: dict subclass with `__str__` and `__fspath__` methods that emit `DeprecationWarning` when the return value of `transcribe()` is used as a string. Provides smooth migration path from v0.1.x string return to v1.0.0 dict return.
* Added `scripts/verify_release.sh` - 56-
* check release verification script covering every documented CLI command and public API function, run in a clean temporary directory to catch environment assumptions (e.g. the missing-`outputs/` bug)
<!--* Added `scripts/close_issues_v020.sh` - batch `gh issue close` script (with per-issue comments) for the GitHub issues resolved in v0.2.0-->
* Added timeout to jobs block in `tests.yml` and add `--no-install-recommend` to linux system dependencies job to prevent `apt-get` issues in workflow
*  `scripts/backup.sh` and `scripts/collect_code.sh` are now tracked in the repository rather than gitignored, so the archiving and code-bundling helpers are public.
>
> ### *Changes*
>
* Updated table ordering in `docs/index.md` to match right sidebar ordering and added missing sidebar navigation point for tempogram-detection
* Amended documentation to remove bold markdown formatting for H1 references feeding into the side-nav bar visual presentation, for all except `DrumScript CLI Reference`; fixed ordering side in toctree (docs/index.md) for `User Guide` submenu to 1. remove duplicated `usage` reference in toctree and 2. reorder items alphabetically. Amended right hand navbar so that H2 links are now alphabetical.
* Updated and tidied the examples for extract stems in README.md; split example up into extract stems and backing track function examples. (#85)
* Standardised git tag naming convention from `drumscript__vX.Y.Z-alpha` to `vX.Y.Z` (e.g. `v0.1.6`). Old tags remain on remote (branch protection prevents deletion) but are ignored by the `docs.yml` workflow which only triggers on `v*`.
* `transcribe()` non-verbose return type changed from `str` to `_TranscribeResult` (a `dict` subclass). The return value is a dict with `pdf_path`, `json_path`, and `midi_path` keys. For backwards compatibility, using the result as a string still works (returns the PDF path) but emits a `DeprecationWarning` directing users to use `result['pdf_path']` instead. String behaviour will be removed in v1.0.0.
* Updated `tests/unit/test_transcribe.py` to reflect `_TranscribeResult` return type: replaced string assertions with dict key checks, added tests for deprecation warning on string usage, added test for verbose dict including `json_path` and `midi_path`
* Updated `README.md` Quick Start examples to use new dict-based `transcribe()` return with deprecation note
* Updated `docs/guide/usage.md` section 6 with new `transcribe()` return type examples; filled in previously empty Extract Backing Track and Extract Drum-Only Audio sections
* Added repository statistics link to `docs/index.md` homepage
* Consolidated `twine` into the `dev` optional-dependency group in `pyproject.toml`; removed the now-redundant `[dependency-groups]` section
* Excluded markdown from ruff via `extend-exclude = ["*.md"]` in `pyproject.toml`. ruff >=0.16 formats Python code blocks inside `.md` files by default, which reflows deliberate one-liner snippets (e.g. `import platform; print(...)`) and collapses readable multi-line examples. No-op on the currently locked ruff 0.15.22; prevents CI breaking on a future `uv lock --upgrade`
* `drumscript/main.py` console entry point fixed: `[project.scripts]` repointed from `drumscript.main:main` to `drumscript.main:cli`. The generated console wrapper calls its target with no arguments, but `main()` requires `input_audio_path`, so `drumscript ...` raised `TypeError` on every invocation since the first PyPI release (v0.1.3). `build_parser()` and `cli()` extracted to module level; `main()` itself unchanged. (#176)
* `docs/guide/cli_reference.md` audited: added the missing `--rudiment` flag, corrected the primary entry point from `python drumscript/main.py` to the `drumscript` console command, corrected the onset_detector standalone usage note, and expanded the worked examples from 3 to 6. (#107)
* `docs/guide/usage.md`, `docs/guide/glossary.md`, `docs/guide/configuration.md` and `docs/guide/installation.md` audited and corrected: removed references to a non-existent `StemSplitter` class, `ds.AudioLoader`, `ds.main` / `python -m ds.main`, a `threshold` parameter on `detect_onsets()`, and underscore time-signature syntax; `configuration.md` rewritten to document the real configurable constants; `uv sync --all-groups` corrected to `--all-extras`. Superseded blocks commented out rather than deleted, per project convention. (#7)
* updated `transcribe.py` and `extract_stems.py` notebooks/runbooks, as well as audited the Colab notebook https://colab.research.google.com/drive/15yBGu6WURPyiH-sEQ82g_2T2wKqiIPsq#scrollTo=qpnuXCSle5V0
*  Ruff now excludes `*.sh`, so a shell script passed to it explicitly is not parsed as Python (#344)
>
> ### *Fixes*
>
* Adjusted documentation so that when version appears in documentation it is no longer hardcoded, but linked to `import importlib.metadata` in `drumscript/__init__.py` [Reduces maintenance burden on contributors]
* Updated version in pyproject.toml from `v0.1.5` to `v0.1.6` (This should have been changed *prior* to pypi release of v0.1.6 on Thursday 18 June 2026)
* Fixed `create_backing_track` runbook; replaced and tidied functions in drumscript_interactive_notebook on Colab
* `ds.transcribe()` non-verbose return now exposes all output paths (PDF, JSON, MIDI) instead of only the PDF path. Previously, `score_builder.build_score()` silently wrote JSON and MIDI files but `transcribe()` only returned the PDF path - users had no way of knowing the other files existed
* Investigated `drumscript/main.py` (~line 26) `.wav` comment: comment was misleading - referred to stem output format, not input format. Clarified to reflect actual behaviour
* `ds.transcribe()` now reports only the output files that were actually written. `score_builder.build_score()` exports JSON, PDF and MIDI in three independent `try`/`except` blocks, so a failure in one does not stop the others - but it returned `None`, giving callers no way to tell which succeeded. `transcribe()` therefore advertised all three paths unconditionally, including files never written to disk. `build_score()` now returns a dict of the paths it successfully wrote, and `transcribe()` reports that; a non-dict return (older `build_score`, or a test double) falls back to the computed paths so existing callers are unaffected
* `release.yml` version-bump `sed` anchored to leading whitespace. The previous pattern matched any line containing `__version__ = "X.Y.Z"`, so it rewrote the commented-out historical line alongside the live fallback in `drumscript/__init__.py`, destroying the record of the previous version on every release. Also tightened `[0-9]*` to `[0-9]\+` so it cannot match an empty version string
* CLI stem flags (`--drumless`, `--all-stems`, `--mute`) now work on the happy path. `separate_audio()` was only ever called from inside the `except` handler in `drumscript/main.py`, so `drumscript song.mp3 --drumless` ran the transcription pipeline, succeeded, and exited without producing a backing track - silently, with no error. Stem handling moved into the primary `try` block: full separation for stem flags, the cheaper `extract_drum_stem()` for `--full-song` alone, and both combined when transcription follows separation. The Python API (`ds.extract_stems()`) was never affected
* Removed the unreachable second `except Exception` clause in `drumscript/main.py`. The handler above it already caught `Exception`, so it could never run; the duplicated pipeline that lived inside the first handler also propagated exceptions uncaught, since a sibling `except` cannot catch them. Both blocks commented out rather than deleted, per project convention
* `build_score()` now creates the output directory before exporting. `midi_exporter` and `xml_exporter` each created it themselves, but the JSON write and `pdf_exporter` did not - so running the CLI from any directory without an `outputs/` folder (e.g. a pip-installed user working outside the repo root) silently produced a MIDI file and nothing else, with only warning prints and no failure exit code. Creating it centrally in `build_score()` fixes every caller, CLI and Python API alike. Caught by the new integration tests, which run in a clean temporary directory
* amended `ds.AudioLoader` references in `docs/guide/usage.md` and fixed to reflect correct version `ds.load_audio`
* `git-lfs` install instructions added to the `README.md` System Dependencies section - previously undocumented, which left first-time contributors with confusing Git LFS pointer files instead of the example audio. (#272)
* Confirmed `onset_detector.py` standalone mode takes a user-supplied audio path (`python -m drumscript.audio_processor.onset_detector <audio_file>`) rather than hardcoded test paths, and documented it in `cli_reference.md`. (#102)
>
> ### *Tests*
>
* Did full audit of all `drumscript` code to ensure `full-flag` / `full_flag` consistency throughout, following v0.1.6 release fix replacing `full=True` with `verbose=True` (`DeprecationShim`)
* Fixed Sphinx build errors for documentation
* Amended structure of index in [README.md](README.md) and added missing H2 headers
* Investigated `main.py` `.wav` comment and input/output format behaviour: confirmed `load_audio()` supports any format librosa can decode (wav, mp3, flac, ogg); ffmpeg only required for MP3 input decoding and MP3 stem output
* Added 4 tests to `tests/unit/test_transcribe.py` (16 → 20) covering written-path reporting: failed export omits its path, all-success reports all three, `None` return falls back to computed paths, verbose dict reflects the same
* Added `tests/integration/test_transcribe_real.py` (15 tests) with real end-to-end coverage, nothing mocked. Fast tier (12 tests, drum-only audio, no Demucs) verifies `transcribe()` writes PDF/JSON/MIDI to disk, the JSON parses, the `_TranscribeResult` deprecation shim and `__fspath__` work, and `build_score()` reports only files that exist - marked `integration` but not `slow`, so it runs in CI under `pytest -m "not slow"`. Slow tier (3 tests, requires Demucs) covers the CLI stem flags including `--drumless` producing a backing track without a score

>
### **[0.1.6] - June 2026**
>
> **`v0.1.6` is the final v0.1.*x* release.** 
> After this, the next release jumps to v0.2.0 to signal the deprecation shim for the `full` → `verbose` removal.
>
#### *Additions*
- Deprecation shim for `full` parameter on the Python API:
  - New `verbose` parameter added to `transcribe()`, `extract_stems()`, and `detect_tempo()` as the canonical replacement for `full`
  - Passing `full=True` (or `full=False`) continues to work but emits a `DeprecationWarning` directing users to `verbose`
  - Warning explicitly names the v1.0.0 (beta) removal target so users have a clear migration timeline
  - Passing both `full` and `verbose` together raises `TypeError` (ambiguous, almost certainly a bug)
  - Internal helper `_resolve_verbose_flag()` centralises the resolution logic so it cannot drift between wrappers
  - Docstrings updated to mark `verbose` as primary and `full` as deprecated
- **PR #273 by [@nanaoto](https://github.com/nanaoto)** - IDMT-SMT-Drums V2 benchmark runner with `mir_eval` scaffolding:
  - `benchmarks/run.py` entrypoint with dataset adapter dispatch, evaluation loop, CSV/JSON archive with git commit tracking
  - `drumscript/datasets/` package: `BenchmarkItem` dataclass and IDMT adapter (XML/SVL annotation parsing)
  - `benchmarks/README.md` documenting conventions, dataset setup, and planned dataset coverage
  - Unit tests for benchmark runner (`test_benchmarks_run.py`) and IDMT dataset adapter (`test_idmt_dataset.py`)
  - `mir_eval` added as a dev dependency
- New unit test file `tests/unit/test_deprecation_warnings.py` (13 tests)
- New unit test file `tests/unit/test_cli_args.py` (4 tests)
>
#### *Fixes*
- Commented-out dead code removed from `drumscript/__init__.py` and `drumscript/main.py`
- Flag inconsistency between `drumscript/main.py` and `drumscript/__init__.py` resolved: `argparse` in main block updated so the CLI flag is now `--full-song` (hyphenated, consistent with `--all-stems`). Auto-converts to `args.full_song` matching the Python API parameter name.
>
### **[0.1.5] - 25 May 2026**
>
#### *Fixes*
- Emergency fix: transcription outputs
- Updated docstrings to clarify expected input for transcription functions
>
### **[0.1.4] - 20 May 2026**
>
> **First PyPI publication**
>
**First release**
#### *Initial public alpha release to PyPI*
- End-to-end CLI pipeline: stem separation → onset detection → classification → score generation
- Drum classification (kick, snare, hi-hat open/closed, toms, crash, ride) using deterministic spectral analysis
- PDF score generation with custom notation rendering
- MIDI and JSON export
- XML export support
- Drumless and bassless backing track generation
- Stem separation (drums, bass, vocals, other) via Demucs htdemucs 4-stem model
- Tempo detection from onset pattern
- Custom time signature support (e.g. 3/4, 6/8)
- ffmpeg-free WAV output path (soundfile + numpy)
- Google Colab notebook support
>
<!--### Notes

- Alpha period: 01 June – 31 August 2026
- Beta target: v1.0.0
- TISMIR Educational Articles paper planned for beta release-->
>
---


<!--END-->