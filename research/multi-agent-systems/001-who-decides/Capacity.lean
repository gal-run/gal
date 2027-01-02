/- Unit tasks, identical workers and a shared decision.
   Before the answer, each slot can serve only an independent task.
   Each later slot can serve either kind. There are no other constraints. -/
import Std
namespace Capacity

def feasible (a b early late : Nat) : Prop :=
  ∃ x : Nat, x ≤ a ∧ x ≤ early ∧ (a - x) + b ≤ late

theorem deadline (a b early late : Nat) :
    feasible a b early late ↔ a + b ≤ early + late ∧ b ≤ late := by
  constructor
  · rintro ⟨x, hx, he, hl⟩
    omega
  · rintro ⟨h, hb⟩
    exact ⟨min a early, by omega, by omega, by omega⟩

theorem greedy (a b early late : Nat) (h : feasible a b early late) :
    a - min a early + b ≤ late := by
  obtain ⟨x, hx, he, hl⟩ := h
  omega

theorem ticks (a b w d t : Nat) (h : d ≤ t) :
    feasible a b (w * d) (w * (t - d)) ↔ a + b ≤ w * t ∧ b ≤ w * (t - d) := by
  rw [deadline, ← Nat.left_distrib, Nat.add_sub_of_le h]

theorem noEarlyDecision (a b early : Nat) (h : 0 < b) :
    ¬ feasible a b early 0 := by
  rw [deadline]
  omega

theorem hold (a b late : Nat) : feasible a b 0 late ↔ a + b ≤ late := by
  rw [deadline]
  omega

theorem idleCannotHelp (a b early late : Nat) (h : feasible a b 0 late) :
    feasible a b early late := by
  rw [deadline] at *
  omega

def exampleRow (w : Nat) : List Nat :=
  [w, min 5 (4*w), max ((10+w-1)/w) (4+(5+w-1)/w), 4+(10+w-1)/w]

#print axioms deadline
#print axioms greedy
#print axioms ticks
#print axioms noEarlyDecision
#print axioms hold
#print axioms idleCannotHelp
#eval [1, 2, 4, 8].map exampleRow
end Capacity
