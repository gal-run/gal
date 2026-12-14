import Enforcement

/- Consecutive attempts on a fixed snapshot. A refusal consumes one attempt.
   None means no override. The count starts at zero, before the first refusal.
   A finite limit n permits an override at refusal n (or immediately for n = 0). -/
namespace Release.Retries

def released (limit : Option Nat) (passes : Bool) (prior : Nat) : Bool :=
  passes || match limit with
  | none => false
  | some n => decide (n ≤ prior + 1)

def Sound (limit : Option Nat) : Prop :=
  ∀ passes prior, released limit passes prior = true → passes = true

theorem finite_fails (n : Nat) :
    released (some n) false (n - 1) = true := by
  simp [released]
  omega

theorem sound_iff_no_override (limit : Option Nat) : Sound limit ↔ limit = none := by
  constructor
  · intro h
    cases limit with
    | none => rfl
    | some n => exact False.elim <| Bool.false_ne_true (h false (n - 1) (finite_fails n))
  · rintro rfl passes prior h
    simpa [released] using h

theorem early_agreement (n prior : Nat) (passes : Bool) (h : prior + 1 < n) :
    released (some n) passes prior = released none passes prior := by
  simp [released, Nat.not_le.mpr h]

end Release.Retries
