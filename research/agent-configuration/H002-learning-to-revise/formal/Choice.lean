/- A parent scoring proposed successor rules by the edit scores it already maximizes.
   The comparison permits ties and duplicated menus. No statistical assumptions. -/
namespace H002
variable {M A S : Type}

def total (menus : List M) (s : M → Int) : Int :=
  match menus with
  | [] => 0
  | m :: ms => s m + total ms s

theorem dominated (ms : List M) (x y : M → Int)
    (h : ∀ m ∈ ms, x m ≤ y m) : total ms x ≤ total ms y := by
  induction ms with
  | nil => simp [total]
  | cons m ms ih =>
    have hf := h m (by simp)
    have ht := ih (fun i hi => h i (by simp [hi]))
    simp only [total]
    omega

theorem tied_exactly (ms : List M) (x y : M → Int) (h : ∀ m ∈ ms, x m ≤ y m) :
    total ms x = total ms y ↔ ∀ m ∈ ms, x m = y m := by
  induction ms with
  | nil => simp [total]
  | cons m ms ih =>
    have hf := h m (by simp)
    have ht : ∀ i ∈ ms, x i ≤ y i := fun i hi => h i (by simp [hi])
    have sumle := dominated ms x y ht
    constructor
    · intro eq
      simp only [total] at eq
      have first : x m = y m := by omega
      have tail : total ms x = total ms y := by omega
      intro i hi
      rcases List.mem_cons.mp hi with rfl | rest
      · exact first
      · exact (ih ht).mp tail i rest
    · intro same
      have first := same m (by simp)
      have tail := (ih ht).mpr (fun i hi => same i (by simp [hi]))
      simp only [total]
      omega

def assess (ms : List M) (score : M → A → Int) (rule : M → A) : Int :=
  total ms (fun m => score m (rule m))

/-- The apparent merit of a successor cannot exceed that of a greedy parent on the same menus. -/
theorem self_ceiling (ms : List M) (score : M → A → Int) (p child : M → A)
    (top : ∀ m ∈ ms, ∀ a, score m a ≤ score m (p m)) :
    assess ms score child ≤ assess ms score p :=
  dominated ms _ _ (fun m hm => top m hm (child m))

/-- If a behavioral copy is available, a maximizing chooser can move only among ties. -/
theorem selects_ties (ms : List M) (score : M → A → Int) (p child copy : M → A)
    (top : ∀ m ∈ ms, ∀ a, score m a ≤ score m (p m))
    (same : ∀ m ∈ ms, copy m = p m)
    (selected : assess ms score copy ≤ assess ms score child) :
    ∀ m ∈ ms, score m (child m) = score m (p m) := by
  have eq : assess ms score copy = assess ms score p := by
    apply (tied_exactly ms (fun m => score m (copy m)) (fun m => score m (p m))
        (fun m hm => top m hm (copy m))).mpr
    intro m hm
    rw [same m hm]
  have upper := self_ceiling ms score p child top
  have exactScore : assess ms score child = assess ms score p := by omega
  exact (tied_exactly ms (fun m => score m (child m)) (fun m => score m (p m))
    (fun m hm => top m hm (child m))).mp exactScore

def trajectory (step : S → M → A → S) (rule : M → A) (state : S) (menus : List M) : List S :=
  match menus with
  | [] => [state]
  | m :: ms => state :: trajectory step rule (step state m (rule m)) ms

theorem same_trajectory (ms : List M) (step : S → M → A → S) (p child : M → A)
    (same : ∀ m ∈ ms, child m = p m) (s : S) :
    trajectory step child s ms = trajectory step p s ms := by
  induction ms generalizing s with
  | nil => rfl
  | cons m ms ih =>
    have h := same m (by simp)
    have ht : ∀ i ∈ ms, child i = p i := fun i hi => same i (by simp [hi])
    simp only [trajectory, h, ih ht]

theorem frozen_path (ms : List M) (step : S → M → A → S) (s : S)
    (score : M → A → Int) (p child copy : M → A)
    (top : ∀ m ∈ ms, ∀ a, score m a ≤ score m (p m))
    (unique : ∀ m ∈ ms, ∀ a, score m a = score m (p m) → a = p m)
    (same : ∀ m ∈ ms, copy m = p m)
    (selected : assess ms score copy ≤ assess ms score child) :
    trajectory step child s ms = trajectory step p s ms := by
  have h := selects_ties ms score p child copy top same selected
  exact same_trajectory ms step p child (fun m hm => unique m hm _ (h m hm)) s

/-- A unique maximum of a surrogate can prefer the worse move for the realized objective. -/
theorem strict_misalignment :
    ∃ (s : Unit → Bool → Int) (p other : Unit → Bool) (reward : Bool → Int),
      (∀ m a, s m a ≤ s m (p m)) ∧
      assess [()] s other < assess [()] s p ∧ reward (p ()) < reward (other ()) := by
  refine ⟨fun _ a => if a then 1 else 0, fun _ => true, fun _ => false,
          fun a => if a then -1 else 1, ?_, ?_, ?_⟩
  · intro m a
    cases m
    cases a <;> decide
  · decide
  · decide

def receiver (allow : A → Bool) (old proposed : A) : Option A :=
  if allow proposed then some proposed else if allow old then some old else none

theorem mandatory (allow : A → Bool) (old proposed a : A)
    (sent : receiver allow old proposed = some a) : allow a = true := by
  unfold receiver at sent
  split at sent
  · cases sent
    assumption
  · split at sent
    · cases sent
      assumption
    · cases sent

theorem retained (allow : A → Bool) (old proposed : A)
    (valid : allow old = true) (invalid : allow proposed = false) :
    receiver allow old proposed = some old := by
  simp [receiver,valid,invalid]

theorem no_delivery (allow : A → Bool) (old proposed : A) :
    receiver allow old proposed = none ↔ allow proposed = false ∧ allow old = false := by
  unfold receiver
  cases ha : allow proposed <;> cases hb : allow old <;> simp

#print axioms dominated
#print axioms tied_exactly
#print axioms self_ceiling
#print axioms selects_ties
#print axioms same_trajectory
#print axioms frozen_path
#print axioms strict_misalignment
#print axioms mandatory
#print axioms retained
#print axioms no_delivery
end H002
