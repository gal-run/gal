import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic

/-! Exact de Sitter clock and leading metric transfer, with its conventional
ghost-condensate normalization. The differential identities in this module
refer to the effective source-free metric mode. -/
namespace HorizonJeans
noncomputable section

theorem ghost_polynomial (D U : ℝ) :
    D/2*U^2-D*U = D/2*((U-1)^2-1) := by ring

theorem kinetic_matching (Mpl2 H2 c B : ℝ) (fp : (1-c/6)*H2=B) :
    4*c*Mpl2*H2=24*Mpl2*H2-24*Mpl2*B := by linear_combination -24*Mpl2*fp

theorem dispersion_square (A B p : ℝ) (ha : A≠0) :
    A*p^2-B*p = A*(p-B/(2*A))^2-B^2/(4*A) := by field_simp;ring

theorem fastest_mode (A B p : ℝ) (ha : 0<A) :
    -(B^2/(4*A))≤A*p^2-B*p := by
  rw [dispersion_square A B p ha.ne']
  nlinarith [mul_nonneg ha.le (sq_nonneg (p-B/(2*A)))]

theorem frequency_zero (A B : ℝ) (ha : A≠0) :
    A*(B/A)^2-B*(B/A)=0 := by field_simp;ring

theorem metric_rescaling (u uN uNN G x : ℝ) :
    (uNN-2*uN+u)+3*(uN-u)+2*u+4*G^2*(x^4-x^2)*u =
    uNN+uN-4*G^2*x^2*(1-x^2)*u := by ring

theorem redshift_chart (x u ux uxx G : ℝ) (hx : x≠0)
    (wave : (x^2*uxx+x*ux)-x*ux-4*G^2*x^2*(1-x^2)*u=0) :
    uxx=4*G^2*(1-x^2)*u := by
  apply mul_left_cancel₀ (pow_ne_zero 2 hx)
  linear_combination wave

theorem green_primitive (x : ℝ) :
    HasDerivAt (fun t : ℝ => t^2/2-t^4/4) (x*(1-x^2)) x := by
  convert ((((hasDerivAt_id x).pow 2).div_const 2).sub (((hasDerivAt_id x).pow 4).div_const 4)) using 1
  · rfl
  · simp only [id_eq]; ring

theorem green_area (G : ℝ) :
    4*G^2*((1:ℝ)^2/2-1^4/4-(0^2/2-0^4/4))=G^2 := by ring

theorem inner_band_floor (x : ℝ) (hx : 0≤x) (hu : x≤3/4) :
    7/16≤1-x^2 := by
  nlinarith [mul_nonneg (show 0≤3/4-x by linarith) (show 0≤3/4+x by linarith)]

end
end HorizonJeans

#print axioms HorizonJeans.ghost_polynomial
#print axioms HorizonJeans.kinetic_matching
#print axioms HorizonJeans.dispersion_square
#print axioms HorizonJeans.fastest_mode
#print axioms HorizonJeans.frequency_zero
#print axioms HorizonJeans.metric_rescaling
#print axioms HorizonJeans.redshift_chart
#print axioms HorizonJeans.green_primitive
#print axioms HorizonJeans.green_area
#print axioms HorizonJeans.inner_band_floor
