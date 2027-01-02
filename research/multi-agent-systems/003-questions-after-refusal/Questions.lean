/- Independent path specification. Each edge is a mandatory prerequisite.
   A path may use at most depth edges. Nodes in our finite ordered inputs
   point only to smaller indices, so the number of tasks bounds path length. -/
import Std
namespace Questions
variable (parents : Nat → List Nat) (refused : Nat → Bool)

def hasRefusal : Nat → Nat → Prop
| 0, v => refused v = true
| k+1, v => refused v = true ∨ ∃ p ∈ parents v, hasRefusal k p

def blocked : Nat → Nat → Bool
| 0, v => refused v
| k+1, v => refused v || (parents v).any (blocked k)

theorem correct (k v : Nat) :
    blocked parents refused k v = true ↔ hasRefusal parents refused k v := by
  induction k generalizing v with
  | zero => simp [blocked, hasRefusal]
  | succ n ih => simp [blocked, hasRefusal, List.any_eq_true, ih]

def offer (depth v : Nat) (pending : Bool) : Bool :=
  pending && !blocked parents refused depth v

theorem question (k v : Nat) (pending : Bool) :
    offer parents refused k v pending = true ↔
    pending = true ∧ ¬ hasRefusal parents refused k v := by
  rw [← correct]
  cases h : blocked parents refused k v <;> simp [offer, h]

theorem child (k v p : Nat) (edge : p ∈ parents v)
    (h : hasRefusal parents refused k p) :
    hasRefusal parents refused (k+1) v := by
  exact Or.inr ⟨p,edge,h⟩

theorem shared (k x y : Nat) (survivor : ¬hasRefusal parents refused k y) :
    (offer parents refused k x true || offer parents refused k y true) = true := by
  have hy := (question parents refused k y true).mpr ⟨rfl,survivor⟩
  simp [hy]
#print axioms correct
#print axioms question
#print axioms child
#print axioms shared

def sample : IO Unit := do
  for edges in [:64] do
    let pred := fun (i : Nat) =>
      (List.range i).filter (fun j => edges.testBit (i*(i-1)/2+j))
    for mask in [:16] do
      let mut denied := 0
      for v in [:4] do
        if blocked pred mask.testBit 4 v then
          denied := denied + 2^v
      IO.println s!"case {edges} {mask} {denied}"
#eval sample
end Questions
