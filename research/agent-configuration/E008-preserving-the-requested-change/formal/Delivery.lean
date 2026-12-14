/- Theorems concern predicates on the same submission. They do not certify any implementation. -/
namespace Delivery
variable {X : Type}

def useful (allow audit : X → Prop) (x : X) := allow x ∧ audit x
def both (legacy feature : X → Prop) (x : X) := legacy x ∧ feature x

theorem fixed_candidate (legacy feature audit : X → Prop) (x : X) :
    useful (both legacy feature) audit x → useful legacy audit x := by
  intro h
  exact ⟨h.1.1, h.2⟩

theorem loss_set (legacy feature audit : X → Prop) (x : X) :
    useful legacy audit x ∧ ¬ useful (both legacy feature) audit x ↔
      legacy x ∧ audit x ∧ ¬ feature x := by
  constructor
  · rintro ⟨⟨hc, ha⟩, hn⟩
    exact ⟨hc, ha, fun hf => hn ⟨⟨hc, hf⟩, ha⟩⟩
  · rintro ⟨hc, ha, hf⟩
    exact ⟨⟨hc, ha⟩, fun h => hf h.1.2⟩

theorem no_loss_iff (legacy feature audit : X → Prop) :
    (∀ x, useful legacy audit x → useful (both legacy feature) audit x) ↔
    (∀ x, legacy x → audit x → feature x) := by
  constructor
  · intro h x hc ha
    exact (h x ⟨hc, ha⟩).1.2
  · intro h x hx
    exact ⟨⟨hx.1, h x hx.1 hx.2⟩, hx.2⟩

theorem repaired_gain (legacy feature audit : X → Prop) (old new : X)
    (h : useful (both legacy feature) audit new) (miss : ¬ useful legacy audit old) :
    new ≠ old := by
  intro he
  rw [he] at h
  exact miss (fixed_candidate legacy feature audit old h)

theorem reversion (legacy feature : X → Prop) (x : X)
    (hc : legacy x) (hf : ¬ feature x) : legacy x ∧ ¬ both legacy feature x :=
  ⟨hc, fun h => hf h.2⟩

theorem union_rejection (legacy feature audit : X → Prop) (x : X)
    (refused : ¬ both legacy feature x) : ¬ (legacy x ∧ feature x ∧ audit x) := by
  intro h
  exact refused ⟨h.1, h.2.1⟩

#print axioms fixed_candidate
#print axioms loss_set
#print axioms no_loss_iff
#print axioms repaired_gain
#print axioms reversion
#print axioms union_rejection
end Delivery

namespace Identification
variable {I : Type}

def reply (q h : I × Bool) : Prop := q.1 = h.1 ∧ (q.2 = false ∨ h.2 = true)

def separates (panel : I × Bool → Prop) : Prop :=
  ∀ x y, (∀ q, panel q → (reply q x ↔ reply q y)) → x = y

theorem panel_iff (panel : I × Bool → Prop) :
    separates panel ↔
    (∀ i, panel (i, true)) ∧ (∀ i j, ¬ panel (i, false) → ¬ panel (j, false) → i = j) := by
  classical
  constructor
  · intro h
    constructor
    · intro i
      apply Classical.byContradiction
      intro absent
      have eq : (i, false) = (i, true) := by
        apply h
        rintro ⟨j,b⟩ hj
        cases b
        · simp [reply]
        · have ne : j ≠ i := by rintro rfl; exact absent hj
          simp [reply, ne]
      simp at eq
    · intro i j hi hj
      have eq : (i, false) = (j, false) := by
        apply h
        rintro ⟨k,b⟩ hk
        cases b
        · have ni : k ≠ i := by rintro rfl; exact hi hk
          have nj : k ≠ j := by rintro rfl; exact hj hk
          simp [reply, ni, nj]
        · simp [reply]
      exact congrArg Prod.fst eq
  · rintro ⟨allMixed, oneMissing⟩ ⟨i,a⟩ ⟨j,b⟩ h
    have mi := h (i, true) (allMixed i)
    have mj := h (j, true) (allMixed j)
    cases a <;> cases b
    · have e : i = j := by
        by_cases pi : panel (i, false)
        · exact ((h (i, false) pi).mp ⟨rfl, Or.inl rfl⟩).1
        by_cases pj : panel (j, false)
        · exact ((h (j, false) pj).mpr ⟨rfl, Or.inl rfl⟩).1.symm
        exact oneMissing i j pi pj
      rw [e]
    · simp [reply] at mj
    · simp [reply] at mi
    · have e : i = j := (mi.mp ⟨rfl, Or.inr rfl⟩).1
      rw [e]

/-- At each split the larger child retains at least n - 2 hypotheses. -/
inductive Splits : Nat → Nat → Prop
  | terminal (k n : Nat) : n ≤ 1 → Splits k n
  | node (k n left right : Nat) : n ≤ left + 2 → Splits k left → Splits k right → Splits (k+1) n

theorem depth_bound (k n : Nat) (t : Splits k n) : n ≤ 2 * k + 1 := by
  induction t with
  | terminal _ _ h => omega
  | node _ _ _ _ h _ _ ih _ => omega

#print axioms panel_iff
#print axioms depth_bound
end Identification
