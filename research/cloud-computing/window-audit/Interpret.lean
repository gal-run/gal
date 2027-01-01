import Std
set_option autoImplicit false

def opportunity (m a b : Nat) : String :=
  if m = 0 then "untested" else if b = 0 then "excluded"
  else if a > 0 then "forced" else "unresolved"

def every (m a b : Nat) : String :=
  if m = 0 then "untested" else if b < m then "violated"
  else if a = m then "always" else "unresolved"

theorem existsCases (m a b : Nat) (ok : a ≤ b ∧ b ≤ m) :
    (opportunity m a b = "forced" ↔ 0 < m ∧ ∀ x, a ≤ x → x ≤ b → 0 < x) ∧
    (opportunity m a b = "excluded" ↔ 0 < m ∧ ∀ x, a ≤ x → x ≤ b → x = 0) := by
  have l : (∀ x, a ≤ x → x ≤ b → 0 < x) ↔ 0 < a :=
    ⟨fun h => h a (by omega) ok.1, fun _ _ _ _ => by omega⟩
  have r : (∀ x, a ≤ x → x ≤ b → x = 0) ↔ b = 0 :=
    ⟨fun h => h b ok.1 (by omega), fun _ _ _ _ => by omega⟩
  rw [l, r]
  by_cases e : m = 0 <;> by_cases z : b = 0 <;> by_cases p : a > 0 <;>
    simp [opportunity, e, z, p] <;> omega

theorem allCases (m a b : Nat) (ok : a ≤ b ∧ b ≤ m) :
    (every m a b = "always" ↔ 0 < m ∧ ∀ x, a ≤ x → x ≤ b → x = m) ∧
    (every m a b = "violated" ↔ 0 < m ∧ ∀ x, a ≤ x → x ≤ b → x < m) := by
  have l : (∀ x, a ≤ x → x ≤ b → x = m) ↔ a = m :=
    ⟨fun h => h a (by omega) ok.1, fun _ _ _ _ => by omega⟩
  have r : (∀ x, a ≤ x → x ≤ b → x < m) ↔ b < m :=
    ⟨fun h => h b ok.1 (by omega), fun _ _ _ _ => by omega⟩
  rw [l, r]
  by_cases e : m = 0 <;> by_cases z : b < m <;> by_cases p : a = m <;>
    simp [every, e, z, p] <;> omega

theorem concurrent (c need other : Nat) (held : other ≤ c) :
    need ≤ c-other ↔ need+other ≤ c := by omega

theorem empty (a b : Nat) :
    opportunity 0 a b = "untested" ∧ every 0 a b = "untested" := by simp [opportunity, every]

#print axioms existsCases
#print axioms allCases
#print axioms concurrent
#print axioms empty

#eval show IO Unit from do
  for m in List.range 9 do
    for b in List.range (m+1) do
      for a in List.range (b+1) do
        IO.println s!"row {m},{a},{b},{opportunity m a b},{every m a b}"
