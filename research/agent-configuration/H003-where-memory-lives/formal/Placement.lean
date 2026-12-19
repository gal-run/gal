/- H003. Where a signed, scoped agent-memory log can live.
   Plain Lean 4 core. No Mathlib, no axioms declared, no placeholders.

   Git authorizes reads per repository: whoever can fetch a repository can fetch every ref in it. The forges
   studied here (Gitea, and GitHub) offer no per-branch read permission. A placement puts each memory scope's
   log in a repository; `acc` is repository read access; `allowed` is who a scope is meant for. -/
namespace Placement

structure World (R S P : Type) where
  place : S → P
  acc : R → P → Bool
  allowed : R → S → Bool

variable {R S P : Type}

/-- A reader can read a scope exactly when it can read the repository that holds the scope's log. -/
def canRead (w : World R S P) (r : R) (s : S) : Bool := w.acc r (w.place s)

/-- Every scope is readable by exactly its intended readers. -/
def isolated (w : World R S P) : Prop := ∀ r s, canRead w r s = w.allowed r s

/-- A repository whose read list is the scope's readers isolates the scope. -/
theorem per_scope_isolated (w : World R S P)
    (hacl : ∀ r s, w.acc r (w.place s) = w.allowed r s) : isolated w := by
  intro r s
  exact hacl r s

/-- Two scopes in one repository with different readers: no read list of that repository isolates both. -/
theorem shared_repo_leaks (w : World R S P) (s₁ s₂ : S) (r : R)
    (hsame : w.place s₁ = w.place s₂)
    (h1 : w.allowed r s₁ = true) (h2 : w.allowed r s₂ = false) : ¬ isolated w := by
  intro hiso
  have a : w.acc r (w.place s₂) = w.allowed r s₁ := by
    have h := hiso r s₁
    unfold canRead at h
    rw [hsame] at h
    exact h
  have b : w.acc r (w.place s₂) = w.allowed r s₂ := hiso r s₂
  rw [h1] at a
  rw [h2, a] at b
  exact Bool.noConfusion b

/-- A scope kept in the code repository is readable by every reader of the code. -/
theorem code_readers_read (w : World R S P) (code : P) (s : S) (h : w.place s = code)
    (r : R) (hr : w.acc r code = true) : canRead w r s = true := by
  unfold canRead
  rw [h]
  exact hr

/-- So isolation of a scope kept with the code forces every code reader (CI, review, release bots) to be one of
    the scope's intended readers. -/
theorem colocated_needs_code_readers (w : World R S P) (code : P) (s : S) (h : w.place s = code)
    (hiso : isolated w) : ∀ r, w.acc r code = true → w.allowed r s = true := by
  intro r hr
  rw [← hiso r s]
  exact code_readers_read w code s h r hr

/-! The log itself. A fast-forward replaces a log by an extension of it; the forge accepts a push only as a
    fast-forward of the branch it updates (a non-forced push). -/

def ff {E : Type} (old new : List E) : Prop := ∃ d, new = old ++ d

/-- A fast-forward loses no accepted event. -/
theorem ff_keeps {E : Type} (old new : List E) (h : ff old new) (e : E) (he : e ∈ old) : e ∈ new := by
  obtain ⟨d, hd⟩ := h
  rw [hd]
  exact List.mem_append_left d he

/-- Folding is incremental: a reader that folded the old log folds only the extension. -/
theorem fold_incremental {E σ : Type} (f : σ → E → σ) (s₀ : σ) (old d : List E) :
    (old ++ d).foldl f s₀ = d.foldl f (old.foldl f s₀) := by
  induction old generalizing s₀ with
  | nil => rfl
  | cons x xs ih => exact ih (f s₀ x)

/-- Moving the log: a new repository whose branch starts as an exact copy of the old log and then only
    fast-forwards holds every event the old branch ever accepted, and folds to the same state over the copy. -/
theorem move_keeps {E σ : Type} (f : σ → E → σ) (s₀ : σ) (old copy new : List E)
    (hcopy : copy = old) (hff : ff copy new) :
    (∀ e, e ∈ old → e ∈ new) ∧ copy.foldl f s₀ = old.foldl f s₀ := by
  constructor
  · intro e he
    rw [← hcopy] at he
    exact ff_keeps copy new hff e he
  · rw [hcopy]

end Placement
