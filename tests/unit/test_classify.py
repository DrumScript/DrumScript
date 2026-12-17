"""
Unit tests for ``drumscript.drum_classifier.classify``.

What this file covers
---------------------
- ``classify_membranophone``: routes physics dict → drum skin labels.
- ``classify_idiophone``: routes physics dict → cymbal/hat labels.
- ``classify_event``: top-level wrapper combining the two.
- ``classify_rudiment_events``: single-beat/rudiment classification, tom
  distinction, noise-floor gating, lockout windows, and ADSR transient checks.

What this file does NOT cover
-----------------------------
- ``extract_features``: requires a real audio array; that's an integration
  test (it uses real librosa STFT/RMS, not pure dict logic).
- ``get_audio_slice``: trivial array slicing; could add later.

Testing strategy
----------------
These three functions are **pure dict transformations**: they take a
physics-feature dict and return a list of label strings. That means:

- No I/O, no audio loading, no librosa, no fixtures needed for the
  inputs themselves — we just construct the dicts directly.
- We can write *exhaustive* tests for each branch of the classification
  logic by crafting a physics dict that hits exactly that branch.
- Tests are extremely fast (microseconds each).

This is the kind of code that benefits most from unit tests, because
it's 100% deterministic and the exact thresholds (KICK_LFER_MIN, etc.)
are easy to make off-by-one mistakes on when you tweak constants.

CONSTANTS REFERENCED
--------------------
The classifier reads thresholds from
``drumscript.notation_generator.constants``. We import those values here
rather than hard-coding magic numbers, so if you tune a threshold the
test inputs adjust automatically.

KNOWN ISSUE — duplicated constants
----------------------------------
At time of writing, ``constants.py`` defines several thresholds **twice**
with different values:

  - ``SNARE_FREQ_MIN``: 130.0 (first), then 120.0 (second — wins)
  - ``SNARE_FREQ_MAX``: 400.0 (first), then 450.0 (second — wins)
  - ``SNARE_HFER_MIN``: 0.20 (first), then 0.15 (second — wins)
  - ``TOM_MIN_DECAY``: 0.30 (first), then 0.28 (second — wins)
  - ``TOM_FREQ_LOW_MAX``: 95.0 (first), then 92.0 (second — wins)

Python's last-write-wins behaviour means only the second values take
effect. This is almost certainly unintended — when you tune thresholds
you'd expect the *first* (annotated) one to be authoritative.

**Recommended fix**: pick one set, delete the other, and keep tests
passing against the surviving values. These tests will self-adjust
because they import the constants by name (whichever value is live).
"""

from __future__ import annotations

from unittest.mock import patch

import numpy as np
import pytest

from drumscript.drum_classifier.classify import (
    classify_event,
    classify_idiophone,
    classify_membranophone,
    classify_rudiment_events,
)
from drumscript.notation_generator.constants import (
    HAT_CLOSED_MAX_DECAY,
    HAT_OPEN_MAX_DECAY,
    IDIOPHONE_MIN_HFER_5K,
    KICK_FREQ_MAX,
    KICK_LFER_MIN,
    SNARE_FREQ_MAX,
    SNARE_FREQ_MIN,
    SNARE_HFER_MIN,
    TOM_FREQ_LOW_MAX,
    TOM_FREQ_MID_MAX,
    TOM_MIN_DECAY,
)


def _make_physics(
    peak_freq=200.0,
    centroid=2000.0,
    decay=0.1,
    lfer=0.0,
    hfer=0.0,
    hfer_5k=0.0,
):
    """
    Build a physics dict with sensible defaults.

    Defaults are chosen to NOT trigger any classifier rule by themselves.
    Each test then overrides only the fields relevant to the rule it's
    exercising. This keeps individual tests focused and readable.
    """
    return {
        "peak_freq": peak_freq,
        "centroid": centroid,
        "decay": decay,
        "lfer": lfer,
        "hfer": hfer,
        "hfer_5k": hfer_5k,
    }


# =============================================================================
# classify_membranophone
# =============================================================================


class TestClassifyMembranophone:
    """
    Tests for the skin-drum (kick / snare / tom) classifier.

    Every test constructs a physics dict that's deliberately set just past
    the relevant threshold, asserting exactly which label(s) come out.
    """

    # ---------------- KICK ----------------

    def test_classifies_kick_with_low_freq_and_high_lfer(self):
        """A textbook kick: low fundamental, dominant low-frequency energy."""
        p = _make_physics(
            peak_freq=80.0,  # safely inside KICK_FREQ range
            lfer=KICK_LFER_MIN + 0.05,  # comfortably above threshold
            hfer=0.05,  # not enough to trigger snare
            decay=0.1,  # short — not a tom
        )
        result = classify_membranophone(p)
        assert "kick" in result

    def test_kick_below_lfer_threshold_not_classified(self):
        """
        If LFER is below KICK_LFER_MIN, the kick rule should NOT fire,
        even with a kick-range peak frequency.
        """
        p = _make_physics(
            peak_freq=80.0,
            lfer=KICK_LFER_MIN - 0.05,  # JUST below
            hfer=0.05,
            decay=0.1,
        )
        result = classify_membranophone(p)
        assert "kick" not in result

    def test_kick_outside_freq_range_not_classified(self):
        """A frequency above KICK_FREQ_MAX shouldn't be classed as a kick."""
        p = _make_physics(
            peak_freq=KICK_FREQ_MAX + 50,  # too high for kick
            lfer=KICK_LFER_MIN + 0.1,
            hfer=0.05,
            decay=0.1,
        )
        result = classify_membranophone(p)
        assert "kick" not in result

    # ---------------- SNARE ----------------

    def test_classifies_snare_with_wires_and_freq(self):
        """A snare: mid-frequency peak with high-frequency wire energy."""
        p = _make_physics(
            peak_freq=(SNARE_FREQ_MIN + SNARE_FREQ_MAX) / 2,  # mid-range
            hfer=SNARE_HFER_MIN + 0.1,
            lfer=0.05,  # not enough for kick
        )
        result = classify_membranophone(p)
        assert "snare" in result

    def test_snare_without_wire_energy_not_classified(self):
        """Snare-frequency peak but no wire (low HFER) → not a snare."""
        p = _make_physics(
            peak_freq=200.0,
            hfer=SNARE_HFER_MIN - 0.05,  # below wire threshold
        )
        result = classify_membranophone(p)
        assert "snare" not in result

    def test_snare_with_extreme_hfer_not_classified(self):
        """
        HFER >= 0.85 means the sound is essentially all high-frequency hiss
        (i.e. a cymbal), not a snare. The implementation has an explicit
        upper bound: ``has_snare_wire = SNARE_HFER_MIN <= hfer < 0.85``.
        """
        p = _make_physics(
            peak_freq=200.0,
            hfer=0.90,  # above the 0.85 cap
        )
        result = classify_membranophone(p)
        assert "snare" not in result

    # ---------------- TOMS ----------------

    def test_classifies_low_tom(self):
        """Low-pitched, pure (low HFER), resonant (long decay) → low_tom."""
        p = _make_physics(
            peak_freq=TOM_FREQ_LOW_MAX - 5,  # below low-tom max
            hfer=SNARE_HFER_MIN - 0.05,  # pure, no wire
            decay=TOM_MIN_DECAY + 0.05,  # resonant
            lfer=0.0,  # not enough to trigger kick
        )
        result = classify_membranophone(p)
        assert "low_tom" in result

    def test_classifies_mid_tom(self):
        """Mid-range pitch with same purity/resonance → mid_tom."""
        p = _make_physics(
            peak_freq=(TOM_FREQ_LOW_MAX + TOM_FREQ_MID_MAX) / 2,
            hfer=SNARE_HFER_MIN - 0.05,
            decay=TOM_MIN_DECAY + 0.05,
        )
        result = classify_membranophone(p)
        assert "mid_tom" in result

    def test_classifies_high_tom(self):
        """Higher pitch, still pure and resonant → high_tom."""
        p = _make_physics(
            peak_freq=TOM_FREQ_MID_MAX + 50,  # above mid-tom max
            hfer=SNARE_HFER_MIN - 0.05,
            decay=TOM_MIN_DECAY + 0.05,
        )
        result = classify_membranophone(p)
        assert "high_tom" in result

    def test_kick_takes_precedence_over_low_tom(self):
        """
        When both kick and low_tom rules would fire on the same input,
        kick wins. This is encoded in the implementation:
        ``if 'kick' not in detected_instruments: append('low_tom')``.
        """
        p = _make_physics(
            peak_freq=80.0,  # in kick range AND below TOM_FREQ_LOW_MAX
            lfer=KICK_LFER_MIN + 0.1,
            hfer=SNARE_HFER_MIN - 0.05,  # pure
            decay=0.1,  # too short to be a "pure tom" — kick rule fires
        )
        result = classify_membranophone(p)
        assert "kick" in result
        assert "low_tom" not in result


# =============================================================================
# classify_idiophone
# =============================================================================


class TestClassifyIdiophone:
    """Tests for the cymbal/hat classifier."""

    def test_no_metal_when_hfer_5k_low(self):
        """If high-frequency (5kHz+) energy is below threshold → no metals."""
        p = _make_physics(hfer_5k=IDIOPHONE_MIN_HFER_5K - 0.05)
        result = classify_idiophone(p)
        assert result == []

    def test_classifies_closed_hat(self):
        """High HFER_5k + short decay → closed hi-hat."""
        p = _make_physics(
            hfer_5k=IDIOPHONE_MIN_HFER_5K + 0.1,
            decay=HAT_CLOSED_MAX_DECAY - 0.05,  # short decay
        )
        result = classify_idiophone(p)
        assert "hi_hat_closed" in result

    def test_classifies_open_hat(self):
        """High HFER_5k + medium decay → open hi-hat."""
        p = _make_physics(
            hfer_5k=IDIOPHONE_MIN_HFER_5K + 0.1,
            decay=(HAT_CLOSED_MAX_DECAY + HAT_OPEN_MAX_DECAY) / 2,
        )
        result = classify_idiophone(p)
        assert "hi_hat_open" in result

    def test_classifies_crash_with_high_centroid(self):
        """Long decay + bright (high centroid) → crash cymbal."""
        p = _make_physics(
            hfer_5k=IDIOPHONE_MIN_HFER_5K + 0.1,
            decay=HAT_OPEN_MAX_DECAY + 0.5,  # long decay → metal cymbal
            centroid=6000,  # > 5500 threshold for crash
        )
        result = classify_idiophone(p)
        assert "crash" in result

    def test_classifies_ride_with_lower_centroid(self):
        """Long decay + darker (low centroid) → ride cymbal."""
        p = _make_physics(
            hfer_5k=IDIOPHONE_MIN_HFER_5K + 0.1,
            decay=HAT_OPEN_MAX_DECAY + 0.5,
            centroid=4000,  # below 5500 threshold
        )
        result = classify_idiophone(p)
        assert "ride" in result

    @pytest.mark.parametrize(
        "centroid,expected",
        [
            (3000, "ride"),
            (5000, "ride"),
            (5499, "ride"),  # just below threshold
            (5501, "crash"),  # just above threshold
            (7000, "crash"),
        ],
    )
    def test_ride_vs_crash_centroid_threshold(self, centroid, expected):
        """
        The ride/crash split happens at centroid > 5500 Hz.

        Parametrised to verify behaviour right at the threshold — these
        boundary cases are where off-by-one (or off-by-Hz) bugs hide.
        """
        p = _make_physics(
            hfer_5k=IDIOPHONE_MIN_HFER_5K + 0.1,
            decay=HAT_OPEN_MAX_DECAY + 0.5,
            centroid=centroid,
        )
        result = classify_idiophone(p)
        assert expected in result


# =============================================================================
# classify_event (top-level wrapper)
# =============================================================================


class TestClassifyEvent:
    """Tests for the top-level ``classify_event`` orchestrator."""

    def test_unknown_when_no_rule_fires(self):
        """
        If neither classify_membranophone nor classify_idiophone produces
        anything, the result must be ``["unknown"]`` — never an empty list.
        Downstream code relies on always having at least one label.
        """
        # All zeros / mid values — nothing matches any rule
        p = _make_physics()
        result = classify_event(p)
        assert result == ["unknown"]

    def test_kick_input_returns_kick_label(self):
        """End-to-end smoke test for a kick input."""
        p = _make_physics(
            peak_freq=80.0,
            lfer=KICK_LFER_MIN + 0.1,
            hfer=0.05,
            decay=0.1,
        )
        result = classify_event(p)
        assert "kick" in result
        assert "unknown" not in result  # Don't fall back if a rule fired

    def test_combines_both_classifiers(self):
        """
        Inputs that look like both a snare AND a closed hat (e.g. a cross-
        stick on a snare with cymbal bleed) should return both labels.

        This verifies the wrapper is calling both sub-classifiers, not
        short-circuiting after the first match.
        """
        p = _make_physics(
            peak_freq=200.0,  # snare-frequency peak
            hfer=SNARE_HFER_MIN + 0.1,  # snare wires
            hfer_5k=IDIOPHONE_MIN_HFER_5K + 0.1,  # high freq energy
            decay=HAT_CLOSED_MAX_DECAY - 0.05,  # short decay → closed hat
        )
        result = classify_event(p)
        # We expect both labels; order is not guaranteed by the spec.
        assert "snare" in result
        assert "hi_hat_closed" in result

    def test_returns_list(self):
        """Output must always be a list, never None or a single string."""
        p = _make_physics()
        result = classify_event(p)
        assert isinstance(result, list)


# =============================================================================
# classify_rudiment_events (Issue #249)
# =============================================================================


def _make_rudiment_audio(
    hit_specs: list[tuple[float, float] | tuple[float, float, float]],
    sr: int = 44100,
    duration_s: float = 2.0,
) -> np.ndarray:
    """
    Build a deterministic waveform with short bursts at each onset timestamp.

    Each entry in ``hit_specs`` is ``(onset_sec, post_amp)`` or
    ``(onset_sec, post_amp, pre_amp)``. The post-onset burst spans 10 ms so
    consecutive hits spaced >= 50 ms apart do not bleed into one another's
    30 ms pre-onset ADSR window.
    """
    audio = np.zeros(int(sr * duration_s), dtype=np.float32)
    burst_len = int(0.010 * sr)
    pre_len = int(0.015 * sr)

    for spec in hit_specs:
        onset_sec = spec[0]
        post_amp = spec[1]
        pre_amp = spec[2] if len(spec) > 2 else 0.0

        onset_idx = int(onset_sec * sr)
        if pre_amp > 0.0:
            pre_start = max(0, onset_idx - pre_len)
            audio[pre_start:onset_idx] = pre_amp
        post_end = min(len(audio), onset_idx + burst_len)
        audio[onset_idx:post_end] = post_amp

    return audio


class TestClassifyRudimentEventsToms:
    """Unit tests for tom, snare, and kick classification in ``classify_rudiment_events``."""

    def test_high_tom_with_short_decay_classifies_correctly(self):
        """Short-decay high tom (e.g. 129.2 Hz, 0.255 s decay) must classify as high_tom (#249)."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=129.2,
            decay=0.255,
            lfer=0.10,
            hfer=0.10,
            hfer_5k=0.05,
            centroid=650.0,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == ["high_tom"]
        assert events[0]["time_sec"] == pytest.approx(0.1)

    def test_mid_tom_classifies_within_mid_band(self):
        """Pure skin hit between TOM_FREQ_LOW_MAX and TOM_FREQ_MID_MAX → mid_tom."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=(TOM_FREQ_LOW_MAX + TOM_FREQ_MID_MAX) / 2,
            decay=0.35,
            hfer=0.10,
            hfer_5k=0.05,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == ["mid_tom"]

    def test_low_tom_classifies_from_low_pitch(self):
        """Low-pitched tom below TOM_FREQ_LOW_MAX → low_tom."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=TOM_FREQ_LOW_MAX - 5.0,
            decay=0.45,
            lfer=0.20,
            hfer=0.08,
            hfer_5k=0.03,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == ["low_tom"]

    def test_low_tom_classifies_from_long_decay_even_above_low_freq_max(self):
        """A ~110 Hz floor tom with long ring (decay > 0.75 s) still classifies as low_tom."""
        # Arrange: 110 Hz sits in the mid-tom band, so only decay > 0.75 routes it to low_tom
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=110.0,
            decay=0.80,
            lfer=0.20,
            hfer=0.08,
            hfer_5k=0.03,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == ["low_tom"]

    def test_muffled_low_tom_without_beater_click_not_misclassified_as_kick(self):
        """Low-freq, high-LFER hit lacking beater click (centroid <= 1000 Hz) → low_tom, not kick."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=85.0,
            lfer=0.50,
            decay=0.35,
            centroid=500.0,  # below 1000 Hz beater-click check
            hfer=0.08,
            hfer_5k=0.02,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == ["low_tom"]

    def test_long_decay_low_hit_with_click_not_misclassified_as_kick(self):
        """Low-freq, high-LFER hit with centroid > 1000 Hz but decay >= 0.40 s → low_tom, not kick."""
        # Arrange: ringing floor tom overtone with bright stick attack, too sustained for a kick
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=85.0,
            lfer=0.50,
            decay=0.45,  # >= 0.40 s fails kick decay guard
            centroid=1200.0,
            hfer=0.08,
            hfer_5k=0.02,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == ["low_tom"]


class TestClassifyRudimentEventsInstruments:
    """Unit tests for kick, snare, hi-hat, and cymbal rules in ``classify_rudiment_events``."""

    def test_classifies_punchy_kick_with_beater_click(self):
        """Low fundamental, high LFER, short decay (< 0.40 s), and click centroid > 1000 Hz → kick."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=80.0,
            lfer=0.50,
            decay=0.20,
            centroid=1400.0,
            hfer=0.10,
            hfer_5k=0.05,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == ["kick"]

    @pytest.mark.parametrize(
        "hfer,expected",
        [
            (0.21, "high_tom"),  # punchy tom just below 0.22 snare wire boundary
            (0.23, "snare"),  # snare wires just above 0.22 boundary
        ],
    )
    def test_snare_vs_tom_hfer_boundary(self, hfer, expected):
        """Skin hits split at hfer > 0.22: below stays a tom, above is snare."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=180.0,
            hfer=hfer,
            hfer_5k=0.10,
            decay=0.20,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == [expected]

    @pytest.mark.parametrize(
        "hfer_5k,expected",
        [
            (0.19, "high_tom"),  # just below 0.20 metal gate → stays in skin branch
            (0.21, "hi_hat_closed"),  # just above 0.20 metal gate → enters metal branch
        ],
    )
    def test_metal_vs_skin_hfer_5k_boundary(self, hfer_5k, expected):
        """Hits split into skin vs. metal at hfer_5k > 0.20."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            peak_freq=180.0,
            hfer=0.10,
            hfer_5k=hfer_5k,
            decay=HAT_CLOSED_MAX_DECAY - 0.05,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == [expected]

    @pytest.mark.parametrize(
        "decay,centroid,expected",
        [
            # classify_rudiment_events currently splits closed/open hat at HAT_CLOSED_MAX_DECAY
            # and open hat/cymbal at 0.50 s (hardcoded in classify.py rather than HAT_OPEN_MAX_DECAY).
            (HAT_CLOSED_MAX_DECAY - 0.01, 4000.0, "hi_hat_closed"),
            (HAT_CLOSED_MAX_DECAY + 0.01, 4000.0, "hi_hat_open"),
            (0.49, 4000.0, "hi_hat_open"),
            (0.51, 4500.0, "ride"),
            (0.80, 6500.0, "crash"),
        ],
    )
    def test_classifies_metal_instruments_by_decay_and_centroid(self, decay, centroid, expected):
        """Metal hits (hfer_5k > 0.20) split at decay boundaries and ride/crash centroid."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0)], sr=sr)
        features = _make_physics(
            hfer_5k=0.35,
            decay=decay,
            centroid=centroid,
        )

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=features):
            events = classify_rudiment_events(audio, sr, [0.1])

        # Assert
        assert len(events) == 1
        assert events[0]["instruments"] == [expected]


class TestClassifyRudimentEventsGating:
    """Unit tests for noise-floor, lockout, ADSR transient, and volume gates."""

    def test_empty_inputs_return_empty_list(self):
        """No onsets or empty audio returns an empty list."""
        sr = 44100
        assert classify_rudiment_events(np.zeros(sr, dtype=np.float32), sr, []) == []
        assert classify_rudiment_events(np.array([], dtype=np.float32), sr, [0.1]) == []

    def test_noise_floor_gate_drops_hits_below_10_percent(self):
        """Hits quieter than 10% of global_max are discarded before feature extraction."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0), (0.5, 0.05)], sr=sr)
        snare = _make_physics(peak_freq=180.0, hfer=0.35, hfer_5k=0.10)

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=snare) as mock_extract:
            events = classify_rudiment_events(audio, sr, [0.1, 0.5])

        # Assert
        assert len(events) == 1
        assert events[0]["time_sec"] == pytest.approx(0.1)
        mock_extract.assert_called_once()

    def test_skin_volume_gate_keeps_20_percent_ghost_note_and_drops_12_percent_bleed(self):
        """After a snare hit, a 12% hit (above 10% noise floor, below 15% gate) drops; 20% ghost passes."""
        # Arrange: 0.12 passes the 10% noise floor gate (mock_extract sees it) but fails > 15% volume gate
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0), (0.3, 0.12), (0.6, 0.20)], sr=sr)
        snare = _make_physics(peak_freq=180.0, hfer=0.35, hfer_5k=0.10)

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=snare):
            events = classify_rudiment_events(audio, sr, [0.1, 0.3, 0.6])

        # Assert
        assert [ev["time_sec"] for ev in events] == pytest.approx([0.1, 0.6])

    def test_adsr_transient_check_rejects_sustaining_resonance(self):
        """A second onset without a +25% jump from pre-onset to post-onset is rejected."""
        # Arrange: pre-onset amplitude 0.50, post-onset 0.55 (+10%, below +25% threshold)
        sr = 44100
        audio = _make_rudiment_audio([(0.1, 1.0), (0.5, 0.55, 0.50)], sr=sr)
        snare = _make_physics(peak_freq=180.0, hfer=0.35, hfer_5k=0.10)

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=snare):
            events = classify_rudiment_events(audio, sr, [0.1, 0.5])

        # Assert
        assert [ev["time_sec"] for ev in events] == pytest.approx([0.1])

    @pytest.mark.parametrize(
        "second_onset,should_keep",
        [
            (0.26, False),  # +0.16 s < 0.18 s tom lockout → dropped
            (0.30, True),  # +0.20 s > 0.18 s tom lockout → kept
        ],
    )
    def test_tom_lockout_boundary_at_180ms(self, second_onset, should_keep):
        """Hits just inside the 0.18 s tom lockout drop (wobble), just outside pass."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.10, 1.0), (second_onset, 0.80)], sr=sr)
        high_tom = _make_physics(peak_freq=135.0, decay=0.25, hfer=0.10, hfer_5k=0.05)

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=high_tom):
            events = classify_rudiment_events(audio, sr, [0.10, second_onset])

        # Assert
        expected = [0.10, second_onset] if should_keep else [0.10]
        assert [ev["time_sec"] for ev in events] == pytest.approx(expected)

    @pytest.mark.parametrize(
        "second_onset,should_keep",
        [
            (0.23, False),  # +0.13 s < 0.15 s metal lockout → dropped
            (0.27, True),  # +0.17 s > 0.15 s metal lockout → kept
        ],
    )
    def test_metal_lockout_boundary_at_150ms(self, second_onset, should_keep):
        """Hits just inside the 0.15 s metal lockout drop, just outside pass."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.10, 1.0), (second_onset, 0.80)], sr=sr)
        crash = _make_physics(hfer_5k=0.40, decay=0.80, centroid=6500.0)

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=crash):
            events = classify_rudiment_events(audio, sr, [0.10, second_onset])

        # Assert
        expected = [0.10, second_onset] if should_keep else [0.10]
        assert [ev["time_sec"] for ev in events] == pytest.approx(expected)

    @pytest.mark.parametrize(
        "second_onset,should_keep",
        [
            (0.17, False),  # +0.07 s < 0.09 s skin lockout → dropped
            (0.20, True),  # +0.10 s > 0.09 s skin lockout → 150 BPM 16th note kept
        ],
    )
    def test_skin_lockout_allows_16th_notes_at_100ms(self, second_onset, should_keep):
        """Fast 16th notes (+0.10 s) after a snare/kick pass the 0.09 s lockout; +0.07 s drops."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.10, 1.0), (second_onset, 0.80)], sr=sr)
        snare = _make_physics(peak_freq=180.0, hfer=0.35, hfer_5k=0.10)

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=snare):
            events = classify_rudiment_events(audio, sr, [0.10, second_onset])

        # Assert
        expected = [0.10, second_onset] if should_keep else [0.10]
        assert [ev["time_sec"] for ev in events] == pytest.approx(expected)

    def test_metal_volume_gate_requires_40_percent_after_cymbal(self):
        """After a metal hit, shimmer at 25% of global_max is rejected (gate is 40%)."""
        # Arrange
        sr = 44100
        audio = _make_rudiment_audio([(0.10, 1.0), (0.40, 0.25), (0.70, 0.50)], sr=sr)
        crash = _make_physics(hfer_5k=0.40, decay=0.80, centroid=6500.0)

        # Act
        with patch("drumscript.drum_classifier.classify.extract_features", return_value=crash):
            events = classify_rudiment_events(audio, sr, [0.10, 0.40, 0.70])

        # Assert
        assert [ev["time_sec"] for ev in events] == pytest.approx([0.10, 0.70])
