import Mathlib.Analysis.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
open scoped BigOperators

namespace ImaginedCosmos.Census.GftSpinVertex

noncomputable def projectedVertexNormSquared (d e : ℝ) : ℝ :=
  d ^ 5 * e ^ 5 / (d ^ 3 * e ^ 3)

noncomputable def oscillatorFrequency (d e : ℝ) : ℝ :=
  Real.sqrt ((d ^ 2 + e ^ 2) / 2)

noncomputable def firstVolumeMixingSquared (d e : ℝ) : ℝ :=
  (d ^ 2 - 1) * (e ^ 2 - 1) / 48

noncomputable def secondVolumeMixingSquared (d e : ℝ) : ℝ :=
  (d ^ 2 - 4) * (e ^ 2 - 4) / 15

noncomputable def bareModeWeight (d e omega : ℝ) : ℝ :=
  d ^ 2 * e ^ 2 / (2 * omega) ^ 5

noncomputable def dysonVolumeWeight (d e omega localVolume phaseMismatch : ℝ) : ℝ :=
  d ^ 2 * e ^ 2 * localVolume * phaseMismatch ^ 2 / (800 * omega ^ 7)

theorem projected_vertex_magnetic_sum (d e : ℝ) (hd : d ≠ 0) (he : e ≠ 0) :
    projectedVertexNormSquared d e = d ^ 2 * e ^ 2 := by
  sorry

theorem laplacian_frequency_comparable (n d e : ℝ) (hn : 0 < n)
    (hd : n ≤ d) (he : n ≤ e) (hd' : d ≤ 4 * n) (he' : e ≤ 4 * n) :
    n ≤ oscillatorFrequency d e ∧ oscillatorFrequency d e ≤ 4 * n := by
  sorry

theorem equal_pair_volume_moment_bound (d e : ℝ) (hd : 2 ≤ d) (he : 2 ≤ e) :
    firstVolumeMixingSquared d e *
        (firstVolumeMixingSquared d e + secondVolumeMixingSquared d e) ≤
      (21 / 5) * firstVolumeMixingSquared d e ^ 2 := by
  sorry

theorem two_moment_probability_bound (moment2 moment4 probability : ℝ) (hm : 0 < moment2)
    (hp : 0 ≤ probability) (hm4 : moment4 ≤ (21 / 5) * moment2 ^ 2)
    (htail : moment2 / 2 ≤ Real.sqrt (probability * moment4)) :
    5 / 84 ≤ probability := by
  sorry

theorem phase_increment_varies_with_spin_ratio (a b : ℝ) (ha : 0 < a) (hab : a < b) :
    a / Real.sqrt (1 + a ^ 2) < b / Real.sqrt (1 + b ^ 2) := by
  sorry

theorem adjacent_phase_gap_forces_mismatch (a b : ℂ) (delta : ℝ)
    (hgap : delta ≤ ‖a - b‖) :
    delta / 2 ≤ ‖a - 1‖ ∨ delta / 2 ≤ ‖b - 1‖ := by
  sorry

theorem bare_mode_shell_lower_bound (n d e omega : ℝ) (hn : 0 < n)
    (hd : n ≤ d) (he : n ≤ e) (hw : 0 < omega) (hw' : omega ≤ 2 * n) :
    1 / (1024 * n) ≤ bareModeWeight d e omega := by
  sorry

theorem dyson_mode_volume_shell_lower_bound (n d e omega localVolume mismatch c delta : ℝ)
    (hn : 0 < n) (hd : n ≤ d) (he : n ≤ e)
    (hw : 0 < omega) (hw' : omega ≤ 4 * n) (hc : 0 ≤ c) (hdelta : 0 ≤ delta)
    (hv : c * n ≤ localVolume) (hphase : delta ≤ mismatch) :
    c * delta ^ 2 / (13107200 * n ^ 2) ≤
      dysonVolumeWeight d e omega localVolume mismatch := by
  sorry

theorem shell_count_offsets_per_mode_decay
    {ι : Type*} (indices : Finset ι) (term : ι → ℝ) (n c fraction : ℝ)
    (hn : 0 < n) (hc : 0 ≤ c)
    (hcount : fraction * n ^ 2 ≤ (indices.card : ℝ))
    (hterm : ∀ i ∈ indices, c / n ^ 2 ≤ term i) :
    c * fraction ≤ ∑ i ∈ indices, term i := by
  sorry

end ImaginedCosmos.Census.GftSpinVertex
