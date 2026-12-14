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
