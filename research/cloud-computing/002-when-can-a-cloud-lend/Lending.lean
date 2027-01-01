import Std
set_option autoImplicit false

/- A single physical provider. Capacity and the owner's maximum apply throughout
   the horizon. A borrower cannot be reduced before the end of that horizon. -/
namespace Lending

def Legal (d : Nat → Nat) (x p g : Nat) : Prop :=
  d 0 = x ∧ (∀ t, d t ≤ p) ∧ ∀ t, d (t+1) ≤ d t + g

def upper (x p g t : Nat) : Nat := min p (x + t * g)
def budget (c x p g h : Nat) : Nat := c - upper x p g h
def Safe (c x p g h b : Nat) : Prop :=
  ∀ d : Nat → Nat, Legal d x p g → ∀ t, t ≤ h → d t + b ≤ c

theorem reaches (x p g : Nat) (init : x ≤ p) :
    Legal (upper x p g) x p g := by
  unfold Legal upper
  refine ⟨by rw [Nat.zero_mul]; omega, fun _ => by omega, ?_⟩
  intro t
  rw [Nat.succ_mul]
  omega

theorem bounded (d : Nat → Nat) (x p g : Nat) (ok : Legal d x p g)
    (t : Nat) : d t ≤ upper x p g t := by
  have cap := ok.2.1 t
  unfold upper
  suffices d t ≤ x + t * g from by omega
  clear cap
  induction t with
  | zero => simp [ok.1]
  | succ t ih =>
    rw [Nat.succ_mul]
    have step := ok.2.2 t
    omega

theorem delay (c x p g h k : Nat) (later : h ≤ k) :
    budget c x p g k ≤ budget c x p g h := by
  have le := Nat.mul_le_mul_right g later
  unfold budget upper
  omega

theorem exactLimit (c x p g h b : Nat) (init : x ≤ p) (feasible : p ≤ c) :
    Safe c x p g h b ↔ b ≤ budget c x p g h := by
  unfold budget
  have cap : upper x p g h ≤ c := by unfold upper; omega
  constructor
  · intro s
    have reached := s _ (reaches x p g init) h (by omega)
    omega
  · intro bound d ok t ht
    have atT := bounded d x p g ok t
    have tm := Nat.mul_le_mul_right g ht
    unfold upper at *
    omega

theorem oneExtra (c x p g h : Nat) (init : x ≤ p) (feasible : p ≤ c) :
    ¬ Safe c x p g h (budget c x p g h + 1) := by
  rw [exactLimit c x p g h _ init feasible]
  omega

theorem constant (c x p h : Nat) (init : x ≤ p) :
    budget c x p 0 h = c - x := by
  simp only [budget, upper, Nat.mul_zero]
  omega

theorem atPeak (c p g h : Nat) :
    budget c p p g h = c - p := by
  unfold budget upper
  omega

-- k includes every loan that may still be active. A conflicting old claim
-- falsifies the premise, even when the new loan would otherwise be zero.
theorem debit (c x p g h k b : Nat) (init : x ≤ p) (feasible : p ≤ c)
    (held : k ≤ budget c x p g h) :
    Safe c x p g h (k + b) ↔ b ≤ budget c x p g h - k := by
  rw [exactLimit c x p g h _ init feasible]
  omega

theorem onePlace (b : Nat) (h : b > 0) : b - 1 + 1 ≤ b ∧ b - 1 + 1 + 1 > b := by
  omega

-- With fresh data, full use of the loan and owner demand x at the start.
theorem slack (c x p g h : Nat) (init : x ≤ p) (feasible : p ≤ c) :
    c - (x + budget c x p g h) = min (p - x) (h * g) := by
  unfold budget upper
  omega

theorem target (c idle : Nat) (inside : idle ≤ c) :
    95 * c ≤ 100 * (c - idle) ↔ 20 * idle ≤ c := by omega

theorem twoHosts (a b i j : Nat) (ra : i ≤ a) (rb : j ≤ b) :
    95 * (a+b) ≤ 100 * ((a-i)+(b-j)) ↔ 20 * (i+j) ≤ a+b := by omega

theorem boundary :
    budget 24 3 8 1 1 = 20 ∧ budget 24 3 8 1 2 = 19 ∧
    95 * 48 ≤ 100 * 46 ∧ ¬ 95 * 48 ≤ 100 * 44 := by decide

theorem cannotPool (n : Nat) (fitsA : n ≤ 24) : n < 40 := by omega

-- Derived after the enumeration. This characterizes the joint target for
-- every positive horizon in the two-provider example.
theorem jointRegion (x y h : Nat) (hx : x ≤ 8) (hy : y ≤ 8) (hh : 0 < h) :
    let n := budget 24 x 8 1 h + budget 24 y 8 1 h
    (40 ≤ n ∧ 95 * 48 ≤ 100 * (x + y + n)) ↔ h = 1 ∧ x + y ≤ 6 := by
  simp only [budget, upper, Nat.mul_one]
  omega

theorem noOffset (claim used other credited : Nat) (excess : claim ≤ used)
    (short : credited < other) :
    min claim used + min other credited < claim + other := by omega

-- Derive decisions by searching all candidate amounts at the attainable peak.
def reference (x h : Nat) : Nat :=
  ((List.range 25).filter (fun n => decide (upper x 8 1 h + n ≤ 24))).foldl max 0

def emit : IO Unit := do
  for h in [1,2,4,8] do
    for x in [0:9] do
      let a := reference x h
      for y in [0:9] do
        let b := reference y h
        for dual in [false, true] do
          let slots := if dual then a + b else a
          let busy := x + y + slots
          let ok := decide (40 ≤ slots ∧ 20 * (48 - busy) ≤ 48)
          IO.println s!"row {h} {x} {y} {if dual then "AB" else "A"} {slots} {busy} {ok}"

#eval emit
#print axioms reaches
#print axioms bounded
#print axioms delay
#print axioms exactLimit
#print axioms oneExtra
#print axioms constant
#print axioms atPeak
#print axioms debit
#print axioms onePlace
#print axioms slack
#print axioms target
#print axioms twoHosts
#print axioms boundary
#print axioms cannotPool
#print axioms jointRegion
#print axioms noOffset
end Lending
