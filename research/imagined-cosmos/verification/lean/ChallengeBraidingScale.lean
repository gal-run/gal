import SolutionBraidingTime

namespace ImaginedCosmos.Census.BraidingScale

open Filter Set
open scoped Topology
open Braiding BraidingStability BraidingThreshold BraidingPhase BraidingTime

theorem proper_clock_scale (h e : ℝ) (z : ℝ → ℝ) (hh : 0 < h) (s : ℝ) :
    clockDensity h e z s = (1/h)*clockDensity 1 e z s ∧
      properClock h e z s = (1/h)*properClock 1 e z s := by
  sorry

theorem common_normalized_clock (e : ℝ) (z : ℝ → ℝ)
    (he : 0 < e) (he1 : e < 1) (hz : InRootBand e z)
    (hCont : ContinuousOn z (Icc 0 e)) :
    ∃ s : ℝ → ℝ, ContinuousOn s (Ici 0) ∧ StrictMonoOn s (Ici 0) ∧
      s 0 = 0 ∧ Tendsto s atTop atTop ∧
      ∀ h > 0, ∀ t ≥ 0, 0 ≤ s (h*t) ∧ properClock h e z (s (h*t)) = t := by
  sorry

theorem fixed_bare_vacuum_action_scaling (rho e h1 h2 z : ℝ)
    (he : 0 < e) (hh1 : 0 < h1) (hh2 : 0 < h2) :
    let c := h2/h1
    let a1 := alpha h1 (h1*(1+e))
    let a2 := alpha h2 (h2*(1+e))
    let u1 := velocity h1 (h1*(1+e)) rho
    let u2 := velocity h2 (h2*(1+e)) rho
    let k := u2/u1
    let v1 := u1*Real.exp z
    let v2 := u2*Real.exp z
    0 < k ∧ a2 = c^2*a1 ∧ v2 = k*v1 ∧
      logK a2 0 v2 = c^2*logK a1 0 v1 + (1-c^2)*rho ∧
      logG a2 h2 v2 = (c/k)*logG a1 h1 v1 := by
  sorry

/-- At fixed bare vacuum density the Friedmann and metric residuals and
the scalar coefficients scale homogeneously between two actions in the family. -/
theorem fixed_vacuum_field_scaling (rho e h1 h2 H u m dH du : ℝ)
    (he : 0 < e) (hh1 : 0 < h1) (hh2 : 0 < h2) (hu : 0 < u) :
    let c := h2/h1
    let a1 := alpha h1 (h1*(1+e))
    let a2 := alpha h2 (h2*(1+e))
    let k := velocity h2 (h2*(1+e)) rho / velocity h1 (h1*(1+e)) rho
    let J1 := scalarCurrent a1 0 h1 H u
    let J2 := scalarCurrent a2 0 h2 (c*H) (k*u)
    let κ1 := braidingStrength a1 h1 u
    let κ2 := braidingStrength a2 h2 (k*u)
    J2 = (c^2/k)*J1 ∧ κ2 = (c/k)*κ1 ∧
      rho+c^2*m-logK a2 0 (k*u)+(k*u)*J2-3*(c*H)^2 =
        c^2*(rho+m-logK a1 0 u+u*J1-3*H^2) ∧
      (-2*(c^2*dH)-(c^2*m+(k*u)*J2-2*κ2*(c*k*du)) =
        c^2*(-2*dH-(m+u*J1-2*κ1*du))) ∧
      offKinetic a2 0 h2 (c*H) (k*u) = (c^2/k^2)*offKinetic a1 0 h1 H u ∧
      offGradient a2 0 h2 (c*H) (k*u) (c*k*du) = (c^2/k^2)*offGradient a1 0 h1 H u du ∧
      mixingFactor a2 h2 (c*H) (k*u) = c*mixingFactor a1 h1 H u := by
  sorry

theorem normalized_scalar_coefficients (h e x z u : ℝ) (hh : 0 < h) (he : 0 < e)
    (he1 : e < 1) (hx : x ∈ Icc 0 e) (hu : 0 < u) :
    let H := h*(1+x)
    let a := alpha h (h*(1+e))
    let du := u*logVelocityRate h e x z
    offKinetic a 0 h H u * u^2/(2*a) = (1+e)/2-x ∧
      offGradient a 0 h H u du * u^2/(2*a) =
        (1-e)/6+4*x/3+x*(1-e+2*x-Real.exp (-z))/(1+e-2*x) ∧
      mixingFactor a h H u / h = 1+x-(1+e)/2 := by
  sorry

/-- All actions in this family use the same dimensionless branch.
The value 3 h² is free even when the bare vacuum density is held fixed. -/
theorem every_positive_de_sitter_scale (rho e : ℝ) (he : 0 < e) (he1 : e < 1) :
    ∃ z s : ℝ → ℝ, InRootBand e z ∧ ContinuousOn z (Icc 0 e) ∧
      (∀ x ∈ Icc 0 e, phaseConstraint e x (z x) = 0) ∧
      ContinuousOn s (Ici 0) ∧ s 0 = 0 ∧ Tendsto s atTop atTop ∧
      ∀ target > 0, ∃ h > 0, 3*h^2 = target ∧
        Tendsto (fun t => h*(1+normalizedExcess e (s (h*t)))) atTop (𝓝 h) ∧
        (∀ t ≥ 0, 0 ≤ s (h*t) ∧ properClock h e z (s (h*t)) = t ∧
          vacuumBranch (alpha h (h*(1+e))) 0 h rho h (velocity h (h*(1+e)) rho)) := by
  sorry

end ImaginedCosmos.Census.BraidingScale
