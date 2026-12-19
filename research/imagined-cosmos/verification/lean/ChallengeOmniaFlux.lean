import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
namespace ImaginedCosmos.Census.OmniaFlux

open Filter Set MeasureTheory
open scoped Topology Interval

noncomputable def hubble (a : ℝ → ℝ) (t : ℝ) : ℝ := deriv a t / a t

noncomputable def gbDensity (a : ℝ → ℝ) (κ t : ℝ) : ℝ :=
  24 * (deriv (deriv a) t / a t) * (hubble a t ^ 2 + κ / a t ^ 2)

noncomputable def gbBoundary (v κ : ℝ) : ℝ := 8 * (v^3 + 3*κ*v)

noncomputable def volume (w : ℝ → ℝ) (s t : ℝ) : ℝ := ∫ u in s..t, w u

noncomputable def mean (w f : ℝ → ℝ) (s t : ℝ) : ℝ :=
  (∫ u in s..t, w u * f u) / volume w s t

noncomputable def fluxRatio (μ σ σhat c chat : ℝ) : ℝ := -(μ^4 * (σhat*chat)) / (σ*c)

theorem weighted_gb_density (a : ℝ → ℝ) (κ t : ℝ) (ha : a t ≠ 0) :
    a t ^ 3 * gbDensity a κ t = 24 * deriv (deriv a) t * ((deriv a t)^2 + κ) := by
  sorry

theorem integrated_gb_boundary (a : ℝ → ℝ) (κ s t : ℝ)
    (ha : ∀ u, a u ≠ 0) (hD : Differentiable ℝ (deriv a))
    (hDD : Continuous (deriv (deriv a))) :
    (∫ u in s..t, a u ^ 3 * gbDensity a κ u) =
      gbBoundary (deriv a t) κ - gbBoundary (deriv a s) κ := by
  sorry

theorem regulated_flux_ratio (w g : ℝ → ℝ) (s t μ σ σhat c chat : ℝ)
    (hμ : μ ≠ 0) (_hDenominator : σ*c ≠ 0)
    (hVolume : σ*c/μ^4 = volume w s t)
    (hGaussBonnet : σhat*chat = -(∫ u in s..t, w u * g u)) :
    mean w g s t = fluxRatio μ σ σhat c chat := by
  sorry

theorem pointwise_gb_history_quadratic (a ρ p : ℝ → ℝ) (M Λ κ t : ℝ)
    (hF : 3*M^2*(hubble a t ^ 2 + κ/a t^2) = ρ t+Λ)
    (hA : 6*M^2*(deriv (deriv a) t/a t) = 2*Λ-ρ t-3*p t) :
    (3*M^4/8)*gbDensity a κ t =
      Λ^2 + (Λ/2)*(ρ t-3*p t) - ρ t*(ρ t+3*p t)/2 := by
  sorry

theorem historical_average_affine (w g k : ℝ → ℝ) (s t A B C : ℝ)
    (hw : Continuous w) (hg : Continuous g) (hk : Continuous k) (hV : volume w s t ≠ 0) :
    mean w (fun u => A+B*g u+C*k u) s t = A+B*mean w g s t+C*mean w k s t := by
  sorry

theorem historical_average_smul (w g : ℝ → ℝ) (s t C : ℝ) :
    mean w (fun u => C*g u) s t = C*mean w g s t := by
  sorry

theorem averaged_gb_history_quadratic (a ρ p : ℝ → ℝ) (M Λ κ s t : ℝ)
    (ha : Continuous a) (hρ : Continuous ρ) (hp : Continuous p)
    (hV : volume (fun u => a u^3) s t ≠ 0)
    (hF : ∀ u, 3*M^2*(hubble a u ^ 2 + κ/a u^2) = ρ u+Λ)
    (hA : ∀ u, 6*M^2*(deriv (deriv a) u/a u) = 2*Λ-ρ u-3*p u) :
    (3*M^4/8)*mean (fun u => a u^3) (gbDensity a κ) s t =
      Λ^2 + (Λ/2)*mean (fun u => a u^3) (fun u => ρ u-3*p u) s t -
      mean (fun u => a u^3) (fun u => ρ u*(ρ u+3*p u)) s t/2 := by
  sorry

theorem residual_branches (M Λ F X Y : ℝ)
    (hConstraint : (3*M^4/8)*F = Λ^2 + (Λ/2)*X - Y/2) :
    let D := (3*M^4/8)*F + X^2/16 + Y/2
    0 ≤ D ∧ (Λ = -X/4 + Real.sqrt D ∨ Λ = -X/4 - Real.sqrt D) := by
  sorry

theorem vacuum_trace_cancellation (component metric trace vacuum : ℝ) :
    (component-vacuum*metric)-((trace-4*vacuum)/4)*metric = component-(trace/4)*metric := by
  sorry

theorem trace_variance_invariant_under_shift (w f : ℝ → ℝ) (s t C : ℝ)
    (hw : Continuous w) (hf : Continuous f) (hV : volume w s t ≠ 0) :
    mean w (fun u => (f u+C)^2) s t - (mean w (fun u => f u+C) s t)^2 =
      mean w (fun u => (f u)^2) s t - (mean w f s t)^2 := by
  sorry

theorem scale_unbounded_of_positive_hubble_limit (a : ℝ → ℝ) (h : ℝ)
    (ha : ∀ t, 0 < a t) (hD : Differentiable ℝ a) (hh : 0 < h)
    (hH : Tendsto (hubble a) atTop (𝓝 h)) : Tendsto a atTop atTop := by
  sorry

theorem cubic_volume_unbounded (a : ℝ → ℝ) (s : ℝ) (ha : ∀ t, 0≤a t)
    (hC : Continuous a) (hA : Tendsto a atTop atTop) :
    Tendsto (volume (fun u => a u^3) s) atTop atTop := by
  sorry

theorem weighted_mean_limit (w f : ℝ → ℝ) (s L : ℝ)
    (hw : Continuous w) (hf : Continuous f) (hNonneg : ∀ u, 0≤w u)
    (hV : Tendsto (volume w s) atTop atTop) (hF : Tendsto f atTop (𝓝 L)) :
    Tendsto (mean w f s) atTop (𝓝 L) := by
  sorry

theorem expanding_flrw_gauss_bonnet_limit (a ρ p : ℝ → ℝ) (M Λ κ s h : ℝ)
    (hM : 0<M) (ha : ∀ t, 0<a t) (hDa : Differentiable ℝ a)
    (hρC : Continuous ρ) (hpC : Continuous p) (hh : 0<h)
    (hH : Tendsto (hubble a) atTop (𝓝 h)) (hρ : Tendsto ρ atTop (𝓝 0))
    (hp : Tendsto p atTop (𝓝 0))
    (hF : ∀ t, 3*M^2*(hubble a t ^ 2+κ/a t^2)=ρ t+Λ)
    (hA : ∀ t, 6*M^2*(deriv (deriv a) t/a t)=2*Λ-ρ t-3*p t) :
    Λ = 3*M^2*h^2 ∧ Tendsto (mean (fun u => a u^3) (gbDensity a κ) s) atTop (𝓝 (24*h^4)) := by
  sorry

theorem late_flux_selects_hubble_rate (a ρ p : ℝ → ℝ) (M Λ κ s h F : ℝ)
    (hM : 0<M) (ha : ∀ t, 0<a t) (hDa : Differentiable ℝ a)
    (hρC : Continuous ρ) (hpC : Continuous p) (hh : 0<h)
    (hH : Tendsto (hubble a) atTop (𝓝 h)) (hρ : Tendsto ρ atTop (𝓝 0))
    (hp : Tendsto p atTop (𝓝 0))
    (hF : ∀ t, 3*M^2*(hubble a t ^ 2+κ/a t^2)=ρ t+Λ)
    (hA : ∀ t, 6*M^2*(deriv (deriv a) t/a t)=2*Λ-ρ t-3*p t)
    (hFlux : Tendsto (mean (fun u => a u^3) (gbDensity a κ) s) atTop (𝓝 F)) :
    F=24*h^4 ∧ Λ=3*M^2*h^2 := by
  sorry

theorem positive_rate_unique_at_fixed_flux (F h₁ h₂ : ℝ)
    (h₁pos : 0<h₁) (h₂pos : 0<h₂) (hF₁ : F=24*h₁^4) (hF₂ : F=24*h₂^4) : h₁=h₂ := by
  sorry

noncomputable def deSitter (h t : ℝ) : ℝ := Real.exp (h*t)

theorem flat_de_sitter_geometry (h : ℝ) :
    hubble (deSitter h) = (fun _ => h) ∧
    gbDensity (deSitter h) 0 = (fun _ => 24*h^4) := by
  sorry

theorem flat_de_sitter_realizes_every_positive_density (M target μ σ σhat s t : ℝ)
    (hM : 0<M) (hTarget : 0<target) (hμ : 0<μ) (hσ : 0<σ) (hσhat : σhat≠0) (hst : s<t) :
    ∃ h c chat : ℝ, 0<h ∧ 0<c ∧ 3*M^2*h^2=target ∧
      σ*c/μ^4=volume (fun u => deSitter h u ^ 3) s t ∧
      σhat*chat = -(∫ u in s..t, deSitter h u ^ 3 * gbDensity (deSitter h) 0 u) ∧
      fluxRatio μ σ σhat c chat = 24*h^4 := by
  sorry

end ImaginedCosmos.Census.OmniaFlux
