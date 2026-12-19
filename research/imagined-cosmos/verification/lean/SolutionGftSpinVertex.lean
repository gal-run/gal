import Mathlib.Analysis.Complex.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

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
  unfold projectedVertexNormSquared
  field_simp
  <;> ring

theorem laplacian_frequency_comparable (n d e : ℝ) (hn : 0 < n)
    (hd : n ≤ d) (he : n ≤ e) (hd' : d ≤ 4 * n) (he' : e ≤ 4 * n) :
    n ≤ oscillatorFrequency d e ∧ oscillatorFrequency d e ≤ 4 * n := by
  have hmean : 0 ≤ (d ^ 2 + e ^ 2) / 2 := by positivity
  have hnv : 0 ≤ n := hn.le
  have hdv : 0 ≤ d := hnv.trans hd
  have hev : 0 ≤ e := hnv.trans he
  have hroot : 0 ≤ oscillatorFrequency d e := Real.sqrt_nonneg _
  have hsquare : oscillatorFrequency d e ^ 2 = (d ^ 2 + e ^ 2) / 2 :=
    Real.sq_sqrt hmean
  have hdn := (sq_le_sq₀ hnv hdv).mpr hd
  have hen := (sq_le_sq₀ hnv hev).mpr he
  have hfour : 0 ≤ 4 * n := by positivity
  have hdn' := (sq_le_sq₀ hdv hfour).mpr hd'
  have hen' := (sq_le_sq₀ hev hfour).mpr he'
  exact ⟨(sq_le_sq₀ hnv hroot).mp (by linarith),
    (sq_le_sq₀ hroot hfour).mp (by linarith)⟩

theorem equal_pair_volume_moment_bound (d e : ℝ) (hd : 2 ≤ d) (he : 2 ≤ e) :
    firstVolumeMixingSquared d e *
        (firstVolumeMixingSquared d e + secondVolumeMixingSquared d e) ≤
      (21 / 5) * firstVolumeMixingSquared d e ^ 2 := by
  have hdsq : 4 ≤ d ^ 2 := by nlinarith [sq_nonneg (d - 2)]
  have hesq : 4 ≤ e ^ 2 := by nlinarith [sq_nonneg (e - 2)]
  have hproduct : (d ^ 2 - 4) * (e ^ 2 - 4) ≤ (d ^ 2 - 1) * (e ^ 2 - 1) :=
    mul_le_mul (by linarith) (by linarith) (by linarith) (by linarith)
  have hsecond : secondVolumeMixingSquared d e ≤ (16 / 5) * firstVolumeMixingSquared d e := by
    unfold secondVolumeMixingSquared firstVolumeMixingSquared
    linarith only [hproduct]
  have hfirst : 0 ≤ firstVolumeMixingSquared d e := by
    unfold firstVolumeMixingSquared
    exact div_nonneg (mul_nonneg (by linarith) (by linarith)) (by norm_num)
  calc
    _ ≤ firstVolumeMixingSquared d e *
        (firstVolumeMixingSquared d e + (16 / 5) * firstVolumeMixingSquared d e) :=
      mul_le_mul_of_nonneg_left (by linarith only [hsecond]) hfirst
    _ = _ := by ring

theorem two_moment_probability_bound (moment2 moment4 probability : ℝ) (hm : 0 < moment2)
    (hp : 0 ≤ probability) (hm4 : moment4 ≤ (21 / 5) * moment2 ^ 2)
    (htail : moment2 / 2 ≤ Real.sqrt (probability * moment4)) :
    5 / 84 ≤ probability := by
  have hproduct : 0 ≤ probability * moment4 := by
    by_contra! hn
    rw [Real.sqrt_eq_zero_of_nonpos hn.le] at htail
    linarith
  have hsqrt := (sq_le_sq₀ (by positivity : 0 ≤ moment2 / 2)
    (Real.sqrt_nonneg (probability * moment4))).mpr htail
  rw [Real.sq_sqrt hproduct] at hsqrt
  have hle := hsqrt.trans (mul_le_mul_of_nonneg_left hm4 hp)
  have hscaled : (5 / 84) * moment2 ^ 2 ≤ probability * moment2 ^ 2 := by
    linarith only [hle]
  exact le_of_mul_le_mul_right hscaled (by positivity)

theorem phase_increment_varies_with_spin_ratio (a b : ℝ) (ha : 0 < a) (hab : a < b) :
    a / Real.sqrt (1 + a ^ 2) < b / Real.sqrt (1 + b ^ 2) := by
  have hb : 0 < b := ha.trans hab
  have hqa : 0 < 1 + a ^ 2 := by positivity
  have hqb : 0 < 1 + b ^ 2 := by positivity
  have hsa : 0 < Real.sqrt (1 + a ^ 2) := Real.sqrt_pos.mpr hqa
  have hsb : 0 < Real.sqrt (1 + b ^ 2) := Real.sqrt_pos.mpr hqb
  have hsq := (sq_lt_sq₀ ha.le hb.le).mpr hab
  have hdiv : a ^ 2 / (1 + a ^ 2) < b ^ 2 / (1 + b ^ 2) := by
    apply (div_lt_div_iff₀ hqa hqb).mpr
    nlinarith only [hsq]
  apply (sq_lt_sq₀ (div_nonneg ha.le hsa.le) (div_nonneg hb.le hsb.le)).mp
  rw [div_pow, div_pow, Real.sq_sqrt hqa.le, Real.sq_sqrt hqb.le]
  exact hdiv

theorem adjacent_phase_gap_forces_mismatch (a b : ℂ) (delta : ℝ)
    (hgap : delta ≤ ‖a - b‖) :
    delta / 2 ≤ ‖a - 1‖ ∨ delta / 2 ≤ ‖b - 1‖ := by
  have htriangle : ‖a - b‖ ≤ ‖a - 1‖ + ‖b - 1‖ := by
    calc
      ‖a - b‖ = ‖(a - 1) + (1 - b)‖ := by
        rw [show a - b = (a - 1) + (1 - b) by ring]
      _ ≤ ‖a - 1‖ + ‖1 - b‖ := norm_add_le _ _
      _ = _ := by rw [norm_sub_rev (1 : ℂ) b]
  by_contra! h
  linarith only [hgap, htriangle, h.1, h.2]

theorem bare_mode_shell_lower_bound (n d e omega : ℝ) (hn : 0 < n)
    (hd : n ≤ d) (he : n ≤ e) (hw : 0 < omega) (hw' : omega ≤ 2 * n) :
    1 / (1024 * n) ≤ bareModeWeight d e omega := by
  have hdn := (sq_le_sq₀ hn.le (hn.le.trans hd)).mpr hd
  have hen := (sq_le_sq₀ hn.le (hn.le.trans he)).mpr he
  have hnum : n ^ 4 ≤ d ^ 2 * e ^ 2 := by
    simpa only [← pow_add] using
      (mul_le_mul hdn hen (sq_nonneg n) (sq_nonneg d))
  have hden : (2 * omega) ^ 5 ≤ 1024 * n ^ 5 := by
    calc
      _ ≤ (4 * n) ^ 5 := pow_le_pow_left₀ (by positivity) (by linarith) 5
      _ = _ := by ring
  unfold bareModeWeight
  calc
    _ = n ^ 4 / (1024 * n ^ 5) := by field_simp
    _ ≤ d ^ 2 * e ^ 2 / (1024 * n ^ 5) := by gcongr
    _ ≤ _ := div_le_div_of_nonneg_left (by positivity) (by positivity) hden

theorem dyson_mode_volume_shell_lower_bound (n d e omega localVolume mismatch c delta : ℝ)
    (hn : 0 < n) (hd : n ≤ d) (he : n ≤ e)
    (hw : 0 < omega) (hw' : omega ≤ 4 * n) (hc : 0 ≤ c) (hdelta : 0 ≤ delta)
    (hv : c * n ≤ localVolume) (hphase : delta ≤ mismatch) :
    c * delta ^ 2 / (13107200 * n ^ 2) ≤
      dysonVolumeWeight d e omega localVolume mismatch := by
  have hdn := (sq_le_sq₀ hn.le (hn.le.trans hd)).mpr hd
  have hen := (sq_le_sq₀ hn.le (hn.le.trans he)).mpr he
  have hphaseSq := (sq_le_sq₀ hdelta (hdelta.trans hphase)).mpr hphase
  have hnum : c * delta ^ 2 * n ^ 5 ≤ d ^ 2 * e ^ 2 * localVolume * mismatch ^ 2 := by
    calc
      _ = n ^ 2 * n ^ 2 * (c * n) * delta ^ 2 := by ring
      _ ≤ _ := by
        have hde := mul_le_mul hdn hen (sq_nonneg n) (sq_nonneg d)
        have hdev := mul_le_mul hde hv (by positivity) (by positivity)
        exact mul_le_mul hdev hphaseSq (sq_nonneg delta)
          (by exact mul_nonneg (by positivity) ((by positivity : 0 ≤ c * n).trans hv))
  have hden : 800 * omega ^ 7 ≤ 13107200 * n ^ 7 := by
    calc
      _ ≤ 800 * (4 * n) ^ 7 :=
        mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hw.le hw' 7) (by norm_num)
      _ = _ := by ring
  unfold dysonVolumeWeight
  calc
    _ = (c * delta ^ 2 * n ^ 5) / (13107200 * n ^ 7) := by field_simp
    _ ≤ (d ^ 2 * e ^ 2 * localVolume * mismatch ^ 2) / (13107200 * n ^ 7) := by gcongr
    _ ≤ _ := div_le_div_of_nonneg_left
      (hnum.trans' (by positivity)) (by positivity) hden

theorem shell_count_offsets_per_mode_decay
    {ι : Type*} (indices : Finset ι) (term : ι → ℝ) (n c fraction : ℝ)
    (hn : 0 < n) (hc : 0 ≤ c)
    (hcount : fraction * n ^ 2 ≤ (indices.card : ℝ))
    (hterm : ∀ i ∈ indices, c / n ^ 2 ≤ term i) :
    c * fraction ≤ ∑ i ∈ indices, term i := by
  have hscaled := mul_le_mul_of_nonneg_right hcount
      (show 0 ≤ c / n ^ 2 by positivity)
  calc
    _ = (fraction * n ^ 2) * (c / n ^ 2) := by field_simp
    _ ≤ (indices.card : ℝ) * (c / n ^ 2) := hscaled
    _ = ∑ _i ∈ indices, (c / n ^ 2) := by simp
    _ ≤ _ := Finset.sum_le_sum hterm

end ImaginedCosmos.Census.GftSpinVertex
