import Std

/- Observability of a binary question on an arbitrary population. No computability
   assumption. The sufficient direction can use a classical decision. -/
theorem possible_iff {X V : Type} (view : X → V) (truth : X → Bool) :
    (∃ g : V → Bool, ∀ x, g (view x) = truth x) ↔
    (∀ a b, view a = view b → truth a = truth b) := by
  classical
  constructor
  · rintro ⟨g, h⟩ a b eq
    rw [← h a, ← h b, eq]
  · intro h
    refine ⟨fun v => decide (∃ a, view a = v ∧ truth a = true), ?_⟩
    intro x
    cases hx : truth x with
    | false =>
      have no : ¬∃ a, view a = view x ∧ truth a = true := by
        rintro ⟨a, ha, ht⟩
        have same := h a x ha
        simp [ht, hx] at same
      exact decide_eq_false no
    | true => exact decide_eq_true ⟨x, rfl, hx⟩

/- More information preserves the existence of an exact rule. -/
theorem refinement {X V W : Type} (view : X → V) (extra : X → W)
    (truth : X → Bool) (g : V → Bool) (ok : ∀ x, g (view x) = truth x) :
    ∃ h : V × W → Bool, ∀ x, h (view x, extra x) = truth x :=
  ⟨fun p => g p.1, ok⟩

/- On opposite labels and a common observation a forced binary prediction misses
   exactly one. This holds pointwise for any fixed seed independent of the case. -/
def miss (p y : Bool) : Nat := if p = y then 0 else 1
theorem opposite (p : Bool) : miss p false + miss p true = 1 := by
  cases p <;> decide

/-- Losing a finding in a view makes the two original reports indistinguishable. -/
theorem silence (keep : Nat → Bool) (line : Nat) (off : keep line = false) :
    [line].filter keep = ([] : List Nat).filter keep := by simp [off]

/-- With P passes at the start and Q at the end the difference is gains less losses. -/
theorem paired (kept gained lost : Nat) :
    ((kept : Int) + gained) - (kept + lost) = (gained : Int) - lost := by omega

/-- The numbers refer to one assessment and permission at the instant of use.
    Distinct numbers are assumed to name distinct inputs. -/
structure Subject where
  target : Nat
  caller : Nat
  rule : Nat
deriving DecidableEq
def current (a b : Subject) (permitted : Bool) : Bool :=
  decide (a = b) && permitted

theorem changed_caller (a b : Subject) (p : Bool) (h : a.caller ≠ b.caller) :
    current a b p = false := by
  have ne : a ≠ b := fun e => h (congrArg Subject.caller e)
  simp [current,ne]

theorem revoked (a b : Subject) : current a b false = false := by simp [current]
theorem unchanged (a : Subject) : current a a true = true := by simp [current]
theorem never_relax (suggest : Bool) : (false && suggest) = false := by rfl

/-- Repeated delivery with the same trial id contributes no second trial. -/
def remember (id : Nat) (s : List Nat) := if id ∈ s then s else id :: s
theorem replay (id : Nat) (s : List Nat) : remember id (remember id s) = remember id s := by
  by_cases h : id ∈ s <;> simp [remember,h]

#print axioms possible_iff
#print axioms refinement
#print axioms opposite
#print axioms silence
#print axioms paired
#print axioms changed_caller
#print axioms revoked
#print axioms unchanged
#print axioms never_relax
#print axioms replay
