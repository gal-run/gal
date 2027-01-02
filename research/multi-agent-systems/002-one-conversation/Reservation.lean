/- The loss of early and late places, relative to any feasible deadline.
   Every unit of assigned work consumes one place. The decision is fixed.
   The definition on the left counts actual early assignments. -/
import Std

namespace Reservation

def fits (a b e l u v z : Nat) : Prop :=
  ∃ x : Nat, x ≤ a ∧ x + u ≤ e ∧ a - x + b + v ≤ l + z

def loss (a b e l u v : Nat) : Nat :=
  max (u + v - (e + l - (a + b))) (v - (l - b))

theorem boundary (a b e l u v z : Nat) (he : u ≤ e) (_hl : v ≤ l) :
    fits a b e l u v z ↔ a + b + u + v ≤ e + l + z ∧ b + v ≤ l + z := by
  constructor
  · rintro ⟨x,hx,hu,hv⟩
    omega
  · rintro ⟨hs,hp⟩
    exact ⟨min a (e-u),by omega,by omega,by omega⟩

theorem onTime (a b e l u v : Nat) (he : u ≤ e) (hl : v ≤ l) :
    fits a b e l u v 0 ↔ a + b + u + v ≤ e + l ∧ b + v ≤ l := by
  simpa using boundary a b e l u v 0 he hl

theorem slots (a b e l u v z : Nat) (he : u ≤ e) (hl : v ≤ l)
    (h : fits a b e l 0 0 0) :
    fits a b e l u v z ↔ loss a b e l u v ≤ z := by
  obtain ⟨x,hx,hxx,hb⟩ := h
  rw [boundary a b e l u v z he hl]
  unfold loss
  omega

def ticks (s w : Nat) : Nat := (s + w - 1) / w

theorem ceiling (s w n : Nat) (hw : 0 < w) : ticks s w ≤ n ↔ s ≤ n*w := by
  unfold ticks
  rw [← Nat.lt_succ_iff, Nat.div_lt_iff_lt_mul hw, Nat.succ_mul]
  omega

theorem delay (a b e l u v n w : Nat) (he : u ≤ e) (hl : v ≤ l)
    (h : fits a b e l 0 0 0) (hw : 0 < w) :
    fits a b e l u v (n*w) ↔ ticks (loss a b e l u v) w ≤ n := by
  rw [slots a b e l u v (n*w) he hl h, ceiling _ w n hw]

theorem early (a b e l u : Nat) (he : u ≤ e) (h : fits a b e l 0 0 0) :
    fits a b e l u 0 0 ↔ u ≤ e+l-(a+b) := by
  obtain ⟨x,hx,hxx,hb⟩ := h
  rw [onTime a b e l u 0 he (Nat.zero_le _)]
  omega

theorem sameCount :
    fits 3 4 4 4 1 0 0 ∧ ¬ fits 3 4 4 4 0 1 0 := by
  constructor
  · exact ⟨3,by decide,by decide,by decide⟩
  · rintro ⟨x,_,_,h⟩
    omega

#print axioms boundary
#print axioms onTime
#print axioms slots
#print axioms ceiling
#print axioms delay
#print axioms early
#print axioms sameCount

def samples : IO Unit := do
  for (a,b,w,d,t) in [(3,4,2,2,4),(5,5,2,4,7),(6,5,2,4,7),(0,3,1,0,3),(10,10,1,8,20)] do
    for u in [0,1,d,d*w] do
      for v in [0,1,(t-d)*w] do
        if u ≤ d*w ∧ v ≤ (t-d)*w then
          let more := ticks (loss a b (d*w) ((t-d)*w) u v) w
          IO.println s!"case {a} {b} {w} {d} {t} {u} {v} {more}"
#eval samples
end Reservation
