/- A relation permits partial observations and several states per observation.
   These results concern predicates. They imply no decision procedure for infinite sets. -/
namespace Observation
variable {O X : Type} (reach : O → X → Prop) (ok : X → Prop)

def robust (o : O) : Prop := ∀ x, reach o x → ok x
def safe (admit : O → Prop) : Prop := ∀ o x, admit o → reach o x → ok x

theorem greatest (admit : O → Prop) :
    safe reach ok admit ↔ ∀ o, admit o → robust reach ok o := by
  constructor
  · intro h o ha x hr
    exact h o x ha hr
  · intro h o x ha hr
    exact h o ha x hr

theorem refine {F : Type} (fine : F → X → Prop) (forget : F → O)
    (h : ∀ f x, fine f x → reach (forget f) x) (f : F) :
    robust reach ok (forget f) → robust fine ok f := by
  intro hsafe x hx
  exact hsafe x (h f x hx)

theorem exact_iff :
    (∃ admit : O → Prop, ∀ o x, reach o x → (admit o ↔ ok x)) ↔
    ∀ o x y, reach o x → reach o y → ok x → ok y := by
  constructor
  · rintro ⟨d, h⟩ o x y hx hy px
    exact (h o y hy).mp ((h o x hx).mpr px)
  · intro h
    refine ⟨robust reach ok, ?_⟩
    intro o x hx
    exact ⟨fun a => a x hx, fun px y hy => h o x y hx hy px⟩

/- A release may be forced by the host even if the gate refuses. The gate
   must cover every possible delivered state, including post-check changes. -/
def hostSafe (forced gate : O → Prop) : Prop :=
  safe reach ok (fun o => forced o ∨ gate o)

theorem host_iff (forced gate : O → Prop) :
    hostSafe reach ok forced gate ↔ safe reach ok forced ∧ safe reach ok gate := by
  constructor
  · intro h
    exact ⟨fun o x hf hx => h o x (.inl hf) hx, fun o x hg hx => h o x (.inr hg) hx⟩
  · rintro ⟨hf,hg⟩ o x (h|h) hx
    · exact hf o x h hx
    · exact hg o x h hx

theorem feasible_iff (forced : O → Prop) :
    (∃ gate, hostSafe reach ok forced gate) ↔ safe reach ok forced := by
  constructor
  · rintro ⟨g,h⟩
    exact ((host_iff reach ok forced g).mp h).1
  · intro hf
    exact ⟨robust reach ok, (host_iff reach ok forced _).mpr
      ⟨hf, fun _ x hg hx => hg x hx⟩⟩

end Observation
#print axioms Observation.greatest
#print axioms Observation.refine
#print axioms Observation.exact_iff
#print axioms Observation.host_iff
#print axioms Observation.feasible_iff
