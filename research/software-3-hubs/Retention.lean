import Std

namespace Retention
def write (seen now : Nat) (sourceCurrent : Bool) := decide (seen = now) && sourceCurrent

theorem retry (n : Nat) : write n n true = true := by simp [write]
theorem changed (n : Nat) : write n n false = false := by simp [write]
theorem late (old now : Nat) (moved : old ≠ now) (s : Bool) :
    write old now s = false := by simp [write, moved]

structure Identity where
  team : Nat
  epoch : Nat
  draft : Nat
  deriving DecidableEq

theorem fresh (x : Identity) (n : Nat) (h : x.epoch ≠ n) :
    x ≠ {x with epoch := n} := by
  intro same
  exact h (congrArg Identity.epoch same)

def erased (committed temporary : Bool) := !committed && !temporary
theorem allCopies (a b : Bool) (ok : erased a b = true) : a = false ∧ b = false := by
  simpa [erased] using ok

def visible (xs : List Bool) := xs.map (fun live => if live then "current" else "superseded")
theorem history (xs : List Bool) : (visible xs).length = xs.length := by simp [visible]

def room (author total : Nat) := decide (author < 32 ∧ total < 512)
theorem limits : room 31 511 = true ∧ room 32 511 = false ∧ room 31 512 = false := by decide

#print axioms retry
#print axioms changed
#print axioms late
#print axioms fresh
#print axioms allCopies
#print axioms history
#print axioms limits
end Retention

def main : IO Unit := do
  for n in [0,1] do
    for s in [false,true] do
      IO.println s!"{n} {s} {Retention.write 0 n s}"
