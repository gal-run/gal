import Std

set_option autoImplicit false
namespace Decision

variable {I W P : Type}
def Fits (cost room : I → Nat) := ∀ i, cost i ≤ room i

theorem allStates (d lo : I → Nat) (room : W → I → Nat)
    (below : ∀ w i, lo i ≤ room w i) (attained : ∀ i, ∃ w, room w i = lo i) :
    (∀ w, Fits d (room w)) ↔ Fits d lo := by
  constructor
  · intro h i
    obtain ⟨w, hw⟩ := attained i
    exact hw ▸ h w i
  · intro h w i
    exact Nat.le_trans (h i) (below w i)

def Top (v : P → Nat) (ok : P → Prop) (n : Nat) :=
  (∃ p, ok p ∧ v p = n) ∧ (∀ p, ok p → v p ≤ n)

theorem order (ok : W → P → Prop) (v : P → Nat) (n : Nat) (m : W → Nat)
    (now : Top v (fun p => ∀ w, ok w p) n)
    (later : ∀ w, Top v (ok w) (m w)) (w : W) : n ≤ m w := by
  obtain ⟨p,hp,e⟩ := now.1
  exact e ▸ (later w).2 p (hp w)

theorem leastWorld (ok : W → P → Prop) (v : P → Nat) (n : Nat) (m : W → Nat)
    (now : Top v (fun p => ∀ w, ok w p) n)
    (later : ∀ w, Top v (ok w) (m w)) (w : W)
    (least : ∀ p, ok w p → ∀ other, ok other p) : n = m w := by
  apply Nat.le_antisymm (order ok v n m now later w)
  obtain ⟨p,hp,e⟩ := (later w).1
  exact e ▸ now.2 p (least p hp)

-- n interchangeable requests. All room is on a different machine in each world.
def side (n : Nat) (w : Bool) (p : Nat × Nat) : Prop :=
  p.1 + p.2 ≤ n ∧ if w then p.1 = 0 else p.2 = 0

theorem gap (n : Nat) :
    Top (fun p : Nat × Nat => p.1 + p.2) (fun p => ∀ w, side n w p) 0 ∧
    ∀ w, Top (fun p : Nat × Nat => p.1 + p.2) (side n w) n := by
  constructor
  · constructor
    · exact ⟨(0,0), by intro w; simp [side], rfl⟩
    · intro p h
      have a := (h true).2
      have b := (h false).2
      simp at a b
      change p.1 + p.2 ≤ 0
      omega
  · intro w
    constructor
    · cases w with
      | false => exact ⟨(n,0), by simp [side], by simp⟩
      | true => exact ⟨(0,n), by simp [side], by simp⟩
    · exact fun p h => h.1

-- The maximum of a finite menu is characterized without an optimizer.
def maximum (ok : P → Bool) (v : P → Nat) : List P → Nat
  | [] => 0
  | p :: rest => max (if ok p then v p else 0) (maximum ok v rest)

theorem maximumSpec (ok : P → Bool) (v : P → Nat) (xs : List P) (b : Nat) :
    maximum ok v xs ≤ b ↔ ∀ p ∈ xs, ok p = true → v p ≤ b := by
  induction xs with
  | nil => simp [maximum]
  | cons p rest ih =>
    rw [maximum, Nat.max_le, ih, List.forall_mem_cons]
    cases hp : ok p <;> simp

theorem extension (a b cost room : I → Nat) (same : ∀ i, a i = b i)
    (ka kb extra : Nat) (kept : kb ≤ ka)
    (ok : Fits (fun i => b i + cost i) room) :
    Fits (fun i => a i + cost i) room ∧ kb + extra ≤ ka + extra := by
  refine ⟨?_, Nat.add_le_add_right kept extra⟩
  intro i
  change a i + cost i ≤ room i
  rw [same i]
  exact ok i

theorem prune (a extra room : I → Nat) (over : ¬ Fits a room) :
    ¬ Fits (fun i => a i + extra i) room := by
  intro more
  exact over (fun i => Nat.le_trans (Nat.le_add_right (a i) (extra i)) (more i))

theorem debit (cap protectedUse held add : I → Nat)
    (initial : ∀ i, protectedUse i + held i ≤ cap i) :
    Fits add (fun i => cap i - (protectedUse i + held i)) ↔
    ∀ i, protectedUse i + (held i + add i) ≤ cap i := by
  constructor
  · intro h i
    have h₀ := initial i
    have h₁ : add i ≤ cap i - (protectedUse i + held i) := h i
    omega
  · intro h i
    have h₁ := h i
    change add i ≤ cap i - (protectedUse i + held i)
    omega

theorem serial (c h a b : Nat) (ha : h + a ≤ c)
    (hb : b ≤ c - (h + a)) : h + a + b ≤ c := by omega

theorem lastPlace (c : Nat) (pos : 0 < c) :
    c - 1 + 1 ≤ c ∧ c - 1 + 1 + 1 > c := by omega

theorem rejectStale (v k : Nat) : v ≠ v + k + 1 := by omega

theorem retained (c h r : Nat) (held : h ≤ c) (owns : r ≤ h) (confirmed : Bool) :
    c - (h - if confirmed then r else 0) = c - h + if confirmed then r else 0 := by
  cases confirmed <;> simp <;> omega

theorem earlyReturn (c r : Nat) (h : 0 < r) (hr : r ≤ c) :
    c - r + r ≤ c ∧ c + r > c := by omega

#print axioms allStates
#print axioms order
#print axioms leastWorld
#print axioms gap
#print axioms maximumSpec
#print axioms extension
#print axioms prune
#print axioms debit
#print axioms serial
#print axioms lastPlace
#print axioms rejectStale
#print axioms retained
#print axioms earlyReturn
end Decision
