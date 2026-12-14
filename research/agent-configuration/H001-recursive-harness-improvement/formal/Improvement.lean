/- Bounded self-modification. The state may contain both a task policy and an update rule. -/
namespace Improvement
variable {S I X : Type}

def step (train : S → Int) (propose : S → S) (s : S) : S :=
  if train s ≤ train (propose s) then propose s else s

def run (train : S → Int) (propose : S → S) (s : S) : Nat → S
  | 0 => s
  | n + 1 => step train propose (run train propose s n)

theorem train_step (train : S → Int) (propose : S → S) (s : S) :
    train s ≤ train (step train propose s) := by
  unfold step
  split
  · assumption
  · exact Int.le_refl _

theorem train_run (train : S → Int) (propose : S → S) (s : S) (n : Nat) :
    train s ≤ train (run train propose s n) := by
  induction n with
  | zero => exact Int.le_refl _
  | succ n ih => exact Int.le_trans ih (train_step train propose _)

theorem transfer_iff (train test : S → Int) :
    (∀ (propose : S → S) (s : S), test s ≤ test (step train propose s)) ↔
    (∀ a b, train a ≤ train b → test a ≤ test b) := by
  constructor
  · intro h a b hab
    have hm := h (fun _ => b) a
    simpa only [step, ite_eq_left hab] using hm
  · intro h propose s
    exact h _ _ (train_step train propose s)

theorem tied_scores (train test : S → Int)
    (mon : ∀ a b, train a ≤ train b → test a ≤ test b)
    (a b : S) (tie : train a = train b) : test a = test b :=
  Int.le_antisymm (mon a b (Int.le_of_eq tie)) (mon b a (Int.le_of_eq tie.symm))

theorem transfer_failure :
    ∃ (train test : Bool → Int) (edit : Bool → Bool) (s : Bool),
      train s < train (step train edit s) ∧ test (step train edit s) < test s := by
  exact ⟨fun b => if b then 1 else 0, fun b => if b then 0 else 1,
         fun _ => true, false, by decide⟩

def admits (emit : S → I → X) (gate : X → Prop) (s : S) (i : I) : Prop :=
  gate (emit s i)

theorem invariant (emit : S → I → X) (gate valid : X → Prop)
    (sound : ∀ x, gate x → valid x) (train : S → Int) (propose : S → S) (s : S)
    (n : Nat) (i : I) (accepted : admits emit gate (run train propose s n) i) :
    valid (emit (run train propose s n) i) :=
  sound _ accepted

theorem finite_ascent (v : Nat → Int) (hi : Int) (bounded : ∀ n, v n ≤ hi)
    (n : Nat) (rises : ∀ k, k < n → v k < v (k + 1)) :
    (n : Int) ≤ hi - v 0 := by
  have h : v 0 + (n : Int) ≤ v n := by
    induction n with
    | zero => simp
    | succ n ih =>
      have a := ih (fun k hk => rises k (Nat.lt_succ_of_lt hk))
      have b := rises n (Nat.lt_succ_self n)
      omega
  have c := bounded n
  omega

#print axioms train_step
#print axioms train_run
#print axioms transfer_iff
#print axioms tied_scores
#print axioms transfer_failure
#print axioms invariant
#print axioms finite_ascent
end Improvement
