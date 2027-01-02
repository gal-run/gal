/-
  Closed choices only. A trusted host pin h, saved preference s and optional
  proposal p use 0 = absent, 1 = first place, 2 = default place. No health or capacity claim.
  Concurrency applies to one coordinated plan with 1..8 interactive workers.
-/
import Std
namespace TeamSettings

def location (h s p : Nat) : Nat :=
  let chosen := if h ≠ 0 then h else if s ≠ 0 then s else 2
  if (s = 0 ∨ chosen = s) ∧ (p = 0 ∨ chosen = p) then chosen else 0

theorem host (h s p : Nat) (hh : h ≠ 0) (ok : location h s p ≠ 0) : location h s p = h := by
  unfold location at *
  simp only [ite_eq_left hh] at *
  split <;> simp_all

theorem saved (h s p : Nat) (hs : s ≠ 0) (ok : location h s p ≠ 0) : location h s p = s := by
  unfold location at *
  simp only [hs, false_or] at *
  split <;> simp_all

theorem refuse (h s p : Nat) (hh : h ≠ 0) (hs : s ≠ 0) (diff : h ≠ s) :
    location h s p = 0 := by simp [location,hh,hs,diff]

theorem model (h s p : Nat) (ok : location h s p ≠ 0) : location h s p = location h s 0 := by
  unfold location at *
  simp only [true_or, and_true] at *
  split <;> simp_all

theorem requested (s : Nat) (hs : s > 0) : location 0 s 0 = s := by
  simp [location, Nat.ne_of_gt hs]

def width (user plan : Nat) (serial : Bool) : Nat :=
  if serial then 1 else min user plan

theorem bounded (u p : Nat) (s : Bool) (a : 0 < u) (b : 0 < p) :
    1 ≤ width u p s ∧ width u p s ≤ u ∧ width u p s ≤ p := by
  cases s <;> simp [width] <;> omega

theorem limit (u p : Nat) : width u p true = 1 := by rfl

#print axioms host
#print axioms saved
#print axioms refuse
#print axioms model
#print axioms requested
#print axioms bounded
#print axioms limit

def casesForTest : IO Unit := do
  for h in [:3] do
    for s in [:3] do
      for p in [:3] do
        IO.println s!"route {h} {s} {p} {location h s p}"
  for u in [1:9] do
    for p in [1:17] do
      for b in [false,true] do
        IO.println s!"width {u} {p} {b.toNat} {width u p b}"
#eval casesForTest
end TeamSettings
