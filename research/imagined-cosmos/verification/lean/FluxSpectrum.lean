import Mathlib

/-! Distinct vacuum energies in an axion potential with two equal-period flux integers.
All results are conditional on the stated potential, allowed difference modes and widths. -/
namespace FluxSpectrum
noncomputable section
open Finset Set MeasureTheory
open scoped ENNReal

def bare (a z b x Q P : ℝ) := -a*(x+Q)+z/2*(x+Q)^2+b/2*(x+P)^2
def ground (a z b D : ℝ) := -a^2/(2*(z+b)) + b/(z+b)*D*(a+z*D/2)
def xstar (a z b Q P : ℝ) := (a-z*Q-b*P)/(z+b)

theorem square_completion (a z b x Q P : ℝ) (h : z+b ≠ 0) :
    bare a z b x Q P = ground a z b (P-Q)+(z+b)/2*(x-xstar a z b Q P)^2 := by
  unfold bare ground xstar
  field_simp [h]
  ring

theorem ground_minimum (a z b x Q P : ℝ) (h : 0 < z+b) :
    ground a z b (P-Q) ≤ bare a z b x Q P := by
  rw [square_completion _ _ _ _ _ _ h.ne']
  nlinarith [mul_nonneg h.le (sq_nonneg (x-xstar a z b Q P))]

theorem minimum_attained (a z b Q P : ℝ) (h : z+b ≠ 0) :
    bare a z b (xstar a z b Q P) Q P = ground a z b (P-Q) := by
  rw [square_completion _ _ _ _ _ _ h];ring

theorem diagonal_shift (a z b x Q P r : ℝ) :
    bare a z b (x-r) (Q+r) (P+r) = bare a z b x Q P := by unfold bare;ring

theorem all_orders_shift (F G : ℝ → ℝ) (x Q P r : ℝ) :
    F (x-r+(Q+r))+G (x-r+(P+r)) = F (x+Q)+G (x+P) := by congr 2 <;> ring

theorem image_quotient {α β γ : Type*} [DecidableEq β] [DecidableEq γ]
    (s : Finset α) (d : α → β) (energy : β → γ) :
    s.image (fun v => energy (d v)) = (s.image d).image energy := by
  simp [Finset.image_image,Function.comp_def]

theorem support_card {α β γ : Type*} [Fintype β] [DecidableEq β] [DecidableEq γ]
    (s : Finset α) (d : α → β) (energy : β → γ) :
    (s.image (fun v => energy (d v))).card ≤ Fintype.card β := by
  rw [image_quotient]
  exact (Finset.card_image_le).trans (Finset.card_le_univ _)

theorem coordinate_capacity {α : Type*} (s : Finset α) (B J : ℕ)
    (d : α → Fin J → Fin (2*B+1)) (energy : (Fin J → Fin (2*B+1)) → ℝ) :
    (s.image (fun v => energy (d v))).card ≤ (2*B+1)^J := by
  simpa using support_card s d energy

theorem detect_value {α β : Type*} [DecidableEq β] (s : Finset α) (d : α → β)
    (energy : β → ℝ) (I : Set ℝ) :
    (∃ v ∈ s, energy (d v) ∈ I) ↔ ∃ k ∈ s.image d, energy k ∈ I := by
  constructor
  · rintro ⟨v,hv,h⟩
    exact ⟨d v,Finset.mem_image_of_mem d hv,h⟩
  · rintro ⟨k,hk,h⟩
    obtain ⟨v,hv,rfl⟩ := Finset.mem_image.mp hk
    exact ⟨v,hv,h⟩

def bands (s : Finset ℝ) (eps : ℝ) : Set ℝ := ⋃ e ∈ s, Set.Icc (-e) (eps-e)

theorem covers_offset (s : Finset ℝ) (w eps : ℝ) :
    w ∈ bands s eps ↔ ∃ e ∈ s, 0 ≤ w+e ∧ w+e ≤ eps := by
  simp only [bands,Set.mem_iUnion, Set.mem_Icc, exists_prop]
  constructor <;> rintro ⟨e,he,h₁,h₂⟩ <;> exact ⟨e,he,by linarith,by linarith⟩

theorem band_volume (s : Finset ℝ) (eps : ℝ) :
    volume (bands s eps) ≤ s.card • ENNReal.ofReal eps := by
  unfold bands
  calc
    _ ≤ ∑ e ∈ s, volume (Set.Icc (-e) (eps-e)) := measure_biUnion_finset_le _ _
    _ = _ := by simp [Real.volume_Icc]

theorem uniform_necessary (s : Finset ℝ) (lo hi eps : ℝ)
    (h : Set.Icc lo hi ⊆ bands s eps) :
    ENNReal.ofReal (hi-lo) ≤ s.card • ENNReal.ofReal eps := by
  rw [← Real.volume_Icc]
  exact (measure_mono h).trans (band_volume s eps)

theorem displacement_envelope (u w e eps eta : ℝ) (h : |u-e| ≤ eta)
    (low : 0 ≤ w+u) (high : w+u ≤ eps) :
    -eta ≤ w+e ∧ w+e ≤ eps+eta := by
  obtain ⟨l,r⟩ := abs_le.mp h
  constructor <;> linarith

theorem lifted_band (u w e eps eta : ℝ) (h : |u-e| ≤ eta)
    (low : 0 ≤ w+u) (high : w+u ≤ eps) :
    w+eta ∈ Set.Icc (-e) (eps+2*eta-e) := by
  have hh := displacement_envelope u w e eps eta h low high
  constructor <;> linarith [hh.1,hh.2]

theorem high_box_capacity : (201:ℕ)^30 < 10^70 := by norm_num
theorem low_box_capacity : (20001:ℕ)^12 < 10^52 := by norm_num
theorem high_even_without_diff_cut : (401:ℕ)^30 < 10^79 := by norm_num
theorem low_even_without_diff_cut : (40001:ℕ)^12 < 10^56 := by norm_num

theorem forward_reverse_action (inst parent child : ℝ) :
    (inst-parent)-(inst-child)=child-parent := by ring

theorem rational_period_shift (q : ℝ) (r s n m : ℤ) :
    q*((r:ℝ)*(n+s)-(s:ℝ)*(m+r)) = q*((r:ℝ)*n-(s:ℝ)*m) := by
  ring


theorem diagonal_range (F : ℝ → ℝ → ℝ) (Q P r : ℝ) :
    Set.range (fun x : ℝ => F (x+(Q+r)) (x+(P+r))) = Set.range (fun x : ℝ => F (x+Q) (x+P)) := by
  ext y
  constructor
  · rintro ⟨x,rfl⟩
    refine ⟨x+r, ?_⟩
    change F (x+r+Q) (x+r+P) = F (x+(Q+r)) (x+(P+r))
    rw [show x+r+Q=x+(Q+r) by ring, show x+r+P=x+(P+r) by ring]
  · rintro ⟨x,rfl⟩
    refine ⟨x-r, ?_⟩
    change F (x-r+(Q+r)) (x-r+(P+r)) = F (x+Q) (x+P)
    rw [show x-r+(Q+r)=x+Q by ring,show x-r+(P+r)=x+P by ring]

def encodeDifference (B : ℕ) (d : ℤ) (h : -(B:ℤ) ≤ d ∧ d ≤ B) : Fin (2*B+1) :=
  ⟨(d+B).toNat,by omega⟩

theorem decode_difference (B : ℕ) (d : ℤ) (h : -(B:ℤ) ≤ d ∧ d ≤ B) :
    (((encodeDifference B d h).val:ℤ)-(B:ℤ))=d := by
  dsimp [encodeDifference]
  omega

theorem actual_capacity {α : Type*} (s : Finset α) (B J : ℕ) (d : α → Fin J → ℤ)
    (hb : ∀ v i, -(B:ℤ) ≤ d v i ∧ d v i ≤ B) (energy : (Fin J → ℤ) → ℝ) :
    (s.image (fun v => energy (d v))).card ≤ (2*B+1)^J := by
  let enc := fun v i => encodeDifference B (d v i) (hb v i)
  let mapped := fun k : Fin J → Fin (2*B+1) => energy (fun i => (k i).val-(B:ℤ))
  have h : (fun v => mapped (enc v)) = fun v => energy (d v) := by
    funext v;apply congrArg energy;funext i;exact decode_difference B _ _
  rw [←h];exact coordinate_capacity s B J enc mapped

theorem necessary_real (s : Finset ℝ) (lo hi eps : ℝ) (he : 0 ≤ eps)
    (h : Set.Icc lo hi ⊆ bands s eps) : hi-lo ≤ (s.card:ℝ)*eps := by
  have hh := uniform_necessary s lo hi eps h
  have h' : ENNReal.ofReal (hi-lo) ≤ ENNReal.ofReal ((s.card:ℝ)*eps) := by
    simpa [ENNReal.ofReal_mul (Nat.cast_nonneg _),nsmul_eq_mul] using hh
  exact (ENNReal.ofReal_le_ofReal_iff (mul_nonneg (Nat.cast_nonneg _) he)).mp h'

theorem high_box_misses (s : Finset ℝ) (hN : s.card ≤ 201^30) (lo : ℝ) :
    ¬ (Set.Icc lo (lo+1/(10:ℝ)^8) ⊆ bands s (1/(10:ℝ)^120)) := by
  intro h
  have h₁ := necessary_real s _ _ _ (by positivity) h
  have h₂ : (s.card:ℝ) ≤ (201:ℝ)^30 := by exact_mod_cast hN
  have h₃ := mul_le_mul_of_nonneg_right h₂ (by positivity : 0 ≤ 1/(10:ℝ)^120)
  norm_num at h₁ h₃
  linarith

theorem low_box_misses (s : Finset ℝ) (hN : s.card ≤ 20001^12) (lo : ℝ) :
    ¬ (Set.Icc lo (lo+1/(10:ℝ)^32) ⊆ bands s (1/(10:ℝ)^120)) := by
  intro h
  have h₁ := necessary_real s _ _ _ (by positivity) h
  have h₂ : (s.card:ℝ) ≤ (20001:ℝ)^12 := by exact_mod_cast hN
  have h₃ := mul_le_mul_of_nonneg_right h₂ (by positivity : 0 ≤ 1/(10:ℝ)^120)
  norm_num at h₁ h₃
  linarith


theorem rational_fiber (p r u v n m n' m' : ℤ) (hB : u*p+v*r=1)
    (h : r*m-p*n=r*m'-p*n') :
    ∃ t : ℤ, n-n'=r*t ∧ m-m'=p*t := by
  have h' : p*(n-n')=r*(m-m') := by linarith
  refine ⟨u*(m-m')+v*(n-n'), ?_, ?_⟩
  · calc
      _ = (u*p+v*r)*(n-n') := by rw [hB];ring
      _ = _ := by linear_combination u*h'
  · calc
      _ = (u*p+v*r)*(m-m') := by rw [hB];ring
      _ = _ := by linear_combination -v*h'

theorem narrow_box_separates (p r u v n m n' m' : ℤ) (hr : 0 < r)
    (hB : u*p+v*r=1) (hwidth : |n-n'| < r) (he : r*m-p*n=r*m'-p*n') :
    n=n' ∧ m=m' := by
  obtain ⟨t,h₁,h₂⟩ := rational_fiber p r u v n m n' m' hB he
  have hw := abs_lt.mp hwidth
  have ht : t=0 := by
    by_contra hne
    rcases lt_or_gt_of_ne hne with hn | hp
    · have ha : t ≤ -1 := by omega
      have hb := mul_le_mul_of_nonneg_left ha hr.le
      nlinarith [hw.1]
    · have ha : 1 ≤ t := by omega
      have hb := mul_le_mul_of_nonneg_left ha hr.le
      nlinarith [hw.2]
  rw [ht] at h₁ h₂
  constructor <;> linarith

#print axioms rational_fiber
#print axioms narrow_box_separates

#print axioms diagonal_range
#print axioms decode_difference
#print axioms actual_capacity
#print axioms necessary_real
#print axioms high_box_misses
#print axioms low_box_misses

#print axioms square_completion
#print axioms ground_minimum
#print axioms minimum_attained
#print axioms diagonal_shift
#print axioms all_orders_shift
#print axioms image_quotient
#print axioms support_card
#print axioms coordinate_capacity
#print axioms detect_value
#print axioms covers_offset
#print axioms band_volume
#print axioms uniform_necessary
#print axioms displacement_envelope
#print axioms lifted_band
#print axioms high_box_capacity
#print axioms low_box_capacity
#print axioms high_even_without_diff_cut
#print axioms low_even_without_diff_cut
#print axioms forward_reverse_action
#print axioms rational_period_shift
end
end FluxSpectrum
