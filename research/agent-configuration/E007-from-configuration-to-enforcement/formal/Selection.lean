/- A selector can choose any element of a nonempty family of candidate readings.
   No claim is made that the intended reading belongs to the family. -/
namespace Selection
variable {O X I : Type} (reach : O → X → Prop) (ok : I → X → Prop)
def valid (admit : O → Prop) : Prop :=
  ∀ o x i, admit o → reach o x → ok i x
def unanimous (o : O) : Prop := ∀ x i, reach o x → ok i x

theorem greatest (admit : O → Prop) :
    valid reach ok admit ↔ ∀ o, admit o → unanimous reach ok o := by
  constructor
  · intro h o ha x i hx
    exact h o x i ha hx
  · intro h o x i ha hx
    exact h o ha x i hx

theorem host_adviser (forced gate : O → Prop) :
    (∀ veto : O → Prop, valid reach ok (fun o => forced o ∨ (gate o ∧ ¬veto o))) ↔
    valid reach ok forced ∧ valid reach ok gate := by
  constructor
  · intro h
    have pass := h (fun _ => False)
    exact ⟨fun o x i hf hx => pass o x i (.inl hf) hx,
      fun o x i hg hx => pass o x i (.inr ⟨hg, id⟩) hx⟩
  · rintro ⟨f,g⟩ v o x i (hf|⟨hg,_⟩) hx
    · exact f o x i hf hx
    · exact g o x i hg hx

theorem common_exact_iff :
    (∃ gate : O → Prop, ∀ o x i, reach o x → (gate o ↔ ok i x)) ↔
    ∀ o x y i (j : I), reach o x → reach o y → ok i x → ok j y := by
  constructor
  · rintro ⟨d,h⟩ o x y i j hx hy px
    exact (h o y j hy).mp ((h o x i hx).mpr px)
  · intro h
    refine ⟨unanimous reach ok, ?_⟩
    intro o x i hx
    exact ⟨fun g => g x i hx, fun px y j hy => h o x y i j hx hy px⟩
end Selection
#print axioms Selection.greatest
#print axioms Selection.host_adviser
#print axioms Selection.common_exact_iff
