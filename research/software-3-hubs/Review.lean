import Std

namespace Proposal
structure Input where
  pending : Bool
  maintainer : Bool
  other : Bool
  relevant : Bool
  conduct : Bool
  deriving Repr

def accept (x : Input) : Bool :=
  x.pending && x.maintainer && x.other && x.relevant && x.conduct

theorem required (x : Input) : accept x = true ↔
    x.pending = true ∧ x.maintainer = true ∧ x.other = true ∧
    x.relevant = true ∧ x.conduct = true := by
  simp [accept, and_assoc]

theorem succeeds : accept ⟨true,true,true,true,true⟩ = true := by decide

theorem distinct (x : Input) (same : x.other = false) : accept x = false := by
  simp [accept, same]

def next (x : Input) := x.pending && !(accept x)

theorem noSecond (x y : Input) (won : accept x = true) :
    accept { y with pending := next x } = false := by
  have closed : next x = false := by simp [next, won]
  simp [accept, closed]

def fits (size : Nat) := decide (size > 0 ∧ size ≤ 1000)
theorem boundaries : (fits 0, fits 1, fits 1000, fits 1001) =
    (false,true,true,false) := by decide

#print axioms required
#print axioms succeeds
#print axioms distinct
#print axioms noSecond
#print axioms boundaries

def cases := (List.range 32).map fun n =>
  let x : Input := ⟨n.testBit 4,n.testBit 3,n.testBit 2,n.testBit 1,n.testBit 0⟩
  String.intercalate " " ([x.pending,x.maintainer,x.other,x.relevant,x.conduct,accept x].map toString)
end Proposal

def main : IO Unit := do
  for line in Proposal.cases do IO.println line
