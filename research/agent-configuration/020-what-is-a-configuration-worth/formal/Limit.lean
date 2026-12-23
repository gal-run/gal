import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Fintype.Card
/-
P = 2^(-m). `Wish` holds the possible decisions, all equally likely. `received w` is what the agent gets when `w` was wanted. An agent answers with a decision.
With N decisions and M different things received, m = log₂ N - log₂ M, so 2^(-m) = M / N. We count the decisions that come out right: at most M, and some agent reaches M.
-/
open Finset
variable {Wish Received : Type*} [Fintype Wish] [DecidableEq Wish] [DecidableEq Received]

/-- The decisions that this agent gets right. -/
def right (received : Wish → Received) (agent : Received → Wish) : Finset Wish := univ.filter fun w => agent (received w) = w

/-- The limit. No agent gets more decisions right than there are different things that it can receive. -/
theorem limit (received : Wish → Received) (agent : Received → Wish) : (right received agent).card ≤ (univ.image received).card := by
  refine card_le_card_of_injOn received (fun w _ => mem_image_of_mem _ (mem_univ w)) ?_
  intro v hv w hw e
  simp only [right, coe_filter, mem_univ, true_and, Set.mem_ofPred_eq] at hv hw
  rw [← hv, e, hw]

/-- Some agent reaches it. -/
theorem limit_is_reached [Nonempty Wish] (received : Wish → Received) : ∃ agent, (right received agent).card = (univ.image received).card := by
  classical
  let agent : Received → Wish := fun x => if h : ∃ w, received w = x then h.choose else Classical.arbitrary Wish
  have back : ∀ x ∈ univ.image received, received (agent x) = x := by
    intro x hx
    obtain ⟨w, _, hw⟩ := mem_image.1 hx
    have h : ∃ w, received w = x := ⟨w, hw⟩
    simp only [agent, h, dite_true]
    exact h.choose_spec
  refine ⟨agent, le_antisymm (limit received agent) (card_le_card_of_injOn agent (fun x hx => ?_) fun x hx y hy e => ?_)⟩
  · simp only [right, coe_filter, mem_univ, true_and, Set.mem_ofPred_eq]
    rw [back x hx]
  · rw [← back x hx, e, back y hy]

/-- With 2^k decisions and 2^r things received, at most 2^r come out right: one in 2^(k - r). Every missing bit halves the chance. -/
theorem every_missing_bit_halves (received : Wish → Received) (agent : Received → Wish) (k r : ℕ) (needed : Fintype.card Wish = 2 ^ k) (arrived : (univ.image received).card = 2 ^ r) (h : r ≤ k) :
    (right received agent).card * 2 ^ (k - r) ≤ Fintype.card Wish := by
  calc (right received agent).card * 2 ^ (k - r) ≤ 2 ^ r * 2 ^ (k - r) := Nat.mul_le_mul_right _ (arrived ▸ limit received agent)
    _ = Fintype.card Wish := by rw [← pow_add, Nat.add_sub_cancel' h, needed]

omit [DecidableEq Wish] in
/-- Nothing that is lost comes back: a further step on the way can only lower the limit. -/
theorem no_step_brings_it_back {Later : Type*} [DecidableEq Later] (received : Wish → Received) (step : Received → Later) : (univ.image (step ∘ received)).card ≤ (univ.image received).card := by
  rw [← image_image]
  exact card_image_le

/-- With several tries, the limit grows with their number and no faster. -/
theorem several_tries (received : Wish → Received) (tries : ℕ) (agent : Fin tries → Received → Wish) :
    (univ.filter fun w => ∃ i, agent i (received w) = w).card ≤ tries * (univ.image received).card := by
  have h : (univ.filter fun w => ∃ i, agent i (received w) = w) ⊆ univ.biUnion fun i => right received (agent i) := by
    intro w hw
    simpa [right] using hw
  refine (card_le_card h).trans (card_biUnion_le.trans ?_)
  refine (sum_le_sum fun i _ => limit received (agent i)).trans ?_
  simp

/-- Decisions that aren't equally likely, with their chances as whole numbers over a common total. `best x` is at least the weight of every decision that leads to `x`. Then no agent is right more often than all the `best x` together. -/
theorem limit_when_not_equally_likely (received : Wish → Received) (agent : Received → Wish) (weight : Wish → ℕ) (best : Received → ℕ) (h : ∀ w, weight w ≤ best (received w)) :
    ∑ w ∈ right received agent, weight w ≤ ∑ x ∈ univ.image received, best x := by
  have inj : Set.InjOn received (right received agent) := by
    intro v hv w hw e
    simp only [right, coe_filter, mem_univ, true_and, Set.mem_ofPred_eq] at hv hw
    rw [← hv, e, hw]
  calc ∑ w ∈ right received agent, weight w ≤ ∑ w ∈ right received agent, best (received w) := sum_le_sum fun w _ => h w
    _ = ∑ x ∈ (right received agent).image received, best x := (sum_image inj).symm
    _ ≤ ∑ x ∈ univ.image received, best x := sum_le_sum_of_subset (image_subset_image (subset_univ _))

#print axioms limit
#print axioms limit_is_reached
#print axioms every_missing_bit_halves
#print axioms no_step_brings_it_back
#print axioms several_tries
#print axioms limit_when_not_equally_likely
