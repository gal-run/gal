import Std
namespace Hub

structure Bound where
  records : Bool
  exportable : Bool
  erasable : Bool
  drained : Bool

def admit (b : Bound) :=
  b.drained && (!b.records || (b.exportable && b.erasable))

theorem existing (b : Bound) (data : b.records = true) (ok : admit b = true) :
    b.exportable = true ∧ b.erasable = true := by
  simp [admit, data] at ok
  exact ok.2

theorem drained (b : Bound) (ok : admit b = true) : b.drained = true := by
  exact (Bool.and_eq_true_iff.mp ok).1

theorem before : admit ⟨false,false,false,true⟩ = true := by decide
theorem after : admit ⟨true,false,false,true⟩ = false := by decide
theorem compatible : admit ⟨true,true,true,true⟩ = true := by decide
theorem inFlight (b : Bound) (h : b.drained = false) : admit b = false := by simp [admit, h]

#print axioms existing
#print axioms drained
#print axioms before
#print axioms after
#print axioms compatible
#print axioms inFlight

def table := (List.range 16).map fun i =>
  let b : Bound := ⟨i.testBit 3, i.testBit 2, i.testBit 1, i.testBit 0⟩
  String.intercalate " " ([b.records,b.exportable,b.erasable,b.drained,admit b].map toString)
end Hub

def main : IO Unit := do
  for line in Hub.table do IO.println line
