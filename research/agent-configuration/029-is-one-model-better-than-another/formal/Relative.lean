import Mathlib.Data.Fintype.Card
import Mathlib.Data.Finset.Card
import Mathlib.Data.Finset.SDiff
import Mathlib.Algebra.Order.Ring.Rat
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! What can be said about one model without its configuration, and when one model is better than another.
The step of an agent is that of study 023: `c h (model (g h))`. -/

namespace Relative

section Equivalence
variable {H X Y O : Type}

/-- One step of an agent. `g` is the guidance and `c` are the controls. -/
def step (g : H → X) (c : H → Y → O) (model : X → Y) (h : H) : O := c h (model (g h))

/-- For every agent and every other model there is a configuration with which the other model does the same. -/
theorem another_model_can_do_the_same (g : H → X) (c : H → Y → O) (model other : X → Y) :
    ∃ g' : H → X, ∃ c' : H → Y → O, ∀ h, step g' c' other h = step g c model h :=
  ⟨g, fun h _ => c h (model (g h)), fun _ => rfl⟩

/-- So no property of what an agent does belongs to its model: if one model shows it, every model can. -/
theorem no_property_belongs_to_the_model (P : (H → O) → Prop) (model other : X → Y)
    (h : ∃ g c, P (step g c model)) : ∃ g c, P (step g c other) := by
  obtain ⟨g, c, p⟩ := h
  obtain ⟨g', c', e⟩ := another_model_can_do_the_same g c model other
  exact ⟨g', c', by rwa [show step g' c' other = step g c model from funext e]⟩

/-- The same with guidance alone, if the other model says what it is told: `tell` puts an answer into the question. -/
theorem lines_are_enough (g : H → X) (c : H → Y → O) (model other : X → Y) (tell : Y → X → X)
    (repeats : ∀ y x, other (tell y x) = y) : ∃ g' : H → X, ∀ h, step g' c other h = step g c model h :=
  ⟨fun h => tell (model (g h)) (g h), fun h => by simp [step, repeats]⟩

/-- But a fixed configuration does tell two models apart, if they differ on a question that it asks. -/
theorem one_configuration_tells_them_apart (model other : X → Y) (x : X) (d : model x ≠ other x) :
    step (fun _ : Unit => x) (fun _ y => y) model ≠ step (fun _ : Unit => x) (fun _ y => y) other :=
  fun e => d (congrFun e ())

end Equivalence

section Order
variable {D : Type} [DecidableEq D]

/-- What a model gets right with a file: what it got right alone, and what the file states. -/
def told (A S : Finset D) : Finset D := A ∪ S

/-- If a model gets everything right that the other one does, no file for both puts the other one ahead. -/
theorem absolute {A B : Finset D} (h : B ⊆ A) (S : Finset D) : (told B S).card ≤ (told A S).card :=
  Finset.card_le_card (Finset.union_subset_union h (Finset.Subset.refl S))

/-- No file changes the lead by more than one for each line. -/
theorem a_line_moves_one (A B S : Finset D) : (told B S).card + A.card ≤ (told A S).card + B.card + S.card := by
  have a := Finset.card_union_le B S
  have b : A.card ≤ (told A S).card := Finset.card_le_card Finset.subset_union_left
  unfold told at *; omega

/-- So a file that puts the lower one ahead has at least as many lines as the lead, and one more. -/
theorem at_least_the_lead_and_one (A B S : Finset D) (h : (told A S).card < (told B S).card) :
    A.card + 1 ≤ B.card + S.card := by
  have := a_line_moves_one A B S; omega

/-- And if the lower one gets one decision right that the other gets wrong, a file of just this length exists. -/
theorem the_lead_and_one_is_enough (A B : Finset D) (lower : B.card ≤ A.card) (one : ∃ d, d ∈ B ∧ d ∉ A) :
    ∃ S : Finset D, S.card = A.card - B.card + 1 ∧ (told A S).card < (told B S).card := by
  obtain ⟨d, hb, ha⟩ := one
  have p : 0 < (B \ A).card := Finset.card_pos.mpr ⟨d, Finset.mem_sdiff.mpr ⟨hb, ha⟩⟩
  have e1 := Finset.card_sdiff_add_card_inter A B
  have e2 := Finset.card_sdiff_add_card_inter B A
  rw [Finset.inter_comm B A] at e2
  obtain ⟨S, sub, size⟩ := Finset.exists_subset_card_eq (show A.card - B.card + 1 ≤ (A \ B).card by omega)
  refine ⟨S, size, ?_⟩
  have inA : told A S = A := Finset.union_eq_left.mpr (sub.trans Finset.sdiff_subset)
  have apart : Disjoint B S := Finset.disjoint_left.mpr fun x hx hs => (Finset.mem_sdiff.mp (sub hs)).2 hx
  have inB : (told B S).card = B.card + S.card := Finset.card_union_of_disjoint apart
  rw [inA, inB]; omega

/-- The order of two models is absolute exactly if one gets everything right that the other does. -/
theorem absolute_iff (A B : Finset D) : (∀ S : Finset D, (told B S).card ≤ (told A S).card) ↔ B ⊆ A := by
  constructor
  · intro all d hb
    by_contra ha
    rcases Nat.lt_or_ge A.card B.card with l | l
    · have := all ∅; simp [told] at this; omega
    · obtain ⟨S, _, s⟩ := the_lead_and_one_is_enough A B l ⟨d, hb, ha⟩
      have := all S; omega
  · exact fun h S => absolute h S

/-- Of any number of models, each one that isn't contained in another is the first with some file that all get. -/
theorem each_can_be_first [Fintype D] {M : Type} (right : M → Finset D) (m : M)
    (free : ∀ n, n ≠ m → ¬ right m ⊆ right n) :
    ∃ S : Finset D, ∀ n, n ≠ m → (told (right n) S).card < (told (right m) S).card := by
  refine ⟨(right m)ᶜ, fun n hn => ?_⟩
  have full : told (right m) (right m)ᶜ = Finset.univ := Finset.union_compl _
  obtain ⟨d, hd, hn'⟩ := Finset.not_subset.mp (free n hn)
  rw [full]
  refine Finset.card_lt_card (Finset.ssubset_univ_iff.mpr fun e => ?_)
  have : d ∈ told (right n) (right m)ᶜ := e ▸ Finset.mem_univ d
  rcases Finset.mem_union.mp this with x | x
  · exact hn' x
  · exact (Finset.mem_compl.mp x) hd

/-- What a line is worth depends on the model that reads it: one decision for a model that didn't know, and nothing for one that did. -/
theorem worth_of_a_line (A : Finset D) (d : D) : (told A {d}).card = A.card + if d ∈ A then 0 else 1 := by
  unfold told
  split
  · next h => rw [Finset.union_eq_left.mpr (Finset.singleton_subset_iff.mpr h)]; rfl
  · next h => rw [Finset.card_union_of_disjoint (Finset.disjoint_singleton_right.mpr h)]; rfl

end Order

/-- Test 3. If the lower model has the smaller chance in a case, "it is right twice and the better one never" is no more likely than any pattern in which both are right once. -/
theorem no_more_often_than_a_mixed_pattern (p q : ℚ) (h0 : 0 ≤ p) (h : p ≤ q) (h1 : q ≤ 1) :
    p ^ 2 * (1 - q) ^ 2 ≤ p * (1 - p) * (q * (1 - q)) := by
  have a : p * (1 - q) ≤ q * (1 - p) := by linarith
  have b : 0 ≤ p * (1 - q) := mul_nonneg h0 (by linarith)
  calc p ^ 2 * (1 - q) ^ 2 = p * (1 - q) * (p * (1 - q)) := by ring
    _ ≤ p * (1 - q) * (q * (1 - p)) := mul_le_mul_of_nonneg_left a b
    _ = p * (1 - p) * (q * (1 - q)) := by ring

end Relative

#print axioms Relative.another_model_can_do_the_same
#print axioms Relative.no_property_belongs_to_the_model
#print axioms Relative.lines_are_enough
#print axioms Relative.one_configuration_tells_them_apart
#print axioms Relative.absolute
#print axioms Relative.a_line_moves_one
#print axioms Relative.at_least_the_lead_and_one
#print axioms Relative.the_lead_and_one_is_enough
#print axioms Relative.absolute_iff
#print axioms Relative.each_can_be_first
#print axioms Relative.worth_of_a_line
#print axioms Relative.no_more_often_than_a_mixed_pattern
