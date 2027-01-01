import Std

-- Exhaustive enumeration without compression. A prefix may be omitted even
-- when a placement fits. The order of inputs is fixed in the protocol.
abbrev Cost := Nat × Nat × Nat

def menus : Array (List Cost) := #[
  [], [(1,0,0)], [(0,1,1)], [(1,0,1),(0,1,1)], [(2,0,0),(0,2,0)], [(0,0,1)]]

def best (a b s : Nat) : List (List Cost) → Nat
  | [] => 0
  | opts :: rest =>
    opts.foldl (fun n (x,y,z) =>
      if x ≤ a ∧ y ≤ b ∧ z ≤ s then max n (1 + best (a-x) (b-y) (s-z) rest)
      else n) (best a b s rest)

def main : IO Unit := do
  IO.println "menu,room,count"
  for m in [:216] do
    let jobs := [menus[m / 36]!, menus[m / 6 % 6]!, menus[m % 6]!]
    for r in [:64] do
      let n := best (r / 16) (r / 4 % 4) (r % 4) jobs
      IO.println s!"{m},{r},{n}"
