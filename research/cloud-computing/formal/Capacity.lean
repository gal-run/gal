import Std
set_option autoImplicit false

/- Study 001. Resource coordinates are natural numbers in a common unit
   on the eligible machines. A physically distinct bin occurs once. -/
namespace Capacity

abbrev Box := Nat × Nat

def add (a b : Box) : Box := (a.1 + b.1, a.2 + b.2)

def fits (a q : Box) : Bool := decide (q.1 ≤ a.1 ∧ q.2 ≤ a.2)

theorem criteria (a q : Box) : fits a q = true ↔ q.1 ≤ a.1 ∧ q.2 ≤ a.2 :=
  decide_eq_true_iff

def choose (eligible : Bool) (a : Box) : Box :=
  if eligible then a else (0, 0)

def answers (a b q : Box) (x y : Bool) : Bool × Bool × Bool :=
  (fits (add a b) q, fits (add (choose x a) (choose y b)) q,
   (x && fits a q) || (y && fits b q))

theorem order (a b q : Box) (x y : Bool) :
    let r := answers a b q x y
    (r.2.2 → r.2.1) ∧ (r.2.1 → r.1) := by
  cases x <;> cases y <;> simp [answers, choose, criteria, add] <;> omega

theorem rename (a b q : Box) (x y : Bool) :
    answers a b q x y = answers b a q y x := by
  simp [answers, add, Nat.add_comm, Bool.or_comm]

theorem fragmented : answers (2, 0) (0, 2) (2, 2) true true =
    (true, true, false) := by decide

theorem localEnough : answers (2, 2) (0, 0) (2, 2) true true =
    (true, true, true) := by decide

theorem incompatible : answers (0, 0) (2, 2) (2, 2) true false =
    (true, false, false) := by decide

-- The placement witness must survive a fresh claim at the real owner.
def afterClaim (a q : Box) : Box := (a.1 - q.1, a.2 - q.2)

theorem twoClaims (a q r : Box) (first : fits a q) :
    fits (afterClaim a q) r ↔ fits a (add q r) := by
  rw [criteria] at first
  rw [criteria, criteria]
  simp only [afterClaim, add]
  omega

def knownFree (fresh confirmed : Bool) (before returned : Nat) : Option Nat :=
  if fresh then some (if confirmed then before + returned else before) else none

theorem hold (a d : Nat) :
    knownFree true false a d = some a ∧ knownFree true true a d = some (a+d) ∧
    knownFree false true a d = none := by simp [knownFree]

-- A list contains the task lengths on one worker, in execution order.
def FitsTime (jobs : List Nat) (g t : Nat) : Prop :=
  jobs.sum + (jobs.length - 1) * g ≤ t

theorem worker (jobs : List Nat) (g t : Nat) (h : FitsTime jobs g t) :
    jobs.sum + jobs.length * g ≤ t + g := by
  unfold FitsTime at h
  cases jobs with
  | nil => simp
  | cons j js =>
    simp only [List.length_cons, Nat.add_sub_cancel] at h ⊢
    rw [Nat.succ_mul]
    omega

theorem fleet (xs : List (List Nat)) (g t : Nat)
    (h : ∀ jobs ∈ xs, FitsTime jobs g t) :
    (xs.map List.sum).sum + (xs.map List.length).sum * g ≤ xs.length * (t + g) := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have a := worker x g t (h x (by simp))
    have b := ih (fun j hj => h j (List.mem_cons_of_mem x hj))
    simp only [List.map_cons, List.sum_cons, List.length_cons]
    rw [Nat.add_mul, Nat.succ_mul]
    omega

theorem five (t : Nat) :
    (12 + 5 * 0 ≤ 2 * (t + 0) ↔ 6 ≤ t) ∧
    (12 + 5 * 1 ≤ 2 * (t + 1) ↔ 8 ≤ t) := by omega

theorem attain : FitsTime [2,2,2] 0 6 ∧ FitsTime [3,3] 0 6 ∧
    FitsTime [2,2,2] 1 8 ∧ FitsTime [3,3] 1 8 := by
  unfold FitsTime
  decide

theorem indivisible (a b t : Nat) (count : a + b = 3)
    (left : 2 * a ≤ t) (right : 2 * b ≤ t) : 4 ≤ t := by omega

-- Emit one decision per state, independently of the Python emitter.
def bit (v : Bool) : String := if v then "1" else "0"

def decisions : IO Unit := do
  for mask in [(true, false), (false, true), (true, true)] do
    let mut row := ""
    for c in [0:5] do
      for m in [0:5] do
        for d in [0:5] do
          for n in [0:5] do
            let (whole, valid, localFit) := answers (c,m) (d,n) (2,2) mask.1 mask.2
            row := row ++ bit whole ++ bit valid ++ bit localFit
    IO.println ("cases " ++ row)

#eval decisions
#print axioms criteria
#print axioms order
#print axioms rename
#print axioms fragmented
#print axioms localEnough
#print axioms incompatible
#print axioms twoClaims
#print axioms hold
#print axioms worker
#print axioms fleet
#print axioms five
#print axioms attain
#print axioms indivisible
end Capacity
