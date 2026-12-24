/- What comes back with a consequence, and what a question costs. See README.md. Lean 4.36.0 with Mathlib, no axioms of our own. -/
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Finset.Max
import Mathlib.Tactic

open Finset

namespace Tries

/-- Some different numbers have at least the sum of the first ones. -/
theorem smallest_sum (s : Finset ℕ) : ∑ i ∈ range s.card, i ≤ ∑ i ∈ s, i := by
  induction s using Finset.induction_on_max with
  | empty => simp
  | insert a s ha ih =>
    have fresh : a ∉ s := fun h => lt_irrefl a (ha a h)
    have small : s.card ≤ a := by
      simpa using card_le_card (fun x hx => mem_range.2 (ha x hx) : s ⊆ range a)
    rw [card_insert_of_notMem fresh, sum_range_succ, sum_insert fresh]
    omega

variable {Wish : Type*}

/-- An agent that only hears "no" learns nothing but that it goes on. So its tries are a list that is fixed before, and `first w` is where `w` stands in it. -/
def IsFirst (tries : ℕ → Wish) (first : Wish → ℕ) : Prop := ∀ w, tries (first w) = w ∧ ∀ k < first w, tries k ≠ w

/-- **A bare no.** Over all `N` wishes, the tries together are at least `N (N + 1) / 2`, whatever the agent is. So on average it needs `(N + 1) / 2`. -/
theorem a_bare_no [Fintype Wish] (tries : ℕ → Wish) (first : Wish → ℕ) (h : IsFirst tries first) :
    Fintype.card Wish * (Fintype.card Wish + 1) ≤ 2 * ∑ w, (first w + 1) := by
  classical
  have different : Function.Injective first := fun a b e => by rw [← (h a).1, ← (h b).1, e]
  have least := smallest_sum (univ.image first)
  rw [card_image_of_injective _ different, sum_image (fun a _ b _ e => different e), card_univ] at least
  have total := Finset.sum_range_id_mul_two (Fintype.card Wish)
  rw [sum_add_distrib, sum_const, card_univ, smul_eq_mul, mul_one]
  rcases Nat.eq_zero_or_pos (Fintype.card Wish) with zero | pos
  · simp [zero]
  · obtain ⟨n, hn⟩ := Nat.exists_eq_succ_of_ne_zero pos.ne'
    rw [hn] at total least ⊢
    simp only [Nat.succ_eq_add_one, Nat.add_sub_cancel] at total ⊢
    nlinarith

/-- And some agent needs no more: it goes through a list of all wishes. -/
theorem a_bare_no_is_reached (N : ℕ) (pos : 0 < N) :
    ∃ (tries : ℕ → Fin N) (first : Fin N → ℕ), IsFirst tries first ∧ 2 * ∑ w, (first w + 1) = N * (N + 1) := by
  refine ⟨fun k => ⟨k % N, Nat.mod_lt k pos⟩, fun w => w, fun w => ⟨Fin.ext (Nat.mod_eq_of_lt w.2), fun k hk e => ?_⟩, ?_⟩
  · have := congrArg Fin.val e
    simp only [Nat.mod_eq_of_lt (hk.trans w.2)] at this
    exact absurd this hk.ne
  · have total := Finset.sum_range_id_mul_two N
    rw [Fin.sum_univ_eq_sum_range (fun i => i + 1) N, sum_add_distrib, sum_const, card_range, smul_eq_mul, mul_one]
    obtain ⟨n, rfl⟩ := Nat.exists_eq_succ_of_ne_zero pos.ne'
    simp only [Nat.succ_eq_add_one, Nat.add_sub_cancel] at total ⊢
    nlinarith

/-- **A consequence that says what is wanted.** One for each decision, and the second try is right, however many there are. -/
theorem says_what_is_wanted {Decision Option : Type*} [DecidableEq Option] (wish guess : Decision → Option) (said : Decision → Option)
    (honest : ∀ d, guess d ≠ wish d → said d = wish d) : (fun d => if guess d = wish d then guess d else said d) = wish := by
  funext d
  by_cases h : guess d = wish d
  · simp [h]
  · simp [h, honest d h]

/-- **Bits that come back.** After an answer with `R` possible contents, the second try is right for at most `R` wishes. With `2 ^ r` contents and `2 ^ m` wishes that is `2 ^ (r - m)`. -/
theorem bits_that_come_back {Answer : Type*} [Fintype Wish] [DecidableEq Wish] [Fintype Answer] (answer : Wish → Answer) (second : Answer → Wish) :
    (univ.filter fun w => second (answer w) = w).card ≤ Fintype.card Answer := by
  classical
  calc _ ≤ (univ.image second).card := card_le_card fun w hw => mem_image.2 ⟨answer w, mem_univ _, (mem_filter.1 hw).2⟩
    _ ≤ _ := card_image_le

/-- **The whole transcript with every question.** With `b` tokens at the start and `d` more after each step, `n` questions have `n b + d n (n - 1) / 2` tokens. -/
theorem whole_transcript (b d n : ℕ) : 2 * ∑ i ∈ range n, (b + d * i) = 2 * n * b + d * (n * (n - 1)) := by
  rw [sum_add_distrib, sum_const, card_range, smul_eq_mul, ← mul_sum, mul_add, ← Finset.sum_range_id_mul_two]
  ring

/-- **Only what the step needs.** If no question has more than `c` tokens, all together have at most `n c`. -/
theorem only_what_it_needs (size : ℕ → ℕ) (c n : ℕ) (bounded : ∀ i < n, size i ≤ c) : ∑ i ∈ range n, size i ≤ n * c := by
  simpa using sum_le_card_nsmul (range n) size c fun i hi => bounded i (mem_range.1 hi)

/-- So for every factor `F` there is a length from which the whole transcript costs more than `F` times as much. -/
theorem every_factor_is_passed (b d c F : ℕ) (grows : 0 < d) : ∃ N, ∀ n ≥ N, F * (n * c) < ∑ i ∈ range n, (b + d * i) := by
  refine ⟨2 * F * c + 2, fun n hn => ?_⟩
  have total := whole_transcript b d n
  obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
  simp only [Nat.add_sub_cancel] at total
  have large : 2 * F * c + 1 ≤ d * k := by nlinarith
  nlinarith [Nat.mul_le_mul_left (k + 1) large, Nat.zero_le (2 * (k + 1) * b)]

/-- When to ask anew. Step `i` costs `extra i` more in the old question than in a new one, and a new one costs `c` once. Whoever goes on until the extra has
reached `c`, at step `k`, and then asks anew, pays at most twice what they would pay if they knew how many steps `T` are left, and one step more. -/
theorem when_to_ask_anew (extra : ℕ → ℕ) (c m k T : ℕ) (small : ∀ i, extra i ≤ m) (reached : c ≤ ∑ i ∈ range k, extra i)
    (first : ∀ j < k, ∑ i ∈ range j, extra i < c) :
    (if T < k then ∑ i ∈ range T, extra i else ∑ i ∈ range k, extra i + c) ≤ 2 * min (∑ i ∈ range T, extra i) c + m := by
  split
  · rename_i h; have := first T h; omega
  · rename_i h
    have more : ∑ i ∈ range k, extra i ≤ ∑ i ∈ range T, extra i := sum_le_sum_of_subset (range_subset_range.2 (not_lt.1 h))
    have most : ∑ i ∈ range k, extra i ≤ c + m := by
      cases k with
      | zero => simp at reached ⊢
      | succ j => rw [sum_range_succ]; have := first j (Nat.lt_succ_self j); have := small j; omega
    omega

/-- Without the rule there is no such bound: whoever always goes on passes every multiple of the best. -/
theorem always_going_on (c F : ℕ) : ∃ T, F * min (∑ _i ∈ range T, 1) c < ∑ _i ∈ range T, 1 := by
  refine ⟨F * c + 1, ?_⟩; simp only [sum_const, card_range, smul_eq_mul, mul_one]
  exact Nat.lt_succ_of_le (Nat.mul_le_mul_left F (min_le_right _ _))

end Tries

#print axioms Tries.a_bare_no
#print axioms Tries.a_bare_no_is_reached
#print axioms Tries.says_what_is_wanted
#print axioms Tries.bits_that_come_back
#print axioms Tries.every_factor_is_passed
#print axioms Tries.when_to_ask_anew
#print axioms Tries.always_going_on
