import Choice

namespace H002
variable {M A S : Type}

/-- Uniqueness of the maximizing action on every menu is sufficient but unnecessary.
    It is enough that no other *offered profile* attains all the parent scores. -/
theorem forced_iff (ms : List M) (score : M → A → Int) (p copy : M → A)
    (offered : (M → A) → Prop) (available : offered copy)
    (copy_agrees : ∀ m ∈ ms, copy m = p m)
    (top : ∀ m ∈ ms, ∀ a, score m a ≤ score m (p m)) :
    (∀ q, offered q → (∀ r, offered r → assess ms score r ≤ assess ms score q) →
        ∀ m ∈ ms, q m = p m) ↔
    (∀ q, offered q → (∀ m ∈ ms, score m (q m) = score m (p m)) →
        ∀ m ∈ ms, q m = p m) := by
  constructor
  · intro all q hq equal
    apply all q hq
    intro r _
    have same : assess ms score q = assess ms score p :=
      (tied_exactly ms (fun i => score i (q i)) (fun i => score i (p i))
        (fun i hi => top i hi (q i))).mpr equal
    rw [same]
    exact self_ceiling ms score p r top
  · intro equal q hq wins
    exact equal q hq (selects_ties ms score p q copy top copy_agrees (wins copy available))

/-- A weak fitting comparison accepts a behaviorally identical successor even if its
    choices differ on other, unseen edit menus. -/
theorem neutral_adoption (ms : List M) (step : S → M → A → S) (s : S)
    (p q : M → A) (value : List S → Int)
    (same : ∀ m ∈ ms, q m = p m) :
    (if value (trajectory step p s ms) ≤ value (trajectory step q s ms) then q else p) = q := by
  rw [same_trajectory ms step p q same s]
  simp

#print axioms forced_iff
#print axioms neutral_adoption
end H002
