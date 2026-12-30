/-!
# The first screen (study 036, question Q6)

What stands under *Needs you*, in which order, and when a page may say that all is well.

`Calls` is the specification: it says when a thing calls for somebody, and nothing about how a program finds such things. `needs` and `tile` are what a program does. The theorems tie the two
together. The built app is to be tested with cases that follow the constructors of `Calls` and the branches of `tile`.
-/

/-- The pages, each with its service. The compliance service feeds the Governance page. -/
inductive Source | configurations | enforcements | governance
  deriving DecidableEq

/-- What a service says of one thing. -/
inductive Answer | yes | partly | no | notKnown
  deriving DecidableEq

/-- A decision, as the governance service says it. It is not known where a newer report had no room: that report may have changed the decision. -/
inductive Standing | inForce | endsSoon | ended | noOwner | notKnown
  deriving DecidableEq

/-- One thing that a report says. -/
inductive Thing
  /-- Does an agent on a computer ask `gal` before it acts? -/
  | guard (name : String) (asks : Answer)
  /-- Was a rule seen to hold in an agent? -/
  | rule (name : String) (holds : Answer)
  /-- Does something that a person wrote arrive at an agent? -/
  | item (name : String) (arrives : Answer)
  /-- Does a computer have the company's newest rules? -/
  | computer (name : String) (newest : Answer)
  /-- Who decided a rule, and until when. -/
  | decision (name : String) (state : Standing)
  deriving DecidableEq

/-- A thing calls for somebody: 0 it doesn't work, 1 it partly works, 2 it will need somebody. A computer that sent nothing for seven days is *not known* to the service, so it calls for nobody
and is never counted as fine. -/
inductive Calls : Thing → Nat → Prop
  | notAsking (n) : Calls (.guard n .no) 0
  | doesNotHold (n) : Calls (.rule n .no) 0
  | holdsPartly (n) : Calls (.rule n .partly) 1
  | doesNotArrive (n) : Calls (.item n .no) 0
  | arrivesPartly (n) : Calls (.item n .partly) 1
  | behind (n) : Calls (.computer n .no) 0
  | partlyBehind (n) : Calls (.computer n .partly) 1
  | ended (n) : Calls (.decision n .ended) 0
  | endsSoon (n) : Calls (.decision n .endsSoon) 2
  | noOwner (n) : Calls (.decision n .noOwner) 2

/-- Nobody can say how this thing stands. -/
def unknown : Thing → Bool
  | .guard _ a | .rule _ a | .item _ a | .computer _ a => a == .notKnown
  | .decision _ s => s == .notKnown

def source : Thing → Source
  | .guard .. | .rule .. => .enforcements
  | .item .. | .computer .. => .configurations
  | .decision .. => .governance

/-- The next step that stands beside an item. -/
def act : Thing → String
  | .guard .. => "gal apply"
  | .rule .. => "add the setting that the report names, then gal try"
  | .item .. => "add the setting that gal scan names, then gal send"
  | .computer .. => "gal join ADDRESS"
  | .decision .. => "set owner or until in .agents/rules.gal, then gal send"

/-! ## What a program does -/

def rank : Thing → Option Nat
  | .guard _ a => if a = .no then some 0 else none
  | .rule _ a | .item _ a | .computer _ a => match a with
    | .no => some 0
    | .partly => some 1
    | _ => none
  | .decision _ s => match s with
    | .ended => some 0
    | .endsSoon | .noOwner => some 2
    | .inForce | .notKnown => none

/-- The list under *Needs you*: what doesn't work, then what partly works, then what will need somebody. -/
def needs (world : List Thing) : List Thing :=
  [0, 1, 2].flatMap fun r => world.filter fun t => rank t == some r

/-- What a page's tile says. -/
inductive Tile | noAnswer | nothingSent | toDo (n : Nat) | someNotKnown | fine
  deriving DecidableEq

def of (p : Source) (ts : List Thing) : List Thing := ts.filter fun t => source t == p

def tile (down : List Source) (world : List Thing) (p : Source) : Tile :=
  if p ∈ down then .noAnswer
  else if of p world = [] then .nothingSent
  else if of p (needs world) ≠ [] then .toDo (of p (needs world)).length
  else if (of p world).any unknown then .someNotKnown
  else .fine

/-! ## The theorems -/

theorem rank_iff_calls (t : Thing) (r : Nat) : rank t = some r ↔ Calls t r := by
  constructor
  · intro h
    cases t with
    | guard n a => cases a <;> simp [rank] at h; subst h; exact .notAsking n
    | rule n a => cases a <;> simp [rank] at h <;> subst h <;> constructor
    | item n a => cases a <;> simp [rank] at h <;> subst h <;> constructor
    | computer n a => cases a <;> simp [rank] at h <;> subst h <;> constructor
    | decision n s => cases s <;> simp [rank] at h <;> subst h <;> constructor
  · intro h
    cases h <;> simp_all [rank]

theorem calls_has_rank {t : Thing} {r : Nat} (h : Calls t r) : r ∈ [0, 1, 2] := by
  cases h <;> simp

/-- **Sound and complete.** The list holds exactly the things of the reports that call for somebody: nothing is missing, and nothing else is there. -/
theorem needs_iff (world : List Thing) (t : Thing) : t ∈ needs world ↔ t ∈ world ∧ ∃ r, Calls t r := by
  simp only [needs, List.mem_flatMap, List.mem_filter, beq_iff_eq, rank_iff_calls]
  constructor
  · rintro ⟨r, _, hw, hc⟩; exact ⟨hw, r, hc⟩
  · rintro ⟨hw, r, hc⟩; exact ⟨r, calls_has_rank hc, hw, hc⟩

/-- **Every item says what to do.** -/
theorem needs_act (world : List Thing) (t : Thing) (_ : t ∈ needs world) : act t ≠ "" := by
  cases t <;> simp [act]

private theorem ranked (world : List Thing) (k : Nat) : ∀ t ∈ world.filter (fun t => rank t == some k), rank t = some k := by
  intro t h; simpa using (List.mem_filter.1 h).2

private theorem same (k : Nat) : ∀ (l : List Thing), (∀ t ∈ l, rank t = some k) → l.Pairwise fun a b => (rank a).getD 0 ≤ (rank b).getD 0
  | [], _ => .nil
  | a :: l, h => .cons (fun b hb => by simp [h a (by simp), h b (by simp [hb])]) (same k l fun t ht => h t (by simp [ht]))

/-- **What doesn't work comes first.** No item stands above one that is worse. -/
theorem needs_sorted (world : List Thing) : (needs world).Pairwise fun a b => (rank a).getD 0 ≤ (rank b).getD 0 := by
  have h0 := ranked world 0
  have h1 := ranked world 1
  have h2 := ranked world 2
  simp only [needs, List.flatMap_cons, List.flatMap_nil, List.append_nil]
  refine List.pairwise_append.2 ⟨same 0 _ h0, List.pairwise_append.2 ⟨same 1 _ h1, same 2 _ h2, ?_⟩, ?_⟩
  · intro a ha b hb; simp [h1 a ha, h2 b hb]
  · intro a ha b hb
    rcases List.mem_append.1 hb with hb | hb
    · simp [h0 a ha, h1 b hb]
    · simp [h0 a ha, h2 b hb]

private theorem of_needs_nil (world : List Thing) (p : Source) : of p (needs world) = [] ↔ ∀ t ∈ world, source t = p → ¬ ∃ r, Calls t r := by
  simp only [of, List.filter_eq_nil_iff, beq_iff_eq]
  constructor
  · intro h t hw hs hc; exact h t ((needs_iff world t).2 ⟨hw, hc⟩) hs
  · intro h t ht hs
    have := (needs_iff world t).1 ht
    exact h t this.1 hs this.2

/-- **A page says that all is well exactly when it is.** Its service answers, something was sent, and every thing of it is known and calls for nobody. -/
theorem fine_iff (down : List Source) (world : List Thing) (p : Source) :
    tile down world p = .fine ↔
      p ∉ down ∧ (∃ t ∈ world, source t = p) ∧ ∀ t ∈ world, source t = p → (¬ ∃ r, Calls t r) ∧ unknown t = false := by
  have sent : of p world = [] ↔ ¬ ∃ t ∈ world, source t = p := by
    simp [of, List.filter_eq_nil_iff]
  have known : (of p world).any unknown = false ↔ ∀ t ∈ world, source t = p → unknown t = false := by
    simp [of, List.any_eq_false]
  unfold tile
  by_cases hd : p ∈ down
  · rw [ite_eq_left hd]; simp [hd]
  rw [ite_eq_right hd]
  by_cases hs : of p world = []
  · rw [ite_eq_left hs]
    simp only [reduceCtorEq, false_iff]
    exact fun h => sent.1 hs h.2.1
  rw [ite_eq_right hs]
  by_cases hn : of p (needs world) = []
  · rw [ite_eq_right fun h : of p (needs world) ≠ [] => h hn]
    have calls := (of_needs_nil world p).1 hn
    have some_sent : ∃ t ∈ world, source t = p := Classical.not_not.1 fun h => hs (sent.2 h)
    by_cases hu : (of p world).any unknown = true
    · rw [ite_eq_left hu]
      simp only [reduceCtorEq, false_iff]
      intro h
      have := known.2 fun t hw ht => (h.2.2 t hw ht).2
      simp [this] at hu
    · rw [ite_eq_right hu]
      simp only [true_iff]
      exact ⟨hd, some_sent, fun t hw ht => ⟨calls t hw ht, known.1 (by simpa using hu) t hw ht⟩⟩
  · rw [ite_eq_left (show of p (needs world) ≠ [] from hn)]
    simp only [reduceCtorEq, false_iff]
    intro h
    exact hn ((of_needs_nil world p).2 fun t hw ht => (h.2.2 t hw ht).1)

#print axioms needs_iff
#print axioms needs_sorted
#print axioms fine_iff
