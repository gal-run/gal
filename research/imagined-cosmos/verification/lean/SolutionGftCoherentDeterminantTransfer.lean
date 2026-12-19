import Mathlib.Data.Real.Basic
import Mathlib.Data.Complex.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

namespace ImaginedCosmos.Census.GftCoherentDeterminantTransfer

theorem determinant_column_replacement
    (a b c d e f g h i r : ℝ) :
    a * (e*i - f*h) - b * (d*i - f*g) + c * (d*h - e*g) =
      a * ((b+e+h)*(i+r*c) - (c+f+i)*(h+r*b))
      - b * ((a+d+g)*(i+r*c) - (c+f+i)*(g+r*a))
      + c * ((a+d+g)*(h+r*b) - (b+e+h)*(g+r*a)) := by
  ring

theorem relative_source_residual (j k delta : ℝ) (hj : j + 1 ≠ 0) :
    k - (j + delta) * (k / (j + 1)) = (1 - delta) * k / (j + 1) := by
  field_simp
  ring

theorem coherent_linear_cancellation (j delta k r w u : ℝ) (hj : j + 1 ≠ 0) :
    (j+delta-k) * (-(u / (j+1) + (k/(j+1))*(w/r)))
      + k * (w/r - (u / (j+1) + (k/(j+1))*(w/r))) =
    -(j+delta)*(u/(j+1)) + ((1-delta)*k/(j+1))*(w/r) := by
  calc
    _ = -(j+delta)*(u/(j+1)) + (k - (j+delta)*(k/(j+1)))*(w/r) := by ring
    _ = _ := by rw [relative_source_residual j k delta hj]

theorem affine_fourier_shifts (y q u w anchor yShift qShift : ℝ) :
    anchor * ((y-yShift)*(q-qShift)) - u*y - w*q =
      -(u+anchor*qShift)*y - (w-anchor*(y-yShift))*q + anchor*yShift*qShift := by
  ring

theorem rescaled_source_bound (a b u w s r : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hu : 0 ≤ u) (hw : 0 ≤ w)
    (hs : 0 < s) (hr : r ≤ s) :
    (a*r/s)*u + b*w ≤ a*u + b*w := by
  have h : r/s ≤ 1 := (div_le_iff₀ hs).2 (by simpa using hr)
  have hp := mul_nonneg (mul_nonneg ha hu) (sub_nonneg.mpr h)
  nlinarith [mul_div_assoc a r s]

theorem shell_index_exponent_balance (M delta : ℤ) :
    2*(12-4*M) + (4*M+8*delta+21) = 45+8*delta-4*M := by
  ring

theorem shell_index_exponent_negative (M delta : ℤ) (h : 2*delta+13 ≤ M) :
    45+8*delta-4*M ≤ -7 := by
  linarith

theorem phase_scale_compensation (R L u v : ℝ)
    (hR : R ≠ 0) (hL : L ≠ 0) :
    (R*L)*(u/(R*L)) + L*(v/L) = u+v := by
  field_simp

end ImaginedCosmos.Census.GftCoherentDeterminantTransfer
