import Mathlib.Analysis.PSeries
import Mathlib.Analysis.Complex.Trigonometric
import Mathlib.Analysis.Normed.Group.InfiniteSum
import Mathlib.Tactic

/-! Equation-level checks of Chandrasekaran v1, Sections 4.4 and 5.3.
The Hilbert-space construction, graviton clock and one-loop determinant are
inputs. The zero radial index is assigned zero and has no effect on the sum. -/
namespace NullConeBenchmarks
noncomputable section

def weight (s : ℝ) (k : ℕ) := (1/(2*s^2)) * ((k:ℝ)^2)⁻¹
def mode (s : ℝ) (k : ℕ) : ℂ := (weight s k : ℂ) *
  Complex.exp ((((-2*(k:ℝ)/s):ℝ):ℂ) * Complex.I)

theorem radial_mode_norm (s : ℝ) (k : ℕ) : ‖mode s k‖ = weight s k := by
  have h : 0 ≤ weight s k := by unfold weight; positivity
  unfold mode
  rw [norm_mul, Complex.norm_exp_ofReal_mul_I, mul_one, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg h]

theorem radial_sum_absolutely_converges (s : ℝ) : Summable (fun k => ‖mode s k‖) := by
  simp_rw [radial_mode_norm]
  exact (Real.summable_nat_pow_inv.mpr (show 1 < (2:ℕ) by decide)).mul_left (1/(2*s^2))

theorem radial_amplitude_exists (s : ℝ) : Summable (mode s) :=
  (radial_sum_absolutely_converges s).of_norm

theorem perturbative_harmonic_diverges : ¬ Summable (fun k : ℕ => ((k:ℝ)⁻¹)) :=
  Real.not_summable_natCast_inv

theorem sphere_log_coefficients :
    (53:ℚ)/45 * (8*8/4^2) = 212/45 ∧ (212:ℚ)/45/2=106/45 ∧
    (257/302:ℚ)/(2*(1-257/302))-1/2=106/45 := by norm_num

end
end NullConeBenchmarks

#print axioms NullConeBenchmarks.radial_mode_norm
#print axioms NullConeBenchmarks.radial_sum_absolutely_converges
#print axioms NullConeBenchmarks.radial_amplitude_exists
#print axioms NullConeBenchmarks.perturbative_harmonic_diverges
#print axioms NullConeBenchmarks.sphere_log_coefficients
