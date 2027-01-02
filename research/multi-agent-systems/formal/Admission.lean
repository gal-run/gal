/- A claim is one atomic observation and state change. The caller establishes
   readiness, including ownership, decision validity and dependency checks. -/
import Std

namespace Admission

structure State where
  ready : Bool
  cancelled : Bool
  failed : Bool
  pause : Bool
  width : Nat
  running : Nat
  pending : Nat

def permitted (s : State) : Prop :=
  s.ready = true ∧ s.cancelled = false ∧ s.failed = false ∧
  s.running < s.width ∧ s.pending < s.width ∧
  (s.pause = true → s.running = 0 ∧ s.pending = 0)

instance (s : State) : Decidable (permitted s) := by unfold permitted; infer_instance

def take (s : State) : State :=
  if permitted s then {s with ready := false, running := s.running + 1} else s

theorem exclusive (s : State) : ¬ permitted (take s) := by
  unfold take
  split
  · simp [permitted]
  · assumption

theorem capacity (s : State) (h : permitted s) : (take s).running ≤ s.width := by
  simp [take, h]
  exact h.2.2.2.1

theorem stop (s : State) (h : s.pause = true) (q : 0 < s.pending) : ¬ permitted s := by
  intro yes
  exact Nat.ne_of_gt q (yes.2.2.2.2.2 h).2

theorem closed (s : State) (h : s.cancelled = true ∨ s.failed = true ∨ s.ready = false) :
    ¬ permitted s := by
  unfold permitted
  rcases h with h | h | h <;> simp [h]

theorem threshold (s : State) (h : s.width ≤ s.pending ∨ s.width ≤ s.running) :
    ¬ permitted s := by
  unfold permitted
  omega

theorem idle (w : Nat) (hw : w > 0) (pause : Bool) :
    permitted ⟨true, false, false, pause, w, 0, 0⟩ := by simp [permitted, hw]

-- Policy for reserving a batch from ready candidates. Subtraction saturates at zero.
def room (s : State) (serial : Bool) : Nat :=
  if permitted s then
    let free := s.width - (s.running + s.pending)
    if serial || s.pause then min free 1 else free
  else 0

theorem within (s : State) (serial : Bool) (h : 0 < room s serial) :
    room s serial + s.running + s.pending ≤ s.width := by
  have upper : room s serial ≤ s.width - (s.running + s.pending) := by
    simp only [room]
    split
    · split <;> omega
    · omega
  omega

theorem affordable (budget cost : Nat) (h : cost ≤ budget) :
    budget - cost + cost = budget := Nat.sub_add_cancel h

#print axioms exclusive
#print axioms capacity
#print axioms stop
#print axioms closed
#print axioms threshold
#print axioms idle
#print axioms within
#print axioms affordable

def casesToCheck : IO Unit := do
  for free in [false, true] do
    for cancelled in [false, true] do
      for failed in [false, true] do
        for pause in [false, true] do
          for w in [1, 2, 4] do
            for busy in [0, 1, 2, 4] do
              for waiting in [0, 1, 2, 4] do
                let s := State.mk free cancelled failed pause w busy waiting
                let yes := decide (permitted s)
                IO.println s!"case {free} {cancelled} {failed} {pause} {w} {busy} {waiting} {yes} {room s false} {room s true}"

#eval casesToCheck
end Admission
