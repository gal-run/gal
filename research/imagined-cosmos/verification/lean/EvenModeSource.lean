import Mathlib

namespace EvenModeSource

/-- Eliminate the massless pressure at an integer compact resonance and express the
additive vacuum density, in units of inverse circumference to the fourth power. -/
theorem resonant_density (c d l s n ρ : ℝ)
    (df : d=4*c+l) (stat : ρ= -(c+d/2)) (mode : (n^2-7)*d=2*l+s) :
    4*(n^2-7)*ρ=(n^2-13)*l-3*s := by
  rw [stat]
  linear_combination (n^2-7)*df - 3*mode

theorem fourth_density (c d l s ρ : ℝ)
    (df : d=4*c+l) (stat : ρ= -(c+d/2)) (mode : (4^2-7)*d=2*l+s) :
    ρ=(l-s)/12 := by
  have h := resonant_density c d l s 4 ρ df stat mode
  linarith

theorem fourth_positive_iff (l s ρ : ℝ) (density : ρ=(l-s)/12) :
    0<ρ ↔ s<l := by rw [density];constructor <;> intro h <;> linarith

end EvenModeSource

#print axioms EvenModeSource.resonant_density
#print axioms EvenModeSource.fourth_density
#print axioms EvenModeSource.fourth_positive_iff
