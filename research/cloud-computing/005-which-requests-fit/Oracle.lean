import Decision
open Decision

abbrev Cost := Nat × Nat × Nat
abbrev Plan := Nat × Cost

def feasible (d c : Cost) : Bool :=
  d.1 ≤ c.1 && d.2.1 ≤ c.2.1 && d.2.2 ≤ c.2.2

def plus (a b : Cost) : Cost := (a.1 + b.1, a.2.1 + b.2.1, a.2.2 + b.2.2)

def plans : List (List Cost) → List Plan
  | [] => [(0,(0,0,0))]
  | choices :: rest =>
    (plans rest).flatMap fun (k,d) =>
      (k,d) :: choices.map fun x => (k+1, plus d x)

def menus : List (String × List (List Cost)) :=
  let flexible := [(1,0,1),(0,1,1)]
  [("flexible", [flexible,flexible]),
   ("pinned", [[(1,0,1)],[(0,1,1)]]),
   ("mixed", [[(1,0,1),(0,2,1)],[(1,0,0)],[(0,1,1)]])]

def cells := (List.range 27).map fun i => (i / 9, (i / 3) % 3, i % 3)

def main : IO Unit := do
  IO.println "menu,left,right,fixed,adaptive,possible"
  for (name, choices) in menus do
    let ps := plans choices
    for (a,i) in cells.zipIdx do
      for (b,j) in cells.zipIdx do
        if i ≤ j then
          let count := fun c => maximum (fun p : Plan => feasible p.2 c) Prod.fst ps
          let joint := maximum (fun p : Plan => feasible p.2 a && feasible p.2 b) Prod.fst ps
          let x := count a
          let y := count b
          IO.println s!"{name},{i},{j},{joint},{min x y},{max x y}"
