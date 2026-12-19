import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualEquatorial

theorem equatorial_radial_forces_zero_area (area coefficient : ℝ)
    (hCoefficient : coefficient ≠ 0) (hStationary : coefficient * area = 0) :
    area = 0 :=
  (mul_eq_zero.mp hStationary).resolve_left hCoefficient

theorem zero_area_forces_parallel_component (dominant perpendicular : ℝ)
    (hDominant : dominant ≠ 0) (hArea : dominant * perpendicular = 0) :
    perpendicular = 0 :=
  (mul_eq_zero.mp hArea).resolve_left hDominant

theorem rotation_preserves_axial_coordinate (axial planar normal cosine sine : ℝ)
    (hCircle : cosine^2 + sine^2 = 1) :
    axial^2 + (cosine*planar-sine*normal)^2 +
      (sine*planar+cosine*normal)^2 = axial^2 + planar^2 + normal^2 := by
  calc
    _ = axial^2 + (cosine^2+sine^2)*(planar^2+normal^2) := by ring
    _ = _ := by rw [hCircle, one_mul, add_assoc]

theorem collinear_rotation_fixes_source (axial cosine sine : ℝ) :
    (axial, cosine*(0:ℝ)-sine*0, sine*0+cosine*0) = (axial, 0, 0) := by
  simp

theorem equatorial_normal_phase_gap (rho angular coherent : ℝ)
    (hRho : 0 < rho) (hAngular : angular ≠ 0)
    (hCovariance : angular * coherent = 0) :
    coherent - rho < 0 := by
  have hCoherent := (mul_eq_zero.mp hCovariance).resolve_left hAngular
  linarith

theorem radial_chirp_selector_gap (normal chirp scale : ℝ)
    (hLow : -scale ≤ normal) (hHigh : normal ≤ scale)
    (hChirp : 2*scale ≤ chirp) :
    scale ≤ chirp + normal ∧ scale ≤ chirp - normal := by
  constructor <;> linarith

theorem angular_phase_selector_gap (linear derivative : ℝ)
    (hLow : -(linear/2) ≤ derivative) (hHigh : derivative ≤ linear/2) :
    linear/2 ≤ linear + derivative ∧ linear/2 ≤ linear - derivative := by
  constructor <;> linarith

theorem shear_chirp_invariant (axial transverse shift : ℝ) :
    axial * transverse - 0 * shift = axial * transverse := by
  ring

end ImaginedCosmos.Census.GftCoherentDualEquatorial
