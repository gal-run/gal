import Windows
open Windows

def choices (n c : Nat) (ranges : Bool) : List Source :=
  (List.range (n*c+1)).flatMap fun lo =>
    (List.range (if ranges then n*c-lo+1 else 1)).map fun d => ⟨c,lo,lo+d⟩

def rows (n : Nat) (ranges : Bool) : List Nat → List (List Source)
  | [] => [[]]
  | c::cs => (choices n c ranges).flatMap fun a =>
    (rows n ranges cs).map fun tail => a::tail

def dual (n : Nat) (r : Source) : Source := ⟨r.cap, n*r.cap-r.hi, n*r.cap-r.lo⟩

def main : IO Unit := do
  for n in [1,2,3,4] do
    for cs in [[1,1],[1,2],[2,2],[1,1,1]] do
      for rs in rows n (n ≤ 3 && cs == [1,2]) cs do
        let key := String.intercalate "/" (rs.map fun r => s!"{r.cap}.{r.lo}.{r.hi}")
        for q0 in List.range cs.sum do
          for m in List.range (n+1) do
            let small := m - best (rs.map (dual n)) (cs.sum-q0) m
            let big := best rs (q0+1) m
            IO.println s!"{n},{key},{q0+1},{m},{small},{big}"
