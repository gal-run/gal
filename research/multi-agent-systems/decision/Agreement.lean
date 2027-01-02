import Std
namespace Agreement
-- One act. A required observation can be absent, favorable or adverse.
inductive Report where
  | absent | yes | veto
  deriving DecidableEq, Repr
open Report

def merge (a b : Report) : Report :=
  match a, b with
  | veto, _ | _, veto => veto
  | yes, _ | _, yes => yes
  | _, _ => absent

theorem commute (a b : Report) : merge a b = merge b a := by
  cases a <;> cases b <;> rfl
theorem associate (a b c : Report) : merge (merge a b) c = merge a (merge b c) := by
  cases a <;> cases b <;> cases c <;> rfl
theorem duplicate (a : Report) : merge a a = a := by cases a <;> rfl
theorem sticky (a : Report) : merge veto a = veto := by rfl

def current (epoch tag : Nat) (r : Report) : Report :=
  if epoch = tag then r else absent
def permit (owner : Bool) (a b : Report) : Bool :=
  owner && decide (a = yes) && decide (b = yes)
theorem exact (owner : Bool) (a b : Report) :
    permit owner a b = true ↔ owner = true ∧ a = yes ∧ b = yes := by
  simp [permit, and_assoc]
theorem noUpgrade (a b : Report) : permit false a b = false := by rfl
theorem objection (owner : Bool) (a b : Report) :
    permit owner (merge a veto) b = false := by
  rw [commute, sticky]; cases owner <;> rfl
theorem stale (epoch tag : Nat) (h : epoch ≠ tag) (r : Report) :
    current epoch tag r = absent := by simp [current, h]
theorem replaced (n : Nat) (a b : Report) :
    permit true (current (n+1) n a) (current (n+1) n b) = false := by
  simp [current, permit]
theorem success : permit true yes yes = true := by rfl
theorem incomplete (b : Report) : permit true absent b = false := by rfl

#print axioms commute
#print axioms associate
#print axioms duplicate
#print axioms sticky
#print axioms exact
#print axioms noUpgrade
#print axioms objection
#print axioms stale
#print axioms replaced
#print axioms success
#print axioms incomplete

def code : Report → Nat
 | absent => 0
 | yes => 1
 | veto => 2
def reports := [absent, yes, veto]
def rows : IO Unit := do
  for a in reports do
    for b in reports do
      IO.println s!"combine {code a} {code b} {code (merge a b)}"
      for own in [false, true] do
        for i in [0,1,2] do
          for j in [0,1,2] do
            let ok := permit own (current 1 i a) (current 1 j b)
            IO.println s!"case {own.toNat} {code a} {code b} {i} {j} {ok.toNat}"
#eval rows
end Agreement
