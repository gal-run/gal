import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Prod
/-
Which forces act on an agent? `Wish` holds the possible decisions, all equally likely. A person knows which one is wanted, and can put it to work in three ways:
tell the model, let the agent find it out while it works, or write it into a control. This file counts what the three give together, and what no information can replace.
-/
open Finset
variable {Wish Told Reply Enforced Question : Type*} [Fintype Wish] [DecidableEq Wish] [DecidableEq Told] [DecidableEq Reply] [DecidableEq Enforced]

/-- The limit of study 020, for anything that depends on the wish and leads to a result. -/
theorem limit {Given : Type*} [DecidableEq Given] (given : Wish → Given) (result : Given → Wish) : (univ.filter fun w => result (given w) = w).card ≤ (univ.image given).card := by
  refine card_le_card_of_injOn given (fun w _ => mem_image_of_mem _ (mem_univ w)) ?_
  intro v hv w hw e
  simp only [coe_filter, mem_univ, true_and, Set.mem_ofPred_eq] at hv hw
  rw [← hv, e, hw]

/-! ## Told and enforced -/

/-- A control may know something about the wish that the model was never told, because a person wrote it. What both know is multiplied, so their bits add up. -/
theorem told_and_enforced (told : Wish → Told) (enforced : Wish → Enforced) (model : Told → Wish) (control : Enforced → Wish → Wish) :
    (univ.filter fun w => control (enforced w) (model (told w)) = w).card ≤ (univ.image told).card * (univ.image enforced).card := by
  refine (limit (fun w => (told w, enforced w)) fun g => control g.2 (model g.1)).trans ?_
  rw [← card_product]
  refine card_le_card fun g hg => ?_
  obtain ⟨w, -, rfl⟩ := mem_image.1 hg
  exact mem_product.2 ⟨mem_image_of_mem _ (mem_univ w), mem_image_of_mem _ (mem_univ w)⟩

/-- They do add up: one part told and the other part enforced can make every decision right. -/
theorem they_do_add_up {A B : Type*} [Nonempty B] : ∃ (model : A → A × B) (control : B → A × B → A × B), ∀ w : A × B, control w.2 (model w.1) = w :=
  ⟨fun a => (a, Classical.arbitrary B), fun b g => (g.1, b), fun _ => rfl⟩

omit [DecidableEq Enforced] in
/-- A control that can only say no gives nothing at the first try, whatever it knows. -/
theorem saying_no_adds_nothing (told : Wish → Told) (enforced : Wish → Enforced) (model : Told → Wish) (allows : Enforced → Wish → Bool) :
    (univ.filter fun w => (if allows (enforced w) (model (told w)) then some (model (told w)) else none) = some w).card ≤ (univ.image told).card := by
  refine (card_le_card fun w hw => ?_).trans (limit told model)
  simp only [mem_filter, mem_univ, true_and] at hw ⊢
  split at hw
  · exact Option.some.inj hw
  · cases hw

/-! ## Found: the agent works in steps -/

/-- What the agent has seen after n steps. At each step it asks, given what it was told and has seen, and the world answers. A tool's output, a refused action and a person's reply are all answers. -/
def seen (ask : Told → List Reply → Question) (world : Wish → Question → Reply) (told : Wish → Told) (w : Wish) : ℕ → List Reply
  | 0 => []
  | n + 1 => world w (ask (told w) (seen ask world told w n)) :: seen ask world told w n

omit [Fintype Wish] [DecidableEq Wish] [DecidableEq Told] [DecidableEq Reply] in
theorem seen_length (ask : Told → List Reply → Question) (world : Wish → Question → Reply) (told : Wish → Told) (w : Wish) (n : ℕ) : (seen ask world told w n).length = n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [seen, ih]

omit [DecidableEq Wish] in
/-- After n steps with R possible answers each, what was told and seen distinguishes at most R^n times as many cases as what was told. -/
theorem each_step_adds_at_most_its_answer [Fintype Reply] (ask : Told → List Reply → Question) (world : Wish → Question → Reply) (told : Wish → Told) (n : ℕ) :
    (univ.image fun w => (told w, seen ask world told w n)).card ≤ (univ.image told).card * Fintype.card Reply ^ n := by
  induction n with
  | zero =>
    simp only [seen, pow_zero, mul_one]
    calc (univ.image fun w => (told w, ([] : List Reply))).card = ((univ.image told).image fun t => (t, ([] : List Reply))).card := by rw [image_image]; rfl
      _ ≤ (univ.image told).card := card_image_le
  | succ n ih =>
    have h : (univ.image fun w => (told w, seen ask world told w (n + 1))) ⊆
        ((univ.image fun w => (told w, seen ask world told w n)) ×ˢ (univ : Finset Reply)).image fun x => (x.1.1, x.2 :: x.1.2) := by
      intro x hx
      obtain ⟨w, -, rfl⟩ := mem_image.1 hx
      exact mem_image.2 ⟨((told w, seen ask world told w n), world w (ask (told w) (seen ask world told w n))),
        mem_product.2 ⟨mem_image_of_mem _ (mem_univ w), mem_univ _⟩, rfl⟩
    refine (card_le_card h).trans (card_image_le.trans ?_)
    rw [card_product, card_univ, pow_succ, ← mul_assoc]
    exact Nat.mul_le_mul_right _ ih

/-- The whole limit: told, found and enforced together. -/
theorem told_found_and_enforced [Fintype Reply] (told : Wish → Told) (enforced : Wish → Enforced) (ask : Told → List Reply → Question) (world : Wish → Question → Reply) (n : ℕ)
    (model : Told × List Reply → Wish) (control : Enforced → Wish → Wish) :
    (univ.filter fun w => control (enforced w) (model (told w, seen ask world told w n)) = w).card ≤ (univ.image told).card * Fintype.card Reply ^ n * (univ.image enforced).card :=
  (told_and_enforced (fun w => (told w, seen ask world told w n)) enforced model control).trans (Nat.mul_le_mul_right _ (each_step_adds_at_most_its_answer ask world told n))

/-- In bits: k needed, t told, b in each of n answers, e enforced. The chance is at most one in 2^(k - t - n b - e). -/
theorem the_bits_add_up [Fintype Reply] (told : Wish → Told) (enforced : Wish → Enforced) (ask : Told → List Reply → Question) (world : Wish → Question → Reply) (n k t b e : ℕ)
    (model : Told × List Reply → Wish) (control : Enforced → Wish → Wish) (hk : Fintype.card Wish = 2 ^ k) (ht : (univ.image told).card = 2 ^ t) (hb : Fintype.card Reply = 2 ^ b)
    (he : (univ.image enforced).card = 2 ^ e) (h : t + n * b + e ≤ k) :
    (univ.filter fun w => control (enforced w) (model (told w, seen ask world told w n)) = w).card * 2 ^ (k - (t + n * b + e)) ≤ Fintype.card Wish := by
  have l := told_found_and_enforced told enforced ask world n model control
  rw [ht, hb, he, ← pow_mul, ← pow_add, ← pow_add, Nat.mul_comm b n] at l
  calc _ ≤ 2 ^ (t + n * b + e) * 2 ^ (k - (t + n * b + e)) := Nat.mul_le_mul_right _ l
    _ = Fintype.card Wish := by rw [← pow_add, Nat.add_sub_cancel' h, hk]

/-- And the three can add up in full: one part told, one part found in one step, one part enforced, and every decision is right. -/
theorem all_three_can_add_up {A B C : Type*} [Nonempty A] [Nonempty B] [Nonempty C] : ∃ (ask : A → List B → Unit) (world : A × B × C → Unit → B) (model : A × List B → A × B × C) (control : C → A × B × C → A × B × C),
    ∀ w : A × B × C, control w.2.2 (model (w.1, seen ask world Prod.fst w 1)) = w :=
  ⟨fun _ _ => (), fun w _ => w.2.1, fun x => (x.1, x.2.headD (Classical.arbitrary B), Classical.arbitrary C), fun c g => (g.1, g.2.1, c), fun _ => rfl⟩

/-! ## Reach: what no information replaces -/

omit [Fintype Wish] [DecidableEq Wish] in
/-- An agent that can't do a thing doesn't do it, however much it knows. `reach` is what its tools can do and its controls permit. -/
theorem out_of_reach {Given : Type*} (reach : Set Wish) (given : Wish → Given) (result : Given → Wish) (within : ∀ g, result g ∈ reach) (w : Wish) (h : w ∉ reach) : result (given w) ≠ w :=
  fun e => h (e ▸ within _)

/-- And within reach the limit of information stays: neither of the two replaces the other. -/
theorem both_limits {Given : Type*} [DecidableEq Given] (reach : Finset Wish) (given : Wish → Given) (result : Given → Wish) (within : ∀ g, result g ∈ reach) :
    (univ.filter fun w => result (given w) = w).card ≤ min reach.card (univ.image given).card := by
  refine le_min (card_le_card fun w hw => ?_) (limit given result)
  simp only [mem_filter, mem_univ, true_and] at hw
  exact hw ▸ within _

/-! ## Are there more? A program around a model has only so many places to act. -/

/-- A run. At each step the harness makes the model's input from what happened so far, the model answers, and the harness turns the answer into what happens. It goes on for `steps`. -/
def run {Event Input Output : Type*} (input : List Event → Input) (model : Input → Output) (effect : List Event → Output → Event) : ℕ → List Event
  | 0 => []
  | n + 1 => let past := run input model effect n; effect past (model (input past)) :: past

/-- Four places are enough: what goes in, which model, what comes of its answer, and for how long. Two configurations that agree on the four, wherever the run comes, give the same run. -/
theorem four_places_are_enough {Event Input Output : Type*} (input input' : List Event → Input) (model model' : Input → Output) (effect effect' : List Event → Output → Event) (n n' : ℕ)
    (hi : ∀ p, input p = input' p) (hm : ∀ i, model i = model' i) (he : ∀ p o, effect p o = effect' p o) (hn : n = n') : run input model effect n = run input' model' effect' n' := by
  rw [funext hi, funext hm, funext fun p => funext (he p), hn]

/-- And none of the four follows from the others: each alone can change the run. -/
theorem none_of_the_four_is_spare :
    (∃ i i' : List Bool → Bool, run i id (fun _ o => o) 1 ≠ run i' id (fun _ o => o) 1) ∧
    (∃ m m' : Bool → Bool, run (fun _ => true) m (fun _ o => o) 1 ≠ run (fun _ => true) m' (fun _ o => o) 1) ∧
    (∃ e e' : List Bool → Bool → Bool, run (fun _ => true) id e 1 ≠ run (fun _ => true) id e' 1) ∧
    (∃ n n' : ℕ, run (fun _ : List Bool => true) id (fun _ o => o) n ≠ run (fun _ => true) id (fun _ o => o) n') :=
  ⟨⟨fun _ => true, fun _ => false, by simp [run]⟩, ⟨id, not, by simp [run]⟩, ⟨fun _ o => o, fun _ o => !o, by simp [run]⟩, ⟨0, 1, by simp [run]⟩⟩

#print axioms told_and_enforced
#print axioms they_do_add_up
#print axioms saying_no_adds_nothing
#print axioms told_found_and_enforced
#print axioms the_bits_add_up
#print axioms all_three_can_add_up
#print axioms out_of_reach
#print axioms both_limits
#print axioms four_places_are_enough
#print axioms none_of_the_four_is_spare
