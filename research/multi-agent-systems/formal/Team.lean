/- The worker queue and the human decision queue consume different resources.
   A caller serializes claims and supplies fresh dependency and identity checks. -/
import Std
namespace Team

structure Policy where
  workers : Nat
  questions : Nat
  pause : Bool
  review : Bool

def width (p : Policy) : Nat := if p.pause || p.review then min p.workers 1 else p.workers
def threshold (p : Policy) : Nat := if p.pause || p.review then min p.questions 1 else p.questions

def places (p : Policy) (busy pending : Nat) (closed : Bool) : Nat :=
  if closed = true ∨ threshold p ≤ pending then 0 else width p - busy

theorem threshold_closed (p : Policy) (b q : Nat) (c : Bool) (h : threshold p ≤ q) :
    places p b q c = 0 := by simp [places, h]

theorem pause_wait (p : Policy) (b q : Nat) (h : p.pause = true) (hq : 0 < q) :
    places p b q false = 0 := by
  apply threshold_closed
  simp [threshold, h]
  omega

theorem closed (p : Policy) (b q : Nat) : places p b q true = 0 := by simp [places]

theorem independent (p : Policy) (b q : Nat) (h : q < threshold p) :
    places p b q false = width p - b := by simp [places, Nat.not_le_of_gt h]

theorem bound (p : Policy) (b q : Nat) (c : Bool) (h : 0 < places p b q c) :
    b + places p b q c ≤ p.workers := by
  have a : places p b q c ≤ width p - b := by unfold places; split <;> omega
  have w : width p ≤ p.workers := by unfold width; split <;> omega
  omega

inductive Task where
  | ready | claimed (owner : Nat) | parked | finished
  deriving DecidableEq

def take (t : Task) (owner : Nat) : Task := if t = .ready then .claimed owner else t
theorem unique (t : Task) (a b : Nat) : take (take t a) b = take t a := by
  cases t <;> simp [take]

def accepted (t : Task) (worker : Nat) : Prop := t = .claimed worker
theorem exclusive (a b : Nat) (h : a ≠ b) : ¬ accepted (take .ready a) b := by
  simp [take, accepted, h]

-- A reply covers only that decision within its original scope. Refusal never grants work.
def release (sameScope sameFacts fromLead refused : Bool) : Bool :=
  sameScope && sameFacts && fromLead && !refused

theorem release_iff (s f l r : Bool) :
    release s f l r = true ↔ s = true ∧ f = true ∧ l = true ∧ r = false := by
  simp [release, and_assoc]

#print axioms threshold_closed
#print axioms pause_wait
#print axioms closed
#print axioms independent
#print axioms bound
#print axioms unique
#print axioms exclusive
#print axioms release_iff

def vectors : IO Unit := do
  for w in [1,2,4] do
    for k in [1,2,4] do
      for b in [0,1,2,4] do
        for q in [0,1,2,4] do
          for p in [false,true] do
            for r in [false,true] do
              for c in [false,true] do
                let n := places ⟨w,k,p,r⟩ b q c
                IO.println s!"slots {w} {k} {b} {q} {p} {r} {c} {n}"
  for s in [false,true] do
    for f in [false,true] do
      for l in [false,true] do
        for r in [false,true] do
          IO.println s!"release {s} {f} {l} {r} {release s f l r}"
#eval vectors
end Team
