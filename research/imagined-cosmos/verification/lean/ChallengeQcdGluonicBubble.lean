import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Analysis.SpecialFunctions.Integrability.Basic
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
namespace ImaginedCosmos.Census.GluonicBubble

open Set MeasureTheory intervalIntegral

noncomputable def shellEnergy (ε x : ℝ) : ℝ := 1-(1-ε)*x^3

noncomputable def orbitalWeight (ε x : ℝ) : ℝ :=
  if ε=0 then 1 else shellEnergy ε x / Real.sqrt ((shellEnergy ε x)^2-ε^2)

noncomputable def orbitalMoment (j : ℕ) (ε : ℝ) : ℝ :=
  ∫ x in (0:ℝ)..1, x^j*orbitalWeight ε x

noncomputable def bubbleRate (M R ε : ℝ) : ℝ :=
  3*M*(1-ε)*orbitalMoment 4 ε/(2*R^2*orbitalMoment 0 ε)

noncomputable def bubbleLambda (M R ε : ℝ) : ℝ := 3*(bubbleRate M R ε)^2

noncomputable def orbitalExposure (ε x : ℝ) : ℝ :=
  ∫ t in x..1, orbitalWeight ε t

noncomputable def weakFieldKick (M R ε x : ℝ) : ℝ :=
  4*M*(1-ε)*x*orbitalExposure ε x/R

noncomputable def bubbleRateFromKick (M R ε : ℝ) : ℝ :=
  ((∫ x in (0:ℝ)..1, x^2*weakFieldKick M R ε x)/(∫ x in (0:ℝ)..1, x^2))/
    (2*R*orbitalMoment 0 ε)

theorem shell_energy_bounds (ε x : ℝ) (hε : 0≤ε) (hε' : ε<1) (hx : x∈Ico (0:ℝ) 1) :
    ε<shellEnergy ε x ∧ shellEnergy ε x≤1 := by
  sorry

theorem orbital_weight_at_least_one (ε x : ℝ)
    (hε : 0≤ε) (hε' : ε<1) (hx : x∈Ico (0:ℝ) 1) :
    1≤orbitalWeight ε x := by
  sorry

theorem orbital_weight_monotone (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    MonotoneOn (orbitalWeight ε) (Ico (0:ℝ) 1) := by
  sorry

theorem orbital_weight_endpoint_envelope (ε x : ℝ) (hε : 0<ε) (hε' : ε<1)
    (hx : x∈Ico (0:ℝ) 1) :
    orbitalWeight ε x≤(Real.sqrt (2*ε*(1-ε)))⁻¹*(1-x)^(-(1/2):ℝ) := by
  sorry

theorem orbital_weight_interval_integrable (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    IntervalIntegrable (orbitalWeight ε) volume 0 1 := by
  sorry

theorem all_orbital_moments_interval_integrable (j : ℕ) (ε : ℝ)
    (hε : 0≤ε) (hε' : ε<1) :
    IntervalIntegrable (fun x => x^j*orbitalWeight ε x) volume 0 1 := by
  sorry

theorem volume_weighted_interior_exposure (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    (∫ x in (0:ℝ)..1, x^3*orbitalExposure ε x)=orbitalMoment 4 ε/4 := by
  sorry

theorem null_shell_exact_moments :
    orbitalMoment 0 0=1 ∧ orbitalMoment 4 0=1/5 := by
  sorry

theorem moment_zero_at_least_one (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    1≤orbitalMoment 0 ε := by
  sorry

theorem bubble_rate_from_volume_weighted_kick (M R ε : ℝ)
    (hR : 0<R) (hε : 0≤ε) (hε' : ε<1) :
    bubbleRateFromKick M R ε=bubbleRate M R ε := by
  sorry

theorem weighted_fourth_moment_bounds (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    1/5≤orbitalMoment 4 ε/orbitalMoment 0 ε ∧
      orbitalMoment 4 ε/orbitalMoment 0 ε≤1 := by
  sorry

theorem orbital_second_moment_exact (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    orbitalMoment 2 ε=Real.sqrt (1-ε^2)/(3*(1-ε)) := by
  sorry

theorem fourth_moment_controlled_by_second (ε : ℝ) (hε : 0≤ε) (hε' : ε<1) :
    orbitalMoment 4 ε≤1/5+orbitalMoment 2 ε-1/3 := by
  sorry

theorem null_shell_rate (M R : ℝ) :
    bubbleRate M R 0=3*M/(10*R^2) := by
  sorry

theorem bubble_finite_mass_rate_lower_bound (M R ε : ℝ)
    (hM : 0<M) (hR : 0<R) (hε : 0≤ε) (hε' : ε<1) :
    (1-ε)*bubbleRate M R 0≤bubbleRate M R ε := by
  sorry

theorem bubble_finite_mass_rate_upper_bound (M R ε : ℝ)
    (hM : 0<M) (hR : 0<R) (hε : 0≤ε) (hε' : ε<1) :
    bubbleRate M R ε≤
      (1+2*ε/3+5*(Real.sqrt (1-ε^2)-1)/3)*bubbleRate M R 0 := by
  sorry

theorem lambda_exact_radius_scaling (M R ε q : ℝ) (hq : 0<q) :
    bubbleLambda M (q*R) ε=bubbleLambda M R ε/q^4 := by
  sorry

theorem bubble_radius_selects_unique_positive_lambda (M ε target : ℝ)
    (hM : 0<M) (hε : 0≤ε) (hε' : ε<1) (hTarget : 0<target) :
    ∃! R : ℝ, 0<R ∧ bubbleLambda M R ε=target := by
  sorry

end ImaginedCosmos.Census.GluonicBubble
