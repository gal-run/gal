import Std

set_option autoImplicit false
namespace Order

-- Eliminate position from the specification. Every named request contributes
-- its chosen cost and score once, including zeros for omitted requests.
variable {R I : Type}

private theorem sameSum (f : R → Nat) {xs ys : List R} (h : xs.Perm ys) :
    (xs.map f).sum = (ys.map f).sum := by
  induction h with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap a b _ => simp only [List.map_cons, List.sum_cons]; omega
  | trans _ _ ab bc => exact ab.trans bc

theorem unchanged (xs ys : List R) (perm : xs.Perm ys)
    (debit : I → R → Nat) (score : R → Nat) :
    (∀ i, (xs.map (debit i)).sum = (ys.map (debit i)).sum) ∧
    (xs.map score).sum = (ys.map score).sum := by
  exact ⟨fun i => sameSum (debit i) perm, sameSum score perm⟩

-- A coordinate is encoded by how far it fell from its initial clipped value.
def digit (room used future : Nat) := min room future - min (room-used) future

theorem range (room used past future : Nat) (valid : used ≤ room)
    (possible : used ≤ past) : digit room used future < min past future + 1 := by
  unfold digit
  omega

theorem recover (room used future : Nat) :
    min room future - digit room used future = min (room-used) future := by
  unfold digit
  omega

-- Adjoin one digit to an existing code. These are mathematical integers.
theorem appendBound (r d x n : Nat) (hd : d < r) (hx : x < n) :
    x*r + d < n*r := by
  have le := Nat.mul_le_mul_right r hx
  rw [Nat.succ_mul] at le
  omega

theorem appendUnique (r d e x y : Nat) (hd : d < r) (he : e < r)
    (same : x*r + d = y*r + e) : x = y ∧ d = e := by
  have eq : x = y := by
    rcases Nat.lt_trichotomy x y with lt | eq | gt
    · have := appendBound r d x y hd lt
      omega
    · exact eq
    · have := appendBound r e y x he gt
      omega
  subst y
  exact ⟨rfl, Nat.add_left_cancel same⟩

theorem forRooms (states per actual bound limit : Nat)
    (count : actual ≤ states + 1) (perRoom : per ≤ bound)
    (cert : bound * (states+1) ≤ limit) :
    per * actual ≤ limit :=
  Nat.le_trans (Nat.mul_le_mul perRoom count) cert

theorem productCheck (w r limit : Nat) (pos : 0 < w) :
    r ≤ limit / w ↔ w*r ≤ limit := by
  rw [Nat.le_div_iff_mul_le pos, Nat.mul_comm]

theorem conservative (past future cap : Nat)
    (passed : min (min cap past) (min cap future) + 1 ≤ cap) :
    min (min cap past) (min cap future) = min past future := by omega

#print axioms unchanged
#print axioms range
#print axioms recover
#print axioms appendBound
#print axioms appendUnique
#print axioms forRooms
#print axioms productCheck
#print axioms conservative
end Order
