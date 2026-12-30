-- The contract is over already classified intervals in whole milliseconds.
-- No assumption about how a model, operating system or filesystem logs them.
namespace TimeSpec

structure Elapsed where
  waiting : Nat
  tools : Nat
  model : Nat
  stopped : Nat

def plus (a b : Elapsed) : Elapsed :=
  ⟨a.waiting + b.waiting, a.tools + b.tools, a.model + b.model, a.stopped + b.stopped⟩

def total (t : Elapsed) := t.waiting + t.tools + t.model + t.stopped

theorem conserves (a b : Elapsed) : total (plus a b) = total a + total b := by
  simp only [total, plus, Nat.add_comm, Nat.add_left_comm]

theorem orderIndependent (a b : Elapsed) : plus a b = plus b a := by
  simp only [plus, Nat.add_comm]

def select (hit : Bool) (a : Elapsed) := if hit then a else ⟨0,0,0,0⟩

theorem exactSubset (a : Elapsed) : select true a = a ∧ total (select false a) = 0 :=
  ⟨rfl, rfl⟩

def usable (days size : Nat) (valid : Bool) : Bool :=
  decide (1 ≤ days ∧ days ≤ 365 ∧ size ≤ 4194304) && valid

theorem bounds (d n : Nat) (v : Bool) :
    usable d n v = true ↔ 1 ≤ d ∧ d ≤ 365 ∧ n ≤ 4194304 ∧ v = true := by
  simp [usable, and_assoc]

-- A file read or a clear issues a fresh generation. Ignore stale completions.
def commit (issued current prior result : Nat) :=
  if issued = current then result else prior

theorem latest (c previous data : Nat) : commit c c previous data = data := by simp [commit]
theorem afterClear (a b data : Nat) (h : a < b) : commit a b 0 data = 0 := by
  simp [commit, Nat.ne_of_lt h]
theorem afterReplace (a b old first second : Nat) (h : a < b) :
    commit a b (commit b b old second) first = second := by
  simp [commit, Nat.ne_of_lt h]

def minutes (w p m s : Nat) : Elapsed := ⟨w * 60000,p * 60000,m * 60000,s * 60000⟩
def api := minutes 5 20 16 60
def shop := plus (minutes 30 60 52 610) (minutes 0 0 30 0)

theorem fixture : total (plus shop api) = 883 * 60000 := by decide
end TimeSpec

#print axioms TimeSpec.conserves
#print axioms TimeSpec.orderIndependent
#print axioms TimeSpec.exactSubset
#print axioms TimeSpec.bounds
#print axioms TimeSpec.latest
#print axioms TimeSpec.afterClear
#print axioms TimeSpec.afterReplace
#print axioms TimeSpec.fixture

open TimeSpec
def main : IO Unit := do
  for t in [api,shop,plus shop api] do
    IO.println s!"group {t.waiting} {t.tools} {t.model} {t.stopped} {total t}"
  for days in [0,1,7,365,366] do
    for size in [4194303,4194304,4194305] do
      for valid in [false,true] do
        IO.println s!"bound {days} {size} {valid} {usable days size valid}"
  for issued in [1,2,3] do
    for current in [1,2,3] do
      if issued ≤ current then
        IO.println s!"apply {issued} {current} {commit issued current 0 1}"
