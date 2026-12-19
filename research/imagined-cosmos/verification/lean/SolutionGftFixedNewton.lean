import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftFixedNewton

noncomputable def clockHubbleSquared (momentum cellVolume amplitude slope : ℝ) : ℝ :=
  (4*momentum^2/(9*cellVolume^2))*(slope/amplitude^3)^2

noncomputable def scalarDensity (momentum cellVolume amplitude : ℝ) : ℝ :=
  momentum^2/(2*(cellVolume*amplitude^2)^2)

noncomputable def vacuumCurvature (coupling momentum cellVolume : ℝ) : ℝ :=
  4*coupling*momentum^2/(9*cellVolume^2)

noncomputable def properVolume (h stiff t : ℝ) : ℝ :=
  stiff*(Real.exp (3*h*t)-Real.exp (-3*h*t))/(2*h)

noncomputable def properVolumeRate (h stiff t : ℝ) : ℝ :=
  (3*stiff/2)*(Real.exp (3*h*t)+Real.exp (-3*h*t))

noncomputable def interactionHubbleSquared (order : ℕ)
    (coupling momentum cellVolume amplitude : ℝ) : ℝ :=
  (4*momentum^2/(9*cellVolume^2))*(2*coupling*amplitude^(order+1)/(order+1))/amplitude^6

theorem phase_locked_energy_has_zero_derivative
    (amplitude slope : ℝ → ℝ) (clock kinetic coupling : ℝ)
    (hR : HasDerivAt amplitude (slope clock) clock)
    (hS : HasDerivAt slope (kinetic*amplitude clock+coupling*(amplitude clock)^5) clock) :
    HasDerivAt (fun x => (slope x)^2-kinetic*(amplitude x)^2-
      coupling*(amplitude x)^6/3) 0 clock := by
  have h := ((hS.pow 2).sub ((hR.pow 2).const_mul kinetic)).sub
    (((hR.pow 6).const_mul coupling).div_const 3)
  convert h using 1 <;> first | rfl | ring

theorem phase_locked_friedmann_split
    (G coupling momentum cellVolume amplitude slope energy : ℝ)
    (hV : 0 < cellVolume) (hR : 0 < amplitude)
    (hE : slope^2 = (3*Real.pi*G)*amplitude^2+coupling*amplitude^6/3+energy) :
    clockHubbleSquared momentum cellVolume amplitude slope =
      (8*Real.pi*G/3)*scalarDensity momentum cellVolume amplitude+
      vacuumCurvature coupling momentum cellVolume/3+
      4*momentum^2*energy/(9*cellVolume^2*amplitude^6) := by
  unfold clockHubbleSquared scalarDensity vacuumCurvature
  rw [div_pow, hE]
  field_simp [hV.ne',hR.ne'] <;> ring

theorem kinetic_matching_fixes_only_newton_term (G kinetic : ℝ) :
    8*kinetic/9=8*Real.pi*G/3 ↔ kinetic=3*Real.pi*G := by
  constructor <;> intro h <;> linarith only [h]

theorem every_positive_vacuum_scale_at_fixed_clock (momentum cellVolume target : ℝ)
    (hp : momentum ≠ 0) (hv : 0 < cellVolume) (ht : 0 < target) :
    ∃ coupling > 0, vacuumCurvature coupling momentum cellVolume = target := by
  have hp2 : 0 < momentum^2 := sq_pos_of_ne_zero hp
  refine ⟨9*cellVolume^2*target/(4*momentum^2), by positivity, ?_⟩
  unfold vacuumCurvature
  field_simp [hp,hv.ne']

theorem exact_proper_volume_derivative (h stiff t : ℝ) (hh : h ≠ 0) :
    HasDerivAt (properVolume h stiff) (properVolumeRate h stiff t) t := by
  have hx := ((hasDerivAt_id t).const_mul (3*h)).exp
  have hy := ((hasDerivAt_id t).const_mul (-3*h)).exp
  have hd := (((hx.sub hy).const_mul stiff).div_const (2*h))
  unfold properVolume properVolumeRate
  convert hd using 1
  · rfl
  · simp only [id_eq, mul_one]
    field_simp [hh] <;> ring

theorem expanding_proper_volume_satisfies_friedmann_constraint
    (h stiff t : ℝ) (hh : 0 < h) (hs : 0 < stiff) (ht : 0 < t) :
    0 < properVolume h stiff t ∧
    (properVolumeRate h stiff t)^2 =
      9*(h^2*(properVolume h stiff t)^2+stiff^2) := by
  have hNeg : -3*h*t = -(3*h*t) := by ring
  have hExp : 0 < Real.exp (3*h*t)-Real.exp (-3*h*t) := by
    apply sub_pos.mpr
    rw [Real.exp_lt_exp]
    have hProd : 0 < h*t := mul_pos hh ht
    nlinarith only [hProd]
  constructor
  · unfold properVolume
    positivity
  · have hUnit : Real.exp (3*h*t)*Real.exp (-3*h*t)=1 := by
      rw [hNeg, ← Real.exp_add, add_neg_cancel, Real.exp_zero]
    unfold properVolumeRate properVolume
    field_simp [hh.ne']
    rw [hNeg] at hUnit
    linear_combination 36*hUnit

theorem normalized_phase_roots_have_negative_real_part
    (m u v : ℝ) (hm : m < 0)
    (hre : u^2-v^2+4*u-3*m=0) (him : 2*u*v+4*v=0) :
    u < 0 := by
  by_contra! hu
  have hFactor : (2*u+4)*v=0 := by linarith only [him]
  have hPositive : 0 < 2*u+4 := by linarith
  rcases mul_eq_zero.mp hFactor with h | hv
  · exact hPositive.ne' h
  · subst v
    nlinarith only [hre, sq_nonneg u, hu, hm]

theorem sextic_interaction_has_constant_curvature_coefficient
    (coupling momentum cellVolume amplitude : ℝ) (hv : 0 < cellVolume) (hr : 0 < amplitude) :
    interactionHubbleSquared 5 coupling momentum cellVolume amplitude =
      vacuumCurvature coupling momentum cellVolume/3 := by
  unfold interactionHubbleSquared vacuumCurvature
  norm_num
  field_simp [hv.ne',hr.ne'] <;> ring

theorem quintic_simplicial_interaction_decays_with_condensate_amplitude
    (coupling momentum cellVolume amplitude : ℝ) (hv : 0 < cellVolume) (hr : 0 < amplitude) :
    interactionHubbleSquared 4 coupling momentum cellVolume amplitude =
      8*coupling*momentum^2/(45*cellVolume^2*amplitude) := by
  unfold interactionHubbleSquared
  norm_num
  field_simp [hv.ne',hr.ne'] <;> ring

theorem cell_rescaling_preserves_density_and_requires_compensated_coupling
    (coupling momentum cellVolume amplitude scale : ℝ)
    (hv : 0 < cellVolume) (hr : 0 < amplitude) (hk : 0 < scale) :
    scalarDensity (scale^2*momentum) cellVolume (scale*amplitude)
      = scalarDensity momentum cellVolume amplitude ∧
    vacuumCurvature coupling (scale^2*momentum) cellVolume
      = scale^4*vacuumCurvature coupling momentum cellVolume ∧
    vacuumCurvature (coupling/scale^4) (scale^2*momentum) cellVolume
      = vacuumCurvature coupling momentum cellVolume := by
  unfold scalarDensity vacuumCurvature
  constructor
  · field_simp [hv.ne',hr.ne',hk.ne'] <;> ring
  · constructor <;> field_simp [hv.ne',hk.ne'] <;> ring

theorem oriented_quintic_external_charge_is_multiple_of_five
    (vertices conjugateVertices contractions exterior conjugateExterior : ℤ)
    (hPos : exterior=5*vertices-contractions)
    (hNeg : conjugateExterior=5*conjugateVertices-contractions) :
    exterior-conjugateExterior=5*(vertices-conjugateVertices) := by
  linarith only [hPos,hNeg]

theorem charge_preserving_sextic_from_quintics_has_three_fields_of_each_orientation
    (vertices conjugateVertices contractions exterior conjugateExterior : ℤ)
    (hPos : exterior=5*vertices-contractions)
    (hNeg : conjugateExterior=5*conjugateVertices-contractions)
    (he : 0 ≤ exterior) (hc : 0 ≤ conjugateExterior)
    (ht : exterior+conjugateExterior=6) :
    exterior=3 ∧ conjugateExterior=3 := by
  have hCharge := oriented_quintic_external_charge_is_multiple_of_five
    vertices conjugateVertices contractions exterior conjugateExterior hPos hNeg
  omega

end ImaginedCosmos.Census.GftFixedNewton
