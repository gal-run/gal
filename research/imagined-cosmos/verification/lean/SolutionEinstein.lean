import Mathlib

namespace ImaginedCosmos.CC.Einstein

noncomputable def ricci00 (a : ℝ → ℝ) (t : ℝ) : ℝ :=
  -3 * deriv (fun s => deriv a s / a s) t - 3 * (deriv a t / a t) ^ 2

noncomputable def ricciII (a : ℝ → ℝ) (t : ℝ) : ℝ :=
  deriv (fun s => a s * deriv a s) t + (deriv a t) ^ 2

noncomputable def scalarCurv (a : ℝ → ℝ) (t : ℝ) : ℝ :=
  6 * (deriv (deriv a) t / a t + (deriv a t / a t) ^ 2)

noncomputable def einstein00 (a : ℝ → ℝ) (t : ℝ) : ℝ :=
  ricci00 a t - (1 / 2) * scalarCurv a t * (-1)

noncomputable def einsteinII (a : ℝ → ℝ) (t : ℝ) : ℝ :=
  ricciII a t - (1 / 2) * scalarCurv a t * (a t) ^ 2

theorem ricci00_eq (a : ℝ → ℝ) (t : ℝ) (ha : a t ≠ 0)
    (hda : Differentiable ℝ (deriv a)) (ha' : Differentiable ℝ a) :
    ricci00 a t = -3 * (deriv (deriv a) t / a t) := by
  unfold ricci00
  have h1 : deriv (fun s => deriv a s / a s) t
      = (deriv (deriv a) t * a t - deriv a t * deriv a t) / (a t) ^ 2 :=
    deriv_div (hda t) (ha' t) ha
  rw [h1]
  field_simp
  ring

theorem ricciII_eq (a : ℝ → ℝ) (t : ℝ)
    (hda : Differentiable ℝ (deriv a)) (ha' : Differentiable ℝ a) :
    ricciII a t = a t * deriv (deriv a) t + 2 * (deriv a t) ^ 2 := by
  unfold ricciII
  have h1 : deriv (fun s => a s * deriv a s) t
      = deriv a t * deriv a t + a t * deriv (deriv a) t :=
    deriv_mul (ha' t) (hda t)
  rw [h1]
  ring

theorem einstein_00 (a : ℝ → ℝ) (t : ℝ) (ha : a t ≠ 0)
    (hda : Differentiable ℝ (deriv a)) (ha' : Differentiable ℝ a) :
    einstein00 a t = 3 * (deriv a t / a t) ^ 2 := by
  unfold einstein00 scalarCurv
  rw [ricci00_eq a t ha hda ha']
  field_simp
  ring

theorem einstein_ii (a : ℝ → ℝ) (t : ℝ) (ha : a t ≠ 0)
    (hda : Differentiable ℝ (deriv a)) (ha' : Differentiable ℝ a) :
    einsteinII a t = -(2 * (deriv (deriv a) t / a t) + (deriv a t / a t) ^ 2) * (a t) ^ 2 := by
  unfold einsteinII scalarCurv
  rw [ricciII_eq a t hda ha']
  field_simp
  ring

end ImaginedCosmos.CC.Einstein
