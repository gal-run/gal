/-
Two workers with disjoint, non-transferable tasks.
Local capacities are p and q. Their sum is the whole budget.
x and y are demands during a fixed interval, in units of identical cost.
No overhead, stale grants, third participant, or release during a claim.
-/
import Std

namespace Division

def separate (x y p q : Nat) := min x p + min y q
def target (x y b : Nat) := min (x+y) b
def first (x y b : Nat) := min x b + min y (b - min x b)

theorem exact (x y b : Nat) : first x y b = target x y b := by
  unfold first target
  omega

theorem reverse (x y b : Nat) : first y x b = target x y b := by
  unfold first target
  omega

theorem bounded (x y p q : Nat) : separate x y p q ≤ target x y (p+q) := by
  unfold separate target
  omega

theorem shortfall (x y p q : Nat) :
    target x y (p+q) - separate x y p q ≤ max p q := by
  unfold separate target
  omega

theorem sharp (p q : Nat) :
    (target 0 (p+q) (p+q) - separate 0 (p+q) p q = p) ∧
    (target (p+q) 0 (p+q) - separate (p+q) 0 p q = q) := by
  unfold separate target
  omega

theorem balance (p q : Nat) :
    max ((p+q)/2) ((p+q)-(p+q)/2) ≤ max p q := by
  omega

theorem reconcile (x y p q : Nat) :
    let s := separate x y p q
    s + target (x - min x p) (y - min y q) (p + q - s) = target x y (p+q) := by
  simp only [separate, target]
  omega

-- Safety for all possible independent claims, including both arriving at once.
theorem sufficient_necessary (p q b : Nat) :
    (∀ x y : Nat, x ≤ p → y ≤ q → x+y ≤ b) ↔ p+q ≤ b := by
  constructor
  · intro h
    exact h p q (by omega) (by omega)
  · intros; omega

theorem lastUnit : ¬ (∀ x y : Nat, x ≤ 1 → y ≤ 1 → x+y ≤ 1) := by
  rw [sufficient_necessary]
  decide

def questions (same group : Bool) := if same && group then 1 else 2
theorem repeated (same : Bool) :
    questions same false - questions same true = (if same then 1 else 0) := by
  cases same <;> decide

def permits (current ready openForWork : Bool) (limit busy balance : Nat) :=
  current && ready && openForWork && decide (busy < limit) && decide (0 < balance)

theorem noDouble (limit busy : Nat) :
    permits true true true limit (busy+1) (1-1) = false := by
  simp [permits]

theorem stop (ready current : Bool) (limit busy b : Nat) :
    permits current ready false limit busy b = false := by
  simp [permits]

#print axioms exact
#print axioms reverse
#print axioms bounded
#print axioms shortfall
#print axioms sharp
#print axioms balance
#print axioms reconcile
#print axioms sufficient_necessary
#print axioms lastUnit
#print axioms repeated
#print axioms noDouble
#print axioms stop

def sample : IO Unit := do
  for b in [1:13] do
    for p in [:b+1] do
      for x in [:b+1] do
        for y in [:b+1] do
          IO.println s!"work {b} {p} {x} {y} {target x y b} {separate x y p (b-p)}"
  for x in [false,true] do
    for y in [false,true] do
      IO.println s!"ask {x} {y} {questions x y}"
      for z in [false,true] do
        for l in [:4] do
          for k in [:4] do
            for b in [:3] do
              IO.println s!"admit {x} {y} {z} {l} {k} {b} {permits x y z l k b}"
#eval sample
end Division
