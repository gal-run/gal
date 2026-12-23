/-
What is possible in configuration? One law and what follows from it. Plain Lean, no libraries.

A project is a state. An agent is a function from states to what it receives.
-/

/-! ## The equation

    result = control c (model (received c) task)

The configuration `c` stands in it twice. Inside, as what the agent receives and the model reads. Outside, as what the harness allows, whatever the model wants. -/

/-- What an agent does with a task under a configuration. -/
def result {Config Received Task Wish Result : Type _} (received : Config → Received) (model : Received → Task → Wish) (control : Config → Wish → Result) (c : Config) (t : Task) : Result :=
  control c (model (received c) t)

/-- What the control lets through is good for every wish: then the result is good with every model. -/
theorem outside_holds_for_every_model {Config Received Task Wish Result : Type _} (received : Config → Received) (control : Config → Wish → Result) (c : Config) (good : Result → Prop)
    (h : ∀ wish, good (control c wish)) (model : Received → Task → Wish) (t : Task) : good (result received model control c t) := h _

/-- What stands inside can't do that alone. If the control would let one bad wish through, some model has it, whatever it was told. -/
theorem inside_alone_never_does {Config Received Task Wish Result : Type _} (received : Config → Received) (control : Config → Wish → Result) (c : Config) (good : Result → Prop)
    (bad : Wish) (h : ¬ good (control c bad)) (t : Task) : ∃ model : Received → Task → Wish, ¬ good (result received model control c t) := ⟨fun _ _ => bad, h⟩

/-- What doesn't arrive can't matter inside: two configurations that the agent receives as the same get the same wish from every model. -/
theorem not_received_not_considered {Config Received Task Wish : Type _} (received : Config → Received) (c d : Config) (h : received c = received d) (model : Received → Task → Wish) (t : Task) :
    model (received c) t = model (received d) t := by rw [h]

/-! ## Time: an agent may change its own configuration -/

/-- The configuration after a list of tasks, when every result may change it. -/
def after {Config Received Task Wish Result : Type _} (received : Config → Received) (model : Received → Task → Wish) (control : Config → Wish → Result) (change : Result → Config → Config) :
    Config → List Task → Config
  | c, [] => c
  | c, t :: ts => after received model control change (change (result received model control c t) c) ts

/-- If nothing that the control lets through changes the configuration, it is the same after any number of tasks, with every model. -/
theorem stays_as_written {Config Received Task Wish Result : Type _} (received : Config → Received) (control : Config → Wish → Result) (change : Result → Config → Config) (c : Config)
    (h : ∀ wish, change (control c wish) c = c) (model : Received → Task → Wish) (ts : List Task) : after received model control change c ts = c := by
  induction ts with
  | nil => rfl
  | cons t ts ih => simp only [after, result, h]; exact ih

/-- If the control lets one change through, some model makes it with its first task. -/
theorem otherwise_some_model_changes_it {Config Received Task Wish Result : Type _} (received : Config → Received) (control : Config → Wish → Result) (change : Result → Config → Config) (c : Config)
    (wish : Wish) (h : change (control c wish) c ≠ c) (t : Task) : ∃ model : Received → Task → Wish, after received model control change c [t] ≠ c := ⟨fun _ _ => wish, h⟩

/-! ## The law -/

/-- `keep` tells the cases of `want` apart: where the wanted things differ, what was kept differs too. -/
def TellsApart {X K W : Type _} (keep : X → K) (want : X → W) : Prop := ∀ x y, keep x = keep y → want x = want y

/-- The law. What is wanted can be recovered from what was kept exactly when what was kept tells its cases apart. -/
theorem law {X K W : Type _} [Nonempty W] (keep : X → K) (want : X → W) : (∃ recover : K → W, ∀ x, recover (keep x) = want x) ↔ TellsApart keep want := by
  constructor
  · rintro ⟨r, h⟩ x y e
    rw [← h x, ← h y, e]
  · intro t
    classical
    refine ⟨fun k => if h : ∃ x, keep x = k then want h.choose else Classical.choice inferInstance, fun x => ?_⟩
    have h : ∃ y, keep y = keep x := ⟨x, rfl⟩
    simp only [dite_eq_left h]
    exact t _ _ h.choose_spec

section
variable {Project Received : Type _}

/-! ## P1. Certainty: what did the agent receive? -/

/-- From the files alone nobody can tell, as soon as two agents receive different things from one project. -/
theorem files_alone_never_tell (a b : Project → Received) (p : Project) (differ : a p ≠ b p) :
    ¬ ∃ says : Project → Received, says p = a p ∧ says p = b p := fun ⟨_, ha, hb⟩ => differ (ha.symm.trans hb)

/-- A check that knows something about the agent, such as its name and version, is right for all agents exactly when agents that look the same to it receive the same. -/
theorem check_is_right_iff {Known : Type _} [Nonempty Received] (known : (Project → Received) → Known) :
    (∃ says : Known × Project → Received, ∀ x : (Project → Received) × Project, says (known x.1, x.2) = x.1 x.2) ↔
      ∀ a b p, known a = known b → a p = b p := by
  rw [law (fun x : (Project → Received) × Project => (known x.1, x.2)) (fun x => x.1 x.2)]
  constructor
  · intro t a b p e
    exact t (a, p) (b, p) (by simp [e])
  · rintro t ⟨a, p⟩ ⟨b, q⟩ e
    simp only [Prod.mk.injEq] at e
    obtain ⟨e₁, rfl⟩ := e
    exact t a b p e₁

/-- A receipt from the agent itself is always enough, for every agent and every later version. -/
theorem receipt_is_enough : ∃ says : Received → Received, ∀ (a : Project → Received) (p : Project), says (a p) = a p := ⟨id, fun _ _ => rfl⟩

/-! ## P2. One source: can one project give every agent what it should get? -/

/-- Each agent reads one place. A project that serves them all exists exactly when no two of them read the same place and should get different things. -/
theorem one_project_for_all_iff {Agent Place Text : Type _} [Nonempty Text] (reads : Agent → Place) (should : Agent → Text) :
    (∃ project : Place → Text, ∀ a, project (reads a) = should a) ↔ ∀ a b, reads a = reads b → should a = should b := law reads should

/-- So when all should get the same, one source is always possible. -/
theorem same_for_all_is_possible {Agent Place Text : Type _} [Nonempty Text] (reads : Agent → Place) (text : Text) :
    ∃ project : Place → Text, ∀ a, project (reads a) = text := (one_project_for_all_iff reads fun _ => text).2 fun _ _ _ => rfl

/-! ## P3. Freedom: can one move to another agent and lose nothing? -/

/-- Yes, exactly when the new agent can receive everything that the old one did. No tool can change that. -/
theorem move_without_loss_iff {Old New : Type _} (old : Old → Received) (new : New → Received) :
    (∃ move : Old → New, ∀ p, new (move p) = old p) ↔ ∀ p, ∃ q, new q = old p :=
  ⟨fun ⟨m, h⟩ p => ⟨m p, h p⟩, fun h => ⟨fun p => (h p).choose, fun p => (h p).choose_spec⟩⟩

/-! ## P4. Undo -/

/-- An edit can be undone from its result alone exactly when it never makes two projects equal. -/
theorem undo_from_result_iff [Nonempty Project] (edit : Project → Project) :
    (∃ undo : Project → Project, ∀ p, undo (edit p) = p) ↔ ∀ p q, edit p = edit q → p = q := law edit id

/-- Whoever keeps what was there before can undo every edit. -/
theorem history_is_enough (edit : Project → Project) : ∃ undo : Project × Project → Project, ∀ p, undo (p, edit p) = p := ⟨Prod.fst, fun _ => rfl⟩

/-- What the agent did in the meantime is another matter: it can be undone exactly when no two worlds become one. Keeping the project doesn't help. -/
theorem deeds_are_undone_iff {World : Type _} [Nonempty World] (deed : World → World) (p : Project) :
    (∃ undo : Project × World → World, ∀ w, undo (p, deed w) = w) ↔ ∀ v w, deed v = deed w → v = w := by
  refine (law (fun w => (p, deed w)) (fun w => w)).trans ?_
  constructor
  · intro t v w e
    exact t v w (by simp [e])
  · intro t v w e
    simp only [Prod.mk.injEq, true_and] at e
    exact t v w e

/-! ## P5. Proof: did the change help? -/

/-- An agent succeeds at some tasks. Whoever tried only some of the tasks can't say how the others go: two agents exist that did the same on every task that was tried and differ on one that wasn't. -/
theorem trying_some_never_tells_all {Task : Type _} (tried : Task → Prop) (other : Task) (h : ¬ tried other) :
    ∃ before after : Task → Bool, (∀ t, tried t → before t = after t) ∧ before other ≠ after other := by
  classical
  exact ⟨fun _ => false, fun t => decide (t = other), fun t ht => by simp [show t ≠ other from fun e => h (e ▸ ht)], by simp⟩

/-! ## P6. Less: what can be left out? -/

/-- `future` lists the changes one is prepared for. Something can be left out without anybody noticing, now or after such a change, exactly when no agent tells the difference then. -/
theorem leave_out_iff {Change : Type _} [Nonempty Received] (less : Project → Project) (future : Change → Project → Project) (agent : Project → Received) :
    (∃ recover : Change × Project → Received, ∀ x : Change × Project, recover (x.1, less x.2) = agent (future x.1 x.2)) ↔
      ∀ c p q, less p = less q → agent (future c p) = agent (future c q) := by
  rw [law (fun x : Change × Project => (x.1, less x.2)) (fun x => agent (future x.1 x.2))]
  constructor
  · intro t c p q e
    exact t (c, p) (c, q) (by simp [e])
  · rintro t ⟨c, p⟩ ⟨d, q⟩ e
    simp only [Prod.mk.injEq] at e
    obtain ⟨rfl, e₂⟩ := e
    exact t c p q e₂

end

/-! ## The least that a tool must keep

What was meant, what arrived and what was there before. Take one away, and there is a case in which its question has no answer. Two values are enough to show it. -/

/-- What a moment consists of: what the person meant, what the agent received, and what was there before. -/
structure Moment (T : Type _) where
  meant : T
  arrived : T
  before : T

/-- The three questions: did it arrive as meant, what do I send again, and what do I go back to? -/
def answers {T : Type _} (m : Moment T) : Prop × T × T := (m.arrived = m.meant, m.meant, m.before)

theorem all_three_are_enough {T : Type _} : TellsApart (fun m : Moment T => (m.meant, m.arrived, m.before)) answers := by
  rintro ⟨_, _, _⟩ ⟨_, _, _⟩ e
  simp only [Prod.mk.injEq] at e
  obtain ⟨rfl, rfl, rfl⟩ := e
  rfl

theorem without_meant : ¬ TellsApart (fun m : Moment Bool => (m.arrived, m.before)) answers := fun t => by
  have := t ⟨true, true, true⟩ ⟨false, true, true⟩ rfl
  simp [answers] at this

theorem without_arrived : ¬ TellsApart (fun m : Moment Bool => (m.meant, m.before)) answers := fun t => by
  have := t ⟨true, true, true⟩ ⟨true, false, true⟩ rfl
  simp [answers] at this

theorem without_before : ¬ TellsApart (fun m : Moment Bool => (m.meant, m.arrived)) answers := fun t => by
  have := t ⟨true, true, true⟩ ⟨true, true, false⟩ rfl
  simp [answers] at this

#print axioms outside_holds_for_every_model
#print axioms inside_alone_never_does
#print axioms not_received_not_considered
#print axioms stays_as_written
#print axioms otherwise_some_model_changes_it
#print axioms law
#print axioms check_is_right_iff
#print axioms one_project_for_all_iff
#print axioms move_without_loss_iff
#print axioms deeds_are_undone_iff
#print axioms trying_some_never_tells_all
#print axioms leave_out_iff
#print axioms all_three_are_enough
#print axioms without_meant
#print axioms without_arrived
#print axioms without_before
