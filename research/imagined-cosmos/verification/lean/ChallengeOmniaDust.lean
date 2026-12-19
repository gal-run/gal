import SolutionOmniaFlux
import Mathlib.Analysis.SpecialFunctions.Pow.Deriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Analysis.Calculus.Deriv.Slope
namespace ImaginedCosmos.Census.OmniaDust

open Filter Set MeasureTheory
open scoped Topology
open ImaginedCosmos.Census.OmniaFlux

noncomputable def clockRate (h : ℝ) : ℝ := 3*h/2

noncomputable def dustScale (A h t : ℝ) : ℝ :=
  A * Real.sinh (clockRate h*t) ^ (2/3:ℝ)

noncomputable def dustRate (h t : ℝ) : ℝ :=
  h * Real.cosh (clockRate h*t) / Real.sinh (clockRate h*t)

noncomputable def dustDensity (M h t : ℝ) : ℝ :=
  3*M^2*h^2 / (Real.sinh (clockRate h*t))^2

noncomputable def volumePrimitive (x : ℝ) : ℝ := Real.sinh (2*x) - 2*x

noncomputable def boundaryFactor (x : ℝ) : ℝ := Real.cosh x ^ 3 / Real.sinh x

noncomputable def regulatedDustRatio (h u v : ℝ) : ℝ :=
  48*h^4 * ((boundaryFactor u - boundaryFactor v) / (volumePrimitive u - volumePrimitive v))

theorem dust_scale_derivative (A h t : ℝ) (hh : 0<h) (ht : 0<t) :
    HasDerivAt (dustScale A h) (dustScale A h t*dustRate h t) t := by
  sorry

theorem dust_scale_cube (A h t : ℝ) (hh : 0<h) (ht : 0<t) :
    (dustScale A h t)^3 = A^3*(Real.sinh (clockRate h*t))^2 := by
  sorry

theorem dust_rate_derivative (h t : ℝ) (hh : 0<h) (ht : 0<t) :
    HasDerivAt (dustRate h) (-(3*h^2/2)/(Real.sinh (clockRate h*t))^2) t := by
  sorry

theorem dust_background (A h M t : ℝ) (hA : 0<A) (hh : 0<h) (ht : 0<t) :
    hubble (dustScale A h) t = dustRate h t ∧
    3*M^2*(hubble (dustScale A h) t)^2 = dustDensity M h t + 3*M^2*h^2 ∧
    6*M^2*(deriv (deriv (dustScale A h)) t / dustScale A h t) = 2*(3*M^2*h^2)-dustDensity M h t := by
  sorry

theorem dust_density_continuity (M h t : ℝ) (hh : 0<h) (ht : 0<t) :
    HasDerivAt (dustDensity M h) (-3*dustRate h t*dustDensity M h t) t := by
  sorry

theorem dust_finite_volume (A h s t : ℝ) (hh : 0<h) (hs : 0<s) (hst : s≤t) :
    volume (fun u => dustScale A h u ^ 3) s t =
      A^3/(4*clockRate h)*(volumePrimitive (clockRate h*t)-volumePrimitive (clockRate h*s)) := by
  sorry

theorem dust_boundary_cube (A h t : ℝ) (hh : 0<h) (ht : 0<t) :
    (deriv (dustScale A h) t)^3 = A^3*h^3*boundaryFactor (clockRate h*t) := by
  sorry

theorem dust_finite_gauss_bonnet_mean (A h s t : ℝ) (hA : 0<A) (hh : 0<h) (hs : 0<s) (hst : s≤t) :
    mean (fun u => dustScale A h u ^ 3) (gbDensity (dustScale A h) 0) s t =
      regulatedDustRatio h (clockRate h*t) (clockRate h*s) := by
  sorry

theorem boundary_factor_late_limit :
    Tendsto (fun x => Real.exp (-2*x)*boundaryFactor x) atTop (𝓝 (1/4)) := by
  sorry

theorem volume_primitive_late_limit :
    Tendsto (fun x => Real.exp (-2*x)*volumePrimitive x) atTop (𝓝 (1/2)) := by
  sorry

theorem boundary_factor_early_limit :
    Tendsto (fun x => x*boundaryFactor x) (𝓝[>] (0:ℝ)) (𝓝 1) := by
  sorry

theorem regulated_ratio_limit_from_boundary {ι : Type*} (l : Filter ι) (h k : ℝ) (u v : ι → ℝ)
    (hU : Tendsto u l atTop)
    (hD : Tendsto (fun i => Real.exp (-2*u i)*boundaryFactor (v i)) l (𝓝 k))
    (hW : Tendsto (fun i => Real.exp (-2*u i)*volumePrimitive (v i)) l (𝓝 0)) :
    Tendsto (fun i => regulatedDustRatio h (u i) (v i)) l (𝓝 (24*h^4-96*h^4*k)) := by
  sorry

theorem fixed_early_regulator_late_limit (h v : ℝ) :
    Tendsto (fun u => regulatedDustRatio h u v) atTop (𝓝 (24*h^4)) := by
  sorry

theorem joint_regulator_limit {ι : Type*} (l : Filter ι) (h k : ℝ) (u v : ι → ℝ)
    (hU : Tendsto u l atTop) (hV : Tendsto v l (𝓝[>] (0:ℝ)))
    (hK : Tendsto (fun i => Real.exp (-2*u i)/v i) l (𝓝 k)) :
    Tendsto (fun i => regulatedDustRatio h (u i) (v i)) l (𝓝 (24*h^4-96*h^4*k)) := by
  sorry

theorem exponential_cutoff_realizes_finite_correction (h k : ℝ) (hk : 0<k) :
    (Tendsto (fun u : ℝ => Real.exp (-2*u)/k) atTop (𝓝[>] (0:ℝ))) ∧
    Tendsto (fun u => regulatedDustRatio h u (Real.exp (-2*u)/k)) atTop (𝓝 (24*h^4-96*h^4*k)) := by
  sorry

theorem slower_removal_recovers_de_sitter_mean (h : ℝ) :
    (Tendsto (fun u : ℝ => Real.exp (-u)) atTop (𝓝[>] (0:ℝ))) ∧
    Tendsto (fun u => regulatedDustRatio h u (Real.exp (-u))) atTop (𝓝 (24*h^4)) := by
  sorry

theorem joint_cutoff_realizes_any_smaller_mean (h F : ℝ) (hh : 0<h) (hF : F<24*h^4) :
    ∃ k>0, Tendsto (fun u : ℝ => Real.exp (-2*u)/k) atTop (𝓝[>] (0:ℝ)) ∧
      Tendsto (fun u => regulatedDustRatio h u (Real.exp (-2*u)/k)) atTop (𝓝 F) := by
  sorry

theorem volume_primitive_positive (x : ℝ) (hx : 0<x) : 0<volumePrimitive x := by
  sorry

theorem fixed_late_regulator_early_normalized_limit (h u : ℝ) (hu : 0<u) :
    Tendsto (fun v => v*regulatedDustRatio h u v) (𝓝[>] (0:ℝ))
      (𝓝 (-(48*h^4)/volumePrimitive u)) := by
  sorry

theorem fixed_late_regulator_early_diverges (h u : ℝ) (hh : 0<h) (hu : 0<u) :
    Tendsto (fun v => regulatedDustRatio h u v) (𝓝[>] (0:ℝ)) atBot := by
  sorry

theorem joint_cutoff_diverges_when_normalized_early_term_grows {ι : Type*} (l : Filter ι)
    (h : ℝ) (hh : 0<h) (u v : ι → ℝ) (hU : Tendsto u l atTop) (hV : Tendsto v l (𝓝[>] (0:ℝ)))
    (hK : Tendsto (fun i => Real.exp (-2*u i)/v i) l atTop) :
    Tendsto (fun i => regulatedDustRatio h (u i) (v i)) l atBot := by
  sorry

end ImaginedCosmos.Census.OmniaDust
