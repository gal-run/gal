import Capacity
import Lending

set_option autoImplicit false
namespace Place

-- The two coordinates can have different units and return horizons.
structure Source where
  c : Nat
  x : Nat
  p : Nat
  g : Nat
  h : Nat
  initial : x ≤ p
  feasible : p ≤ c

def free (r : Source) := Lending.budget r.c r.x r.p r.g r.h
def protectedUse (r : Source) (n : Nat) :=
  Lending.Safe r.c r.x r.p r.g r.h n

structure Site where
  cpu : Source
  mem : Source
  q : Capacity.Box
  positive : 0 < q.1 ∧ 0 < q.2

def limit (s : Site) (enabled : Bool) :=
  if enabled then min (free s.cpu / s.q.1) (free s.mem / s.q.2) else 0

-- All n jobs of this class are present simultaneously. A disabled site
-- admits none. Each job needs both coordinates of one site.
def CanRun (s : Site) (enabled : Bool) (n : Nat) : Prop :=
  (enabled = false → n = 0) ∧
  protectedUse s.cpu (n * s.q.1) ∧ protectedUse s.mem (n * s.q.2)

theorem boxFit (s : Site) (n : Nat) :
    Capacity.fits (free s.cpu, free s.mem) (n*s.q.1, n*s.q.2) = true ↔
    protectedUse s.cpu (n*s.q.1) ∧ protectedUse s.mem (n*s.q.2) := by
  rw [Capacity.criteria]
  unfold protectedUse free
  rw [Lending.exactLimit _ _ _ _ _ _ s.cpu.initial s.cpu.feasible,
      Lending.exactLimit _ _ _ _ _ _ s.mem.initial s.mem.feasible]

theorem localLimit (s : Site) (e : Bool) (n : Nat) :
    CanRun s e n ↔ n ≤ limit s e := by
  unfold CanRun
  rw [← boxFit, Capacity.criteria]
  cases e
  · simp [limit]
    intro hz
    simp [hz]
  · simp [limit, Nat.le_min, Nat.le_div_iff_mul_le s.positive.1,
      Nat.le_div_iff_mul_le s.positive.2]

theorem capacity (a b : Site) (ea eb : Bool) (n : Nat) :
    (∃ i j, i+j = n ∧ CanRun a ea i ∧ CanRun b eb j) ↔
      n ≤ limit a ea + limit b eb := by
  simp only [localLimit]
  constructor
  · rintro ⟨i,j,eq,hi,hj⟩
    omega
  · intro fits
    exact ⟨min n (limit a ea), n - min n (limit a ea), by omega, by omega, by omega⟩

def light : Source := ⟨8,2,6,1,1,by decide,by decide⟩
def tight (h : Nat) : Source := ⟨8,4,6,1,h,by decide,by decide⟩
def left (h : Nat) : Site := ⟨light, tight h, (2,3), by decide⟩
def right (h : Nat) : Site := ⟨tight h, light, (3,2), by decide⟩

theorem exampleLimit :
    limit (left 2) true = 0 ∧ limit (right 2) true = 0 ∧
    limit (left 1) true = 1 ∧ limit (right 1) true = 1 := by decide

def emit : IO Unit := do
  for i in [1,2] do
    for j in [1,2] do
      for (mask,ea,eb) in [("A",true,false), ("B",false,true), ("AB",true,true)] do
        let a := limit (left i) ea
        let b := limit (right j) eb
        IO.println s!"case {i},{j},{mask},{a},{b},{a+b}"

#eval emit
#print axioms boxFit
#print axioms localLimit
#print axioms capacity
#print axioms exampleLimit
end Place
