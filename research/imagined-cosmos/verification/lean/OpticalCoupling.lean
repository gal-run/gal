import Mathlib.Tactic

namespace OpticalCoupling

/-- Secant slope of v times a positive increasing inverse square root. -/
theorem slope_floor (l h sl sh floor : ℝ) (h0 : 0 ≤ h) (lh : l ≤ h)
    (s0 : floor ≤ sl) (s1 : sl ≤ sh) :
    (h-l)*floor ≤ h*sh-l*sl := by
  nlinarith only [mul_nonneg h0 (sub_nonneg.mpr s1),
    mul_nonneg (sub_nonneg.mpr lh) (sub_nonneg.mpr s0)]

/-- A single pair of distances bounds the unknown positive scale shared by all sources. -/
theorem pair_scale (x y scale w e observer fl fh slope : ℝ)
    (low : x+observer ≤ fl+w+e*scale) (high : fh-w ≤ y+observer)
    (secant : scale*slope ≤ fh-fl) :
    scale*(slope-e) ≤ y-x+2*w := by
  linarith only [low,high,secant]

/-- Eliminate the amplitude between the secant-shape and scale inequalities. -/
theorem free_scale_shape (x y scale e w d l h : ℝ)
    (hx : 0 ≤ x) (hy : 0 < y) (he : 0 ≤ e) (hd : 0 < d) (hl : 0 < l) (hh : 0 ≤ h)
    (shape : h*x-l*y ≤ h*(2*w+e*scale)) (size : scale*d ≤ y-x+2*w) :
    (h*x)/(y*l) ≤ 1+(h/l)*(2*w/y+(e/d)*(1+2*w/y)) := by
  have upper : scale ≤ (y+2*w)/d := (le_div_iff₀ hd).mpr (by linarith)
  have scaled := mul_le_mul_of_nonneg_left upper he
  have point : h*x ≤ l*y+h*(2*w+e*((y+2*w)/d)) := by
    linarith only [shape,mul_le_mul_of_nonneg_left (add_le_add_left scaled (2*w)) hh]
  calc
    (h*x)/(y*l) ≤ (l*y+h*(2*w+e*((y+2*w)/d)))/(y*l) :=
      (div_le_div_iff_of_pos_right (mul_pos hy hl)).mpr point
    _ = 1+(h/l)*(2*w/y+(e/d)*(1+2*w/y)) := by
      field_simp

#print axioms slope_floor
#print axioms pair_scale
#print axioms free_scale_shape

end OpticalCoupling
