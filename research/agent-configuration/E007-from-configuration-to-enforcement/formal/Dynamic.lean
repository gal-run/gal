/- Arbitrary choices by a statistical router can be supplemented at the binding decision. -/
namespace Dynamic
variable {I W : Type}

def covers (need pick : I → Prop) : Prop := ∀ i, need i → pick i
def missing (need pick : I → Prop) (i : I) : Prop := need i ∧ ¬pick i
def passes (need pick valid : I → Prop) : Prop := ∀ i, need i → pick i → valid i

theorem least_supplement (need pick extra : I → Prop) :
    covers need (fun i => pick i ∨ extra i) ↔ covers (missing need pick) extra := by
  constructor
  · intro h i hm
    exact (h i hm.1).resolve_left hm.2
  · intro h i hn
    by_cases hp : pick i
    · exact Or.inl hp
    · exact Or.inr (h i ⟨hn,hp⟩)

theorem all_outcomes (need pick : I → Prop) :
    (∀ v, passes need pick v ↔ ∀ i, need i → v i) ↔ covers need pick := by
  constructor
  · intro h
    exact (h pick).mp (fun _ _ hp => hp)
  · intro h v
    exact ⟨fun ok i hn => ok i hn (h i hn), fun ok i hn _ => ok i hn⟩

/- If outcomes are correlated, a certificate can establish the omitted obligations. -/
theorem reachable (need pick : I → Prop) (possible : W → Prop) (v : W → I → Prop) :
    (∀ w, possible w → (passes need pick (v w) ↔ ∀ i, need i → v w i)) ↔
    (∀ w, possible w → passes need pick (v w) → ∀ i, missing need pick i → v w i) := by
  constructor
  · intro h w hw hp i hm
    exact (h w hw).mp hp i hm.1
  · intro h w hw
    constructor
    · intro hp i hn
      by_cases hi : pick i
      · exact hp i hn hi
      · exact h w hw hp i ⟨hn,hi⟩
    · exact fun ok i hn _ => ok i hn

/- No observation that identifies two incompatible readings suffices for both. -/
theorem ambiguous (p q : W → Prop) (x : W) (hp : p x) (hq : ¬q x) :
    ¬ ∃ d : W → Prop, (∀ w, d w ↔ p w) ∧ (∀ w, d w ↔ q w) := by
  rintro ⟨d, left, right⟩
  exact hq ((right x).mp ((left x).mpr hp))

/- A binding gate can be safe yet carry no utility guarantee. -/
theorem utility (safe useful : W → Prop) :
    (∀ admit : W → Prop, (∀ w, admit w → safe w) → ∀ w, admit w → useful w) ↔
    (∀ w, safe w → useful w) :=
  ⟨fun h => h safe (fun _ x => x), fun h _ g w a => h w (g w a)⟩
end Dynamic
#print axioms Dynamic.least_supplement
#print axioms Dynamic.all_outcomes
#print axioms Dynamic.reachable
#print axioms Dynamic.ambiguous
#print axioms Dynamic.utility
