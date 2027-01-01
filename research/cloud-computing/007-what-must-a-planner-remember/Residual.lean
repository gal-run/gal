import Std

set_option autoImplicit false
namespace Residual

-- A realization picks at most one allowed debit per request.
inductive Realizes : List (List Nat) → Nat → Prop where
  | empty : Realizes [] 0
  | skip {opts rest n} : Realizes rest n → Realizes (opts :: rest) n
  | take {opts rest n d} : d ∈ opts → Realizes rest n → Realizes (opts :: rest) (d+n)

def largest : List Nat → Nat
  | [] => 0
  | d :: ds => max d (largest ds)

def bound : List (List Nat) → Nat
  | [] => 0
  | opts :: rest => largest opts + bound rest

theorem optionLe {d : Nat} {xs : List Nat} (h : d ∈ xs) : d ≤ largest xs := by
  induction xs with
  | nil => simp at h
  | cons a xs ih =>
    rcases List.mem_cons.mp h with rfl | tail
    · exact Nat.le_max_left _ _
    · exact Nat.le_trans (ih tail) (Nat.le_max_right _ _)

theorem upper {xs : List (List Nat)} {n : Nat} (h : Realizes xs n) :
    n ≤ bound xs := by
  induction h with
  | empty => exact Nat.le_refl 0
  | skip _ ih => rw [bound]; omega
  | take head _ ih => exact Nat.add_le_add (optionLe head) ih

-- Every suffix bounded by b sees the same feasible set after clipping.
theorem fits (room need b : Nat) (safe : need ≤ b) :
    need ≤ room ↔ need ≤ min room b := by omega

variable {I P S : Type}

def Fits (cost room : I → Nat) := ∀ i, cost i ≤ room i

theorem indistinguishable (a b future d : I → Nat)
    (same : ∀ i, min (a i) (future i) = min (b i) (future i))
    (safe : ∀ i, d i ≤ future i) : Fits d a ↔ Fits d b := by
  unfold Fits
  apply forall_congr'
  intro i
  rw [fits (a i) _ _ (safe i), same i, ← fits (b i) _ _ (safe i)]

-- Each representative is an achievable prefix. Every possible prefix has a
-- representative at least as good. The suffix menu is common to all prefixes.
theorem optimum (room : P → I → Nat) (cost : S → I → Nat) (future : I → Nat)
    (score : P → Nat) (more : S → Nat) (kept : P → Prop)
    (safe : ∀ s i, cost s i ≤ future i)
    (cover : ∀ p, ∃ q, kept q ∧ score p ≤ score q ∧
      ∀ i, min (room p i) (future i) = min (room q i) (future i))
    (target : Nat) :
    (∃ p s, Fits (cost s) (room p) ∧ target ≤ score p + more s) ↔
    ∃ p s, kept p ∧ Fits (cost s) (room p) ∧ target ≤ score p + more s := by
  constructor
  · rintro ⟨p,s,ok,high⟩
    obtain ⟨q,hq,better,eq⟩ := cover p
    exact ⟨q,s,hq,(indistinguishable _ _ _ _ eq (safe s)).mp ok,
           Nat.le_trans high (Nat.add_le_add_right better _)⟩
  · rintro ⟨p,s,_,ok,high⟩
    exact ⟨p,s,ok,high⟩

-- The next charge x can be zero (skip). Equivalence survives the step.
theorem successor (a b x largestNow rest : Nat)
    (same : min a (largestNow + rest) = min b (largestNow + rest))
    (hx : x ≤ largestNow) :
    (x ≤ a ↔ x ≤ b) ∧ min (a-x) rest = min (b-x) rest := by omega

-- Compute bounds backwards, starting from zero. Do not add until it fits.
def addCap (cap x y : Nat) := if x > cap-y then cap else x+y

theorem saturate (cap x y : Nat) (hy : y ≤ cap) :
    addCap cap x y = min cap (x+y) := by
  unfold addCap
  split <;> omega

theorem accumulate (cap x y : Nat) :
    addCap cap x (min cap y) = min cap (x+y) := by
  rw [saturate _ _ _ (Nat.min_le_left _ _)]
  omega

theorem machine (room cap b : Nat) (h : room ≤ cap) :
    min room (min cap b) = min room b := by omega

-- Lowering a valid bound by just one can destroy equivalence.
theorem tooSmall (k : Nat) : min k k = min (k+1) k ∧
    ¬ (k+1 ≤ k) ∧ k+1 ≤ k+1 := by omega

-- Two requests compete for one place at each site. x denotes a number
-- attainable by selecting one representative at each of x distinct sites.
theorem paired (sites common : Nat) :
    (min sites common ≤ sites ∧ min sites common ≤ common) ∧
    ∀ x, x ≤ sites → x ≤ common → x ≤ min sites common := by
  constructor
  · exact ⟨Nat.min_le_left _ _, Nat.min_le_right _ _⟩
  · intro x hs hc
    omega

#print axioms optionLe
#print axioms upper
#print axioms fits
#print axioms indistinguishable
#print axioms optimum
#print axioms successor
#print axioms saturate
#print axioms accumulate
#print axioms machine
#print axioms tooSmall
#print axioms paired
end Residual
