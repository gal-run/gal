/- An attempted event includes the concrete path, host state and candidate.
   A point may veto it only if it both participates and has effective authority.
   Conditional on the chosen placement, these relations are fixed. -/
namespace Placement
variable {W I O : Type} (good : W → Prop) (active : W → I → Prop) (see : W → I → O)

def released (admit : I → O → Prop) (w : W) : Prop :=
  ∀ i, active w i → admit i (see w i)

def exact (admit : I → O → Prop) : Prop :=
  ∀ w, released active see admit w ↔ good w

def required (i : I) (o : O) : Prop :=
  ∃ v, good v ∧ active v i ∧ see v i = o

def separates : Prop :=
  ∀ w, ¬good w → ∃ i, active w i ∧ ¬required good active see i (see w i)

theorem lower_bound (admit : I → O → Prop)
    (h : ∀ w, good w → released active see admit w) :
    ∀ i o, required good active see i o → admit i o := by
  rintro i o ⟨v, hv, ha, rfl⟩
  exact h v hv i ha

theorem canonical_exact (h : separates good active see) :
    exact good active see (required good active see) := by
  intro w
  constructor
  · intro hr
    apply Classical.byContradiction
    intro hn
    obtain ⟨i,ha,hrq⟩ := h w hn
    exact hrq (hr i ha)
  · intro hg i ha
    exact ⟨w, hg, ha, rfl⟩

theorem exact_iff_separates :
    (∃ admit, exact good active see admit) ↔ separates good active see := by
  constructor
  · rintro ⟨d,h⟩ w hw
    apply Classical.byContradiction
    intro hn
    apply hw
    apply (h w).mp
    intro i hi
    apply lower_bound good active see d (fun v => (h v).mpr) i (see w i)
    apply Classical.byContradiction
    intro he
    exact hn ⟨i,hi,he⟩
  · intro h
    exact ⟨required good active see, canonical_exact good active see h⟩

def agree (w : Bool × Bool) : Prop := w.1 = w.2
def every (_w : Bool × Bool) (_i : Bool) : Prop := True
def single (w : Bool × Bool) (i : Bool) : Bool := if i then w.1 else w.2
theorem split_fails : ¬ ∃ d, exact agree every single d := by
  intro h
  obtain ⟨i,_,hb⟩ := (exact_iff_separates agree every single).mp h (true,false) (by unfold agree; decide)
  cases i
  · exact hb ⟨(false,false), rfl, trivial, rfl⟩
  · exact hb ⟨(true,true), rfl, trivial, rfl⟩

theorem joint_succeeds : ∃ d, exact agree every (fun w _ => w) d := by
  refine ⟨fun _ w => agree w, ?_⟩
  intro w
  exact ⟨fun h => h true trivial, fun h _ _ => h⟩

/- A transferable yes is exactly forward preservation along all permitted changes. -/
theorem reuse_iff (change : W → W → Prop) :
    (∀ x y, change x y → good x → good y) ↔
    ∀ x, good x → ∀ y, change x y → good y :=
  ⟨fun h x hx y hxy => h x y hxy hx, fun h x y hxy hx => h x hx y hxy⟩

/- A trace can change state in response to refusals. Safety follows if
   each transition delivering an artifact is checked on its actual state. -/
inductive Run {S : Type} (step : S → S → Option W → Prop) : S → List W → Prop where
  | done {s} : Run step s []
  | silent {s s' xs} : step s s' none → Run step s' xs → Run step s xs
  | deliver {s s' w xs} : step s s' (some w) → Run step s' xs → Run step s (w::xs)

theorem trace_safe {S : Type} (step : S → S → Option W → Prop)
    (boundary : ∀ s t w, step s t (some w) → released active see (required good active see) w)
    (sep : separates good active see) {s : S} {xs : List W} (h : Run step s xs) :
    ∀ w, w ∈ xs → good w := by
  induction h with
  | done => intro w hw; cases hw
  | silent _ _ ih => exact ih
  | deliver hstep _ ih =>
    intro w hw
    cases hw with
    | head => exact (canonical_exact good active see sep _).mp (boundary _ _ _ hstep)
    | tail _ h => exact ih w h
end Placement
#print axioms Placement.lower_bound
#print axioms Placement.canonical_exact
#print axioms Placement.exact_iff_separates
#print axioms Placement.split_fails
#print axioms Placement.joint_succeeds
#print axioms Placement.reuse_iff
#print axioms Placement.trace_safe

namespace Placement
variable {W I O : Type} (good : W → Prop) (active : W → I → Prop) (see : W → I → O)

/- The selector may depend on the candidate and need not be deterministic.
   Use the same local acceptance sets even when the selected points change. -/
def acceptedBy (s : I → Prop) (w : W) : Prop :=
  ∀ i, s i → active w i → required good active see i (see w i)

theorem robust_selection (possible : W → (I → Prop) → Prop) :
    (∀ w s, possible w s → (acceptedBy good active see s w ↔ good w)) ↔
    (∀ w s, possible w s → ¬good w →
      ∃ i, s i ∧ active w i ∧ ¬required good active see i (see w i)) := by
  constructor
  · intro h w s hs hw
    apply Classical.byContradiction
    intro hn
    apply hw
    apply (h w s hs).mp
    intro i hi ha
    apply Classical.byContradiction
    intro hr
    exact hn ⟨i, hi, ha, hr⟩
  · intro h w s hs
    constructor
    · intro d
      apply Classical.byContradiction
      intro hw
      obtain ⟨i,hi,ha,hr⟩ := h w s hs hw
      exact hr (d i hi ha)
    · intro hw i _ ha
      exact ⟨w, hw, ha, rfl⟩
end Placement
#print axioms Placement.robust_selection
