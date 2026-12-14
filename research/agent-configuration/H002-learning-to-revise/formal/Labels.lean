import Choice

namespace H002.Labels
variable {A : Type}

/-- One item per distinct delivery. Its weight already counts all observed occurrences. -/
def signed (w : Int) (good : Bool) : Int := if good then w else -w

def ceiling (w : Int) : Int := if 0 ≤ w then w else -w

theorem sharp (xs : List A) (w : A → Int) (y : A → Bool) :
    total xs (fun i => signed (w i) (y i)) ≤ total xs (fun i => ceiling (w i)) ∧
    total xs (fun i => ceiling (w i)) = total xs (fun i => signed (w i) (decide (0 ≤ w i))) ∧
    total xs (fun i => signed (w i) (decide (w i < 0))) ≤ total xs (fun i => signed (w i) (y i)) := by
  refine ⟨dominated xs _ _ ?_, ?_, dominated xs _ _ ?_⟩
  · intro i _
    simp only [signed, ceiling]
    split <;> split <;> omega
  · simp [signed, ceiling]
  · intro i _
    simp only [signed, decide_eq_true_eq]
    split <;> split <;> omega

theorem flip (w : Int) (y : Bool) : signed w (!y) - signed w y = -2 * signed w y := by
  cases y <;> simp [signed] <;> omega

def takeVal (p : A → Bool) (d : A → Int) (i : A) : Int := if p i then d i else 0

def count (xs : List A) (p : A → Bool) := total xs (takeVal p (fun _ => 1))

theorem shift (xs : List A) (p : A → Bool) (d : A → Int) (t : Int) :
    total xs (takeVal p (fun i => d i - t)) = total xs (takeVal p d) - t * count xs p := by
  induction xs with
  | nil => simp [total, count]
  | cons x xs ih =>
    unfold count at *
    simp only [total, ih, Int.mul_add]
    cases h : p x <;> simp [takeVal, h] <;> omega

/-- Optimality certificate for the at-most-b label budget.
    Pick all effects above the threshold, any needed ties and none below.
    Either the budget is saturated or the threshold is zero. -/
theorem best (xs : List A) (p q : A → Bool) (d : A → Int) (t b : Int)
    (price : 0 ≤ t) (size : count xs p ≤ b) (other : count xs q ≤ b)
    (tight : count xs p = b ∨ t = 0)
    (upper : ∀ i ∈ xs, p i = true → t ≤ d i)
    (lower : ∀ i ∈ xs, p i = false → d i ≤ t) :
    count xs p ≤ b ∧ total xs (takeVal q d) ≤ total xs (takeVal p d) := by
  refine ⟨size, ?_⟩
  have shifted := dominated xs (takeVal q (fun i => d i - t)) (takeVal p (fun i => d i - t)) (by
    intro i hi
    cases hp : p i with
    | false =>
      have h := lower i hi hp
      cases hq : q i <;> simp [takeVal,hp,hq] <;> omega
    | true =>
      have h := upper i hi hp
      cases hq : q i <;> simp [takeVal,hp,hq] <;> omega)
  rw [shift,shift] at shifted
  rcases tight with sat | free
  · have bound := Int.mul_le_mul_of_nonneg_left (show count xs q ≤ count xs p by omega) price
    omega
  · simp [free] at shifted
    exact shifted

#print axioms sharp
#print axioms flip
#print axioms shift
#print axioms best
end H002.Labels
