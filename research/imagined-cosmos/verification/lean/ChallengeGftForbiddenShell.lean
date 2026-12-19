import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftForbiddenShell

theorem recurrence_classical_numerator (x a b c d k p q : ℝ)
    (hp : 2*x*p = x^2+a^2-b^2) (hq : 2*x*q = x^2+d^2-c^2) :
    (a^2+b^2-x^2)*(c^2+d^2-x^2)-2*(b^2*d^2+a^2*c^2-x^2*k^2) =
      -2*x^2*(a^2+d^2-2*p*q-k^2) := by
  sorry

theorem forbidden_gram_sign (x h1 h2 C : ℝ)
    (hx : 0 < x) (h1p : 0 < h1) (h2p : 0 < h2) (hC : 1 < C^2) :
    x^2*h1^2*h2^2*(1-C^2) < 0 := by
  sorry

theorem recurrence_positive_maximum_impossible (a c b w wl wr : ℝ)
    (ha : 0 ≤ a) (hc : 0 ≤ c) (hb : a+c < b)
    (hw : 0 < w) (hl : wl ≤ w) (hr : wr ≤ w) (hrec : b*w ≤ a*wl+c*wr) :
    False := by
  sorry

theorem exponential_barrier_neighbors (a c p q z w : ℝ) :
    a*(p*z+q*w)+c*(p*w+q*z) =
      (a+c)*((z+w)/2)*(p+q)+(a-c)*((z-w)/2)*(p-q) := by
  sorry

theorem barrier_asymmetry_bound (a c p q C S η : ℝ)
    (hp : 0 ≤ p) (hq : 0 ≤ q) (hS : 0 ≤ S) (hη : 0 ≤ η)
    (hf : |a-c| ≤ (a+c)*η) :
    (a+c)*C*(p+q)+(a-c)*S*(p-q) ≤ (a+c)*(C+η*S)*(p+q) := by
  sorry

theorem row_gap_with_two_errors (g b1 b2 : ℝ)
    (h1 : b1 ≤ g/4) (h2 : b2 ≤ g/4) :
    g-b1-b2 ≥ g/2 := by
  sorry

theorem forbidden_window_and_shell_powers :
    (1 : ℚ)+(3/2)*(-2/3) = 0 ∧
    4*(28/3 : ℚ)+6 = 130/3 ∧
    (1 : ℚ)+(3/2)*(-2/3+1/12) = 1/8 := by
  sorry

theorem poly_exponent_margin (s b : ℝ) (hs : 0 ≤ s) (hb : 44 < b) :
    130/3-8*s-b < 0 := by
  sorry

end ImaginedCosmos.Census.GftForbiddenShell
