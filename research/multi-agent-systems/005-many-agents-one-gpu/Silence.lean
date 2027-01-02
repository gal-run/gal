-- Many agents and one GPU. All quantities are whole numbers: agents, calls, and ticks of time.
-- Four questions: how long is it silent when the answers come together, can a door prevent that, how many agents does the GPU need, and how full can it
-- be while they all move in step?
namespace Silence

-- 1. All answers have come at once. The agents' server shares its k processors equally, so after t ticks each of the N agents has had the same s ticks
-- of work. Together they can't have had more than k processors give in t ticks: N * s ≤ k * t. Nobody asks again with less than c ticks of work.

theorem silence {N k c s t : Nat} (supply : N * s ≤ k * t) (ready : c ≤ s) : N * c ≤ k * t :=
  Nat.le_trans (Nat.mul_le_mul_left N ready) supply

-- The machine is given back after g silent ticks. If k * g < N * c, nobody is ready by then.
theorem givenBack {N k c s g : Nat} (supply : N * s ≤ k * g) (long : k * g < N * c) : s < c :=
  Nat.lt_of_not_le fun ready => Nat.not_le.mpr long (silence supply ready)

-- More agents don't help. They make the silence longer.
theorem moreAgents {N M k c g : Nat} (more : N ≤ M) (long : k * g < N * c) : k * g < M * c :=
  Nat.lt_of_lt_of_le long (Nat.mul_le_mul_right c more)

-- 2. The door. running questions are under way, firsts of them are an agent's first one, and waiting agents stand at the door with theirs.

def opens (floor newcomers running firsts waiting : Nat) : Nat :=
  if running < floor then min waiting (floor - running)
  else if firsts < newcomers then min waiting (newcomers - firsts)
  else 0

-- After every look at least floor questions are under way, or everybody is in.
theorem underWay (floor newcomers running firsts waiting : Nat) :
    min floor (running + waiting) ≤ running + opens floor newcomers running firsts waiting := by
  unfold opens
  split
  · omega
  · omega

-- So the GPU is never silent after a look while somebody waits at the door.
theorem neverSilent (floor newcomers running firsts waiting : Nat) (some : 0 < floor) (waits : 0 < waiting) :
    0 < running + opens floor newcomers running firsts waiting := by
  have h := underWay floor newcomers running firsts waiting
  omega

-- And newcomers don't come together: above the floor no more than newcomers of them are without an answer.
theorem notTogether (floor newcomers running firsts waiting : Nat) (enough : floor ≤ running) :
    firsts + opens floor newcomers running firsts waiting ≤ max firsts newcomers := by
  unfold opens
  split
  · omega
  · split <;> omega

-- 3. How many agents. In T ticks the GPU answers X calls. Each takes s ticks of it. An agent needs at least r ticks for an answer and z until it asks again,
-- so N agents make X * (r + z) ≤ N * T. With fewer than (r + z) / s agents the GPU can't be full.
theorem tooFew {N s r z X T : Nat} (pace : X * (r + z) ≤ N * T) (few : N * s < r + z) (time : 0 < T) : X * s < T := by
  refine Nat.lt_of_not_le fun full => ?_
  have h1 : T * (r + z) ≤ X * s * (r + z) := Nat.mul_le_mul_right _ full
  have h2 : X * s * (r + z) ≤ N * s * T := by
    calc X * s * (r + z) = s * (X * (r + z)) := by rw [Nat.mul_comm X s, Nat.mul_assoc]
      _ ≤ s * (N * T) := Nat.mul_le_mul_left s pace
      _ = N * s * T := by rw [← Nat.mul_assoc, Nat.mul_comm s N]
  have h3 : N * s * T < (r + z) * T := Nat.mul_lt_mul_of_pos_right few time
  have h4 : T * (r + z) = (r + z) * T := Nat.mul_comm _ _
  omega

-- And the other way round: whatever the agents do, N of them wait and work at least N * s ticks for each call. Beyond the point where the GPU is full
-- another agent adds s ticks to every round of everybody.
theorem rounds {N s R z X T : Nat} (all : N * T ≤ X * (R + z)) (most : X * s ≤ T) (time : 0 < T) : N * s ≤ R + z := by
  have h1 : N * s * T ≤ (R + z) * T := by
    calc N * s * T = N * T * s := by rw [Nat.mul_assoc, Nat.mul_comm s T, ← Nat.mul_assoc]
      _ ≤ X * (R + z) * s := Nat.mul_le_mul_right s all
      _ = X * s * (R + z) := by rw [Nat.mul_assoc, Nat.mul_comm (R + z) s, ← Nat.mul_assoc]
      _ ≤ T * (R + z) := Nat.mul_le_mul_right _ most
      _ = (R + z) * T := Nat.mul_comm _ _
  exact Nat.le_of_mul_le_mul_right h1 time

-- 4. In step. All N agents ask together, and the GPU works N * s ticks for them. Then the server works N * c ticks of a processor for their commands, with
-- k processors, and nobody asks meanwhile. So a round of T ticks has k * (N * s) + N * c ≤ k * T. The share N * s / T is at most s * k / (s * k + c).
-- The number of agents isn't in it.
theorem inStep {N s c k T : Nat} (round : k * (N * s) + N * c ≤ k * T) : N * s * (s * k + c) ≤ T * (s * k) := by
  calc N * s * (s * k + c) = s * (k * (N * s) + N * c) := by
        simp [Nat.mul_add, Nat.mul_comm, Nat.mul_left_comm]
    _ ≤ s * (k * T) := Nat.mul_le_mul_left s round
    _ = T * (s * k) := by simp [Nat.mul_comm, Nat.mul_left_comm]

#print axioms silence
#print axioms givenBack
#print axioms moreAgents
#print axioms underWay
#print axioms neverSilent
#print axioms notTogether
#print axioms tooFew
#print axioms rounds
#print axioms inStep

-- What the program has to agree with: how many the door lets in, the first tick at which somebody can ask again, and the share in step in thousandths.
def firstQuestion (N k c : Nat) : Nat := (N * c + k - 1) / k

def examples : IO Unit := do
  for floor in [1, 3, 8] do
    for newcomers in [1, 2] do
      for running in [:11] do
        for firsts in [:min running 3 + 1] do
          for waiting in [:7] do
            IO.println s!"door {floor} {newcomers} {running} {firsts} {waiting} {opens floor newcomers running firsts waiting}"
  for N in [4, 8, 16, 24, 44, 64] do
    for k in [1, 2, 4] do
      for c in [1, 3, 10] do
        IO.println s!"silence {N} {k} {c} {firstQuestion N k c}"
  for s in [9, 30] do
    for c in [100, 300, 500] do
      for k in [4, 16] do
        IO.println s!"step {s} {c} {k} {s * k * 1000 / (s * k + c)}"
#eval examples

end Silence
