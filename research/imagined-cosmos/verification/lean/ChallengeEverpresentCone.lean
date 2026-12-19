import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.Real.Sqrt
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Probability.StrongLaw

namespace ImaginedCosmos.Census.EverpresentCone

open Filter Set MeasureTheory
open scoped Topology BigOperators

noncomputable def physicalRadius (a : ℝ → ℝ) (s t : ℝ) : ℝ :=
  a s * ∫ u in s..t, (a u)⁻¹

noncomputable def coneVolume (a : ℝ → ℝ) (t0 t : ℝ) : ℝ :=
  (4*Real.pi/3) * ∫ s in t0..t, (physicalRadius a s t)^3

noncomputable def deSitterScale (h t : ℝ) : ℝ := Real.exp (h*t)

theorem de_sitter_slice_radius (h s t : ℝ) (hh : 0<h) :
    physicalRadius (deSitterScale h) s t=(1-Real.exp (-h*(t-s)))/h := by
  sorry

theorem de_sitter_cone_volume (h t : ℝ) (hh : 0<h) :
    coneVolume (deSitterScale h) 0 t = (4*Real.pi/(3*h^3)) *
      (t-(3/h)*(1-Real.exp (-h*t))+(3/(2*h))*(1-Real.exp (-(2*h)*t))-
        (1/(3*h))*(1-Real.exp (-(3*h)*t))) := by
  sorry

theorem scale_ratio_bound_of_hubble_upper (a : ℝ → ℝ) (T M : ℝ)
    (hPos : ∀ t, 0<a t) (hDiff : ∀ t≥T, DifferentiableAt ℝ a t)
    (hH : ∀ t≥T, deriv a t/a t≤M) :
    ∀ s≥T, ∀ u≥s, a u≤a s*Real.exp (M*(u-s)) := by
  sorry

theorem cone_volume_lower_bound (a : ℝ → ℝ) (t0 T M t : ℝ)
    (hCont : Continuous a) (hPos : ∀ u, 0<a u) (hT : t0≤T) (hM : 0<M)
    (hExp : ∀ s≥T, ∀ u≥s, a u≤a s*Real.exp (M*(u-s))) (ht : T+1≤t) :
    (4*Real.pi/3)*(Real.exp (-M))^3*(t-1-T)≤coneVolume a t0 t := by
  sorry

theorem asymptotic_hubble_implies_unbounded_cone (a : ℝ → ℝ) (t0 T h : ℝ)
    (hCont : Continuous a) (hPos : ∀ u, 0<a u) (hT : t0≤T) (hh : 0<h)
    (hDiff : ∀ u≥T, DifferentiableAt ℝ a u)
    (hHubble : Tendsto (fun u => deriv a u/a u) atTop (𝓝 h)) :
    Tendsto (coneVolume a t0) atTop atTop := by
  sorry

theorem decaying_envelope_excludes_positive_limit (A h C : ℝ) (a ordinary Lambda : ℝ → ℝ)
    (t0 T : ℝ) (hA : 0<A) (hh : 0<h) (hC : 0≤C)
    (hCont : Continuous a) (hPos : ∀ u, 0<a u) (hT : t0≤T)
    (hDiff : ∀ u≥T, DifferentiableAt ℝ a u)
    (hHubble : Tendsto (fun u => deriv a u/a u) atTop (𝓝 h))
    (hOrdinary : Tendsto ordinary atTop (𝓝 0))
    (hEnvelope : ∀ᶠ u in atTop, |Lambda u|≤C/Real.sqrt (coneVolume a t0 u))
    (hFriedmann : ∀ᶠ u in atTop, A*(deriv a u/a u)^2=ordinary u+Lambda u) :
    False := by
  sorry

theorem sublinear_element_action_limit (S : ℕ → ℝ) (N : ℝ → ℕ) (V : ℝ → ℝ) (q : ℝ)
    (hS : Tendsto (fun n : ℕ => S n/(n:ℝ)) atTop (𝓝 0))
    (hN : Tendsto N atTop atTop)
    (hCount : Tendsto (fun t => (N t:ℝ)/V t) atTop (𝓝 q)) :
    Tendsto (fun t => S (N t)/V t) atTop (𝓝 0) := by
  sorry

/-- Centered independent marks give a pathwise result even when the growing
event count is chosen from the realized history. -/
theorem centered_marks_decay_on_growing_histories {Ω : Type*} [MeasurableSpace Ω]
    (μ : Measure Ω) (marks : ℕ → Ω → ℝ)
    (N : Ω → ℝ → ℕ) (V : Ω → ℝ → ℝ) (q : Ω → ℝ)
    (hInt : Integrable (marks 0) μ)
    (hIndependent : Pairwise (fun i j => ProbabilityTheory.IndepFun (marks i) (marks j) μ))
    (hSameLaw : ∀ i, ProbabilityTheory.IdentDistrib (marks i) (marks 0) μ μ)
    (hZero : ∫ ω, marks 0 ω ∂μ = 0)
    (hPaths : ∀ᵐ ω ∂μ, Tendsto (N ω) atTop atTop ∧
      Tendsto (fun t => (N ω t:ℝ)/V ω t) atTop (𝓝 (q ω))) :
    ∀ᵐ ω ∂μ, Tendsto
      (fun t => (∑ i ∈ Finset.range (N ω t), marks i ω) / V ω t) atTop (𝓝 0) := by
  sorry

/-- The assumptions on expansion and count density are imposed only on the
realized history under consideration. The count may depend on the marks. -/
theorem centered_marks_exclude_positive_hubble_limit {Ω : Type*} [MeasurableSpace Ω]
    (μ : Measure Ω) (marks : ℕ → Ω → ℝ) (N : Ω → ℝ → ℕ) (q : Ω → ℝ)
    (a ordinary : Ω → ℝ → ℝ) (A t0 T : ℝ) (hA : 0<A) (hT : t0≤T)
    (hInt : Integrable (marks 0) μ)
    (hIndependent : Pairwise (fun i j => ProbabilityTheory.IndepFun (marks i) (marks j) μ))
    (hSameLaw : ∀ i, ProbabilityTheory.IdentDistrib (marks i) (marks 0) μ μ)
    (hZero : ∫ ω, marks 0 ω ∂μ = 0) :
    ∀ᵐ ω ∂μ, ∀ h>0, Continuous (a ω) → (∀ t, 0<a ω t) →
      (∀ t≥T, DifferentiableAt ℝ (a ω) t) →
      Tendsto (fun t => deriv (a ω) t/a ω t) atTop (𝓝 h) →
      Tendsto (ordinary ω) atTop (𝓝 0) → 0<q ω →
      Tendsto (fun t => (N ω t:ℝ)/coneVolume (a ω) t0 t) atTop (𝓝 (q ω)) →
      (∀ᶠ t in atTop, A*(deriv (a ω) t/a ω t)^2 =
        ordinary ω t+(∑ i ∈ Finset.range (N ω t), marks i ω)/coneVolume (a ω) t0 t) →
      False := by
  sorry

end ImaginedCosmos.Census.EverpresentCone
