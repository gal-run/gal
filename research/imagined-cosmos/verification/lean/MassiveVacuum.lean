import Mathlib
import Mathlib.Analysis.SpecialFunctions.Gamma.Digamma

/-! The scalar field and finite gravitational input are explicit.
The three digamma error estimates are analytic inputs to the final exclusion.
The rational cell sign checks are performed in the Lean kernel. -/
set_option exponentiation.threshold 4096
set_option maxRecDepth 12000
set_option maxHeartbeats 4000000
namespace MassiveVacuum
noncomputable section

def stress (t D : ℝ) := t*(t-2)*D+4/3*t-29/15
def adjusted (t D α : ℝ) := stress t D-3*α*t
def physicalD (t ξ : ℝ) : ℝ :=
  let ν := ((9/4-(t+12*ξ):ℂ)^(1/2:ℂ))
  (Complex.digamma (3/2+ν)+Complex.digamma (3/2-ν)).re-Real.log t

theorem recurrence_of_actual_digamma (z : ℂ) (hz : ∀ m : ℕ, z ≠ -(m:ℂ)) :
    Complex.digamma (z+4) = Complex.digamma z + ∑ k∈Finset.range 4, (z+k)⁻¹ := by
  simpa using Complex.digamma_apply_add_nat hz 4

theorem rationalized_stress (t D : ℝ) (ht : 0<t) (h2 : t≠2) :
    stress t D/(t*(t-2)) = D+(4/3*t-29/15)/(t*(t-2)) := by
  unfold stress; field_simp [ht.ne',sub_ne_zero.mpr h2]; ring

theorem removable_division_point (D : ℝ) : stress 2 D=11/15 := by unfold stress; ring

theorem one_finite_coefficient (t D α : ℝ) (ht : 0<t) :
    adjusted t D α=0 ↔ α=stress t D/(3*t) := by
  unfold adjusted; rw [eq_div_iff (by positivity : (3:ℝ)*t≠0)]; constructor <;> intro h <;> linarith

theorem shifted_einstein_equation (F : ℝ → ℝ) (M x V W : ℝ)
    (a : 3*M*x=V+F x) (b : 3*M*x=V+W+F x) : W=0 := by linarith

theorem finite_terms_at_equal_curvature (x A B V : ℝ) :
    V+A+B*x = (V+A)+B*x := by ring

theorem de_sitter_quadratic_terms (R : ℝ) :
    2*R*(R/4)-R^2/2=0 ∧ 2*(R/4)^2-(4*(R/4)^2)/2=0 := by constructor <;> ring

theorem constant_and_newton_degeneracy (A B dA dB x y : ℝ) (hxy : x≠y)
    (h : A+B*x=A+dA+(B+dB)*x) (k : A+B*y=A+dA+(B+dB)*y) : dA=0 ∧ dB=0 := by
  have h₁ : dB*(x-y)=0 := by linarith
  have hz := (mul_eq_zero.mp h₁).resolve_right (sub_ne_zero.mpr hxy)
  exact ⟨by rw [hz] at h; linarith,hz⟩

theorem log_small (t : ℝ) (ht : 0<t) (h : t≤1/16) : t*Real.log (1+4/t)≤1 := by
  let r:=Real.sqrt t
  have hr : 0<r := Real.sqrt_pos.mpr ht
  have hr2 : r^2=t := Real.sq_sqrt ht.le
  have h₁ : 1+(4:ℝ)/t≤(1+2/r)^2 := by
    rw [←hr2]; field_simp [hr.ne']; nlinarith
  have h₂:=Real.log_le_log (by positivity : 0<1+(4:ℝ)/t) h₁
  rw [Real.log_pow] at h₂
  have h₃:=Real.log_le_sub_one_of_pos (by positivity : 0<1+(2:ℝ)/r)
  have h₄ : Real.log (1+4/t)≤4/r := by
    norm_num at h₂
    calc Real.log (1+4/t) ≤ 2*Real.log (1+2/r) := h₂
         _ ≤ 2*(1+2/r-1) := by linarith
         _ = 4/r := by ring
  have h₅ := mul_le_mul_of_nonneg_left h₄ ht.le
  have hr4 : r≤1/4 := by nlinarith
  calc t*Real.log (1+4/t)≤t*(4/r) := h₅
       _ = 4*r := by rw [←hr2]; field_simp
       _ ≤ 1 := by linarith

theorem small_stress (t D : ℝ) (ht : 0<t) (h : t≤1/16)
    (psi : D≤Real.log (1+4/t)-3/t) : 233/120≤ stress t D := by
  have a:=mul_le_mul_of_nonneg_left psi ht.le
  have b:=log_small t ht h
  have c : t*D≤ -2 := by
    have q : t*(Real.log (1+4/t)-3/t)=t*Real.log (1+4/t)-3 := by field_simp
    rw [q] at a; linarith
  have e:=mul_le_mul_of_nonpos_left c (by linarith : t-2≤0)
  unfold stress; nlinarith

def largePoly (u : ℝ) := 74/63+(2363/2520)*u+(171/140)*u^2-(27/4)*u^3+(81/14)*u^4
def largeD (u : ℝ) := -(4/3)*u-(11/15)*u^2-(92/315)*u^3+(99/280)*u^4+(27/14)*u^5-(81/28)*u^6

theorem spectral_powers (u : ℝ) :
    -(3*u)/2-(9*u^2-2*u)/12+(81*u^4-36*u^3+2*u^2)/120
    -(729*u^6-486*u^5+81*u^4-2*u^3)/252=largeD u := by unfold largeD; ring

theorem scaled_polynomial (t : ℝ) (ht : 0<t) :
    t*stress t (largeD (1/t))=largePoly (1/t) := by
  unfold stress largePoly largeD; field_simp [ht.ne']; ring

theorem large_remainder (t D : ℝ) (ht : 4≤t)
    (err : |D-largeD (1/t)|≤1/(5*t^4)) :
    |t*stress t D-largePoly (1/t)|≤(1/t)*(1-2/t)/5 := by
  have hp : 0<t := by linarith
  rw [←scaled_polynomial t hp]
  have eq : t*stress t D-t*stress t (largeD (1/t))=t^2*(t-2)*(D-largeD (1/t)) := by unfold stress; ring
  have hn : 0≤t^2*(t-2) := mul_nonneg (sq_nonneg t) (by linarith)
  rw [eq,abs_mul,abs_of_nonneg hn]
  calc t^2*(t-2)*|D-largeD (1/t)| ≤ t^2*(t-2)*(1/(5*t^4)) := mul_le_mul_of_nonneg_left err hn
       _ = (1/t)*(1-2/t)/5 := by field_simp

theorem large_stress (t D : ℝ) (ht : 4≤t)
    (err : |D-largeD (1/t)|≤1/(5*t^4)) : 1<t*stress t D := by
  have hp : 0<t := by linarith
  have e:=(abs_le.mp (large_remainder t D ht err)).1
  let u:=1/t
  have hu : 0≤u := by dsimp [u]; positivity
  have hb : u≤1/4 := by dsimp [u]; exact one_div_le_one_div_of_le (by norm_num) ht
  have h₃ : u^3≤(1/4:ℝ)^3 := pow_le_pow_left₀ hu hb 3
  change -(u*(1-2/t)/5)≤t*stress t D-largePoly u at e
  have eq : 2/t=2*u := by dsimp [u]; ring
  rw [eq] at e; unfold largePoly at e
  nlinarith [sq_nonneg u,pow_nonneg hu 4]

def negParts (t : ℝ) := 11/(2*(t+28))+121/(12*(t+28)^2)+5/(t+4)+7/(t+10)+9/(t+18)
def midCenter (t : ℝ) := Real.log (1+28/t)-negParts t+1/(6*(t+28))
def lowerY (l r : ℝ) (i : ℕ) := (i:ℝ)/64*(693/1000)-negParts l+1/(6*(r+28))-1/2500
def upperY (l r : ℝ) (j : ℕ) := (j:ℝ)/64*(694/1000)-negParts r+1/(6*(l+28))+1/2500

theorem parts_antitone (l t : ℝ) (hl : 0<l) (h : l≤t) : negParts t≤negParts l := by
  unfold negParts
  gcongr

theorem log_cell (l t r : ℝ) (i j : ℕ) (lp : 0<l) (lt' : l≤t) (tr : t≤r)
    (low : (2:ℝ)^i≤(1+28/r)^64) (high : (1+28/l)^64≤(2:ℝ)^j) :
    (i:ℝ)/64*(693/1000)≤Real.log (1+28/t) ∧ Real.log (1+28/t)≤(j:ℝ)/64*(694/1000) := by
  have tp : 0<t := lt_of_lt_of_le lp lt'
  have rp : 0<r := lt_of_lt_of_le tp tr
  have a:=Real.log_le_log (by positivity) low
  have b:=Real.log_le_log (by positivity) high
  rw [Real.log_pow,Real.log_pow] at a b
  have l₁ : Real.log (1+28/r)≤Real.log (1+28/t) := by
    apply Real.log_le_log (by positivity); gcongr
  have l₂ : Real.log (1+28/t)≤Real.log (1+28/l) := by
    apply Real.log_le_log (by positivity); gcongr
  have l₃:=mul_le_mul_of_nonneg_left (show (693:ℝ)/1000≤Real.log 2 by linarith [Real.log_two_gt_d9]) (Nat.cast_nonneg (α:=ℝ) i)
  have l₄:=mul_le_mul_of_nonneg_left (show Real.log 2≤(694:ℝ)/1000 by linarith [Real.log_two_lt_d9]) (Nat.cast_nonneg (α:=ℝ) j)
  constructor <;> push_cast at * <;> linarith

theorem mid_cell (t D l r : ℝ) (i j : ℕ) (lp : 0<l) (lt' : l≤t) (tr : t≤r)
    (low : (2:ℝ)^i≤(1+28/r)^64) (high : (1+28/l)^64≤(2:ℝ)^j)
    (posY : 0≤lowerY l r i)
    (fit : (if l≤2 then (l-2)*(r*upperY l r j) else (l-2)*(l*lowerY l r i))
        +61/15-5*r/3 ≥ 1/16)
    (top : (if r≤2 then 0 else (r-2)*(r*upperY l r j))+61/15-5*l/3 <61/15)
    (err : |D+3/t-midCenter t|≤1/2500) : 1/16≤ stress t D ∧ stress t D<61/15 := by
  have tp : 0<t := lt_of_lt_of_le lp lt'
  have rp : 0<r := lt_of_lt_of_le tp tr
  obtain ⟨a,b⟩:=log_cell l t r i j lp lt' tr low high
  obtain ⟨em,ep⟩:=abs_le.mp err
  have nl:=parts_antitone l t lp lt'
  have nr:=parts_antitone t r tp tr
  have il : 1/(6*(r+28))≤1/(6*(t+28)) := by gcongr
  have ir : 1/(6*(t+28))≤1/(6*(l+28)) := by gcongr
  let Y:=D+3/t
  have yl : lowerY l r i≤Y := by dsimp [Y,lowerY]; unfold midCenter at em; linarith
  have yu : Y≤upperY l r j := by dsimp [Y,upperY]; unfold midCenter at ep; linarith
  have yp:=le_trans posY yl
  have tl : l*lowerY l r i≤t*Y := mul_le_mul lt' yl posY tp.le
  have tu : t*Y≤r*upperY l r j := mul_le_mul tr yu yp rp.le
  have mono:=mul_le_mul_of_nonneg_right (sub_le_sub_right lt' 2) (mul_nonneg tp.le yp)
  have eq : stress t D=(t-2)*(t*Y)+61/15-5*t/3 := by dsimp [stress,Y]; field_simp; ring
  rw [eq]
  constructor
  · split_ifs at fit with h
    · have z:=mul_le_mul_of_nonpos_left tu (show l-2≤0 by linarith)
      linarith
    · have z:=mul_le_mul_of_nonneg_left tl (show 0≤l-2 by linarith)
      linarith
  · have m:=mul_le_mul_of_nonneg_right (sub_le_sub_right tr 2) (mul_nonneg tp.le yp)
    split_ifs at top with h
    · have z:=mul_nonpos_of_nonpos_of_nonneg (show t-2≤0 by linarith) (mul_nonneg tp.le yp)
      linarith
    · have z:=mul_le_mul_of_nonneg_left tu (show 0≤r-2 by linarith)
      linarith

theorem middle_stress (t D : ℝ) (lower : 1/16≤t) (upper : t≤4)
    (err : |D+3/t-midCenter t|≤1/2500) : 1/16≤ stress t D ∧ stress t D<61/15 := by
  by_cases cap0 : t≤(79/256)
  · apply mid_cell t D (1/16) (79/256) 417 564 (by norm_num) lower cap0 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor1 : (79/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap0)
  by_cases cap1 : t≤(71/128)
  · apply mid_cell t D (79/256) (71/128) 363 418 (by norm_num) floor1 cap1 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor2 : (71/128:ℝ)≤t := le_of_lt (lt_of_not_ge cap1)
  by_cases cap2 : t≤(205/256)
  · apply mid_cell t D (71/128) (205/256) 330 364 (by norm_num) floor2 cap2 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor3 : (205/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap2)
  by_cases cap3 : t≤(67/64)
  · apply mid_cell t D (205/256) (67/64) 306 331 (by norm_num) floor3 cap3 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor4 : (67/64:ℝ)≤t := le_of_lt (lt_of_not_ge cap3)
  by_cases cap4 : t≤(331/256)
  · apply mid_cell t D (67/64) (331/256) 288 307 (by norm_num) floor4 cap4 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor5 : (331/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap4)
  by_cases cap5 : t≤(197/128)
  · apply mid_cell t D (331/256) (197/128) 272 289 (by norm_num) floor5 cap5 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor6 : (197/128:ℝ)≤t := le_of_lt (lt_of_not_ge cap5)
  by_cases cap6 : t≤(457/256)
  · apply mid_cell t D (197/128) (457/256) 259 273 (by norm_num) floor6 cap6 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor7 : (457/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap6)
  by_cases cap7 : t≤(65/32)
  · apply mid_cell t D (457/256) (65/32) 248 260 (by norm_num) floor7 cap7 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor8 : (65/32:ℝ)≤t := le_of_lt (lt_of_not_ge cap7)
  by_cases cap8 : t≤(583/256)
  · apply mid_cell t D (65/32) (583/256) 238 249 (by norm_num) floor8 cap8 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor9 : (583/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap8)
  by_cases cap9 : t≤(323/128)
  · apply mid_cell t D (583/256) (323/128) 230 239 (by norm_num) floor9 cap9 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor10 : (323/128:ℝ)≤t := le_of_lt (lt_of_not_ge cap9)
  by_cases cap10 : t≤(1355/512)
  · apply mid_cell t D (323/128) (1355/512) 226 231 (by norm_num) floor10 cap10 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor11 : (1355/512:ℝ)≤t := le_of_lt (lt_of_not_ge cap10)
  by_cases cap11 : t≤(709/256)
  · apply mid_cell t D (1355/512) (709/256) 222 227 (by norm_num) floor11 cap11 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor12 : (709/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap11)
  by_cases cap12 : t≤(1481/512)
  · apply mid_cell t D (709/256) (1481/512) 218 223 (by norm_num) floor12 cap12 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor13 : (1481/512:ℝ)≤t := le_of_lt (lt_of_not_ge cap12)
  by_cases cap13 : t≤(193/64)
  · apply mid_cell t D (1481/512) (193/64) 215 219 (by norm_num) floor13 cap13 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor14 : (193/64:ℝ)≤t := le_of_lt (lt_of_not_ge cap13)
  by_cases cap14 : t≤(1607/512)
  · apply mid_cell t D (193/64) (1607/512) 211 216 (by norm_num) floor14 cap14 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor15 : (1607/512:ℝ)≤t := le_of_lt (lt_of_not_ge cap14)
  by_cases cap15 : t≤(835/256)
  · apply mid_cell t D (1607/512) (835/256) 208 212 (by norm_num) floor15 cap15 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor16 : (835/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap15)
  by_cases cap16 : t≤(1733/512)
  · apply mid_cell t D (835/256) (1733/512) 205 209 (by norm_num) floor16 cap16 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor17 : (1733/512:ℝ)≤t := le_of_lt (lt_of_not_ge cap16)
  by_cases cap17 : t≤(3529/1024)
  · apply mid_cell t D (1733/512) (3529/1024) 204 206 (by norm_num) floor17 cap17 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor18 : (3529/1024:ℝ)≤t := le_of_lt (lt_of_not_ge cap17)
  by_cases cap18 : t≤(449/128)
  · apply mid_cell t D (3529/1024) (449/128) 202 205 (by norm_num) floor18 cap18 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor19 : (449/128:ℝ)≤t := le_of_lt (lt_of_not_ge cap18)
  by_cases cap19 : t≤(3655/1024)
  · apply mid_cell t D (449/128) (3655/1024) 201 203 (by norm_num) floor19 cap19 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor20 : (3655/1024:ℝ)≤t := le_of_lt (lt_of_not_ge cap19)
  by_cases cap20 : t≤(1859/512)
  · apply mid_cell t D (3655/1024) (1859/512) 199 202 (by norm_num) floor20 cap20 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor21 : (1859/512:ℝ)≤t := le_of_lt (lt_of_not_ge cap20)
  by_cases cap21 : t≤(3781/1024)
  · apply mid_cell t D (1859/512) (3781/1024) 198 200 (by norm_num) floor21 cap21 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor22 : (3781/1024:ℝ)≤t := le_of_lt (lt_of_not_ge cap21)
  by_cases cap22 : t≤(961/256)
  · apply mid_cell t D (3781/1024) (961/256) 197 199 (by norm_num) floor22 cap22 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor23 : (961/256:ℝ)≤t := le_of_lt (lt_of_not_ge cap22)
  by_cases cap23 : t≤(3907/1024)
  · apply mid_cell t D (961/256) (3907/1024) 195 198 (by norm_num) floor23 cap23 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor24 : (3907/1024:ℝ)≤t := le_of_lt (lt_of_not_ge cap23)
  by_cases cap24 : t≤(1985/512)
  · apply mid_cell t D (3907/1024) (1985/512) 194 196 (by norm_num) floor24 cap24 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor25 : (1985/512:ℝ)≤t := le_of_lt (lt_of_not_ge cap24)
  by_cases cap25 : t≤(4033/1024)
  · apply mid_cell t D (1985/512) (4033/1024) 193 195 (by norm_num) floor25 cap25 (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]
  have floor26 : (4033/1024:ℝ)≤t := le_of_lt (lt_of_not_ge cap25)
  apply mid_cell t D (4033/1024) (4) 192 194 (by norm_num) floor26 upper (by norm_num) (by norm_num) _ _ _ err <;> norm_num [lowerY,upperY,negParts]

theorem small_upper (t D : ℝ) (ht : 0<t) (h : t≤1/16)
    (hy : 0≤D+3/t) : stress t D<61/15 := by
  have z:=mul_nonpos_of_nonpos_of_nonneg (show t-2≤0 by linarith) (mul_nonneg ht.le hy)
  have eq : stress t D=(t-2)*(t*(D+3/t))+61/15-5*t/3 := by unfold stress; field_simp; ring
  linarith

theorem large_upper (t D : ℝ) (ht : 4≤t)
    (err : |D-largeD (1/t)|≤1/(5*t^4)) : t*stress t D<2 := by
  have hp : 0<t := by linarith
  have e:=(abs_le.mp (large_remainder t D ht err)).2
  let u:=1/t
  have hu : 0≤u := by dsimp [u]; positivity
  have hb : u≤1/4 := by dsimp [u]; exact one_div_le_one_div_of_le (by norm_num) ht
  have h₂:=pow_le_pow_left₀ hu hb 2
  have h₄:=pow_le_pow_left₀ hu hb 4
  change t*stress t D-largePoly u≤u*(1-2/t)/5 at e
  have eq : 2/t=2*u := by dsimp [u]; ring
  rw [eq] at e; unfold largePoly at e
  nlinarith [pow_nonneg hu 3,sq_nonneg u]

theorem physical_minimal_bounds (t : ℝ) (ht : 0<t)
    (small : t≤1/16 → 0≤physicalD t 0+3/t ∧ physicalD t 0≤Real.log (1+4/t)-3/t)
    (mid : 1/16≤t → t≤4 → |physicalD t 0+3/t-midCenter t|≤1/2500)
    (large : 4≤t → |physicalD t 0-largeD (1/t)|≤1/(5*t^4)) :
    0<stress t (physicalD t 0) ∧ stress t (physicalD t 0)<61/15 := by
  by_cases hs : t≤1/16
  · exact ⟨lt_of_lt_of_le (by norm_num) (small_stress t _ ht hs (small hs).2),small_upper t _ ht hs (small hs).1⟩
  by_cases hm : t≤4
  · have h:=middle_stress t _ (le_of_not_ge hs) hm (mid (le_of_not_ge hs) hm)
    exact ⟨lt_of_lt_of_le (by norm_num) h.1,h.2⟩
  have h4 := le_of_not_ge hm
  have l:=large_stress t _ h4 (large h4)
  have u:=large_upper t _ h4 (large h4)
  constructor
  · by_contra! h
    linarith [mul_nonpos_of_nonneg_of_nonpos ht.le h]
  · by_contra! h
    nlinarith [mul_le_mul_of_nonneg_left h ht.le]

theorem negative_alpha_excluded (t D α : ℝ) (ht : 0<t) (hs : 0<stress t D) (ha : α≤0) :
    0<adjusted t D α := by unfold adjusted; nlinarith [mul_nonpos_of_nonpos_of_nonneg ha ht.le]

theorem species_bound (A H2 N total : ℝ) (h : 0<H2) (c : total<N*(61/15))
    (eq : A=H2*total) : A<H2*N*(61/15) := by
  nlinarith [mul_lt_mul_of_pos_left c h]

def fullS (t k D : ℝ) := t*(t+k-2)*D+(4/3-k)*t+1/15-(k-2)^2/2
def fullF (t k D e₁ e₂ : ℝ) :=
  ((t+k)^2/4-(t+k)+29/30)/t-((t+k)/2+e₂/30-1)-e₁*t/30-((t+k)/2-1)*D

theorem published_dictionary (t k D e₁ e₂ : ℝ) (ht : 0<t) :
   -2*t*fullF t k D e₁ e₂=fullS t k D+(1/2+e₁/15)*t^2+(e₂/15-4/3+k)*t := by
  unfold fullF fullS; field_simp [ht.ne']; ring

theorem equal_local_tidal_acceleration (H J L : ℝ) (h : L≠0) :
    H*L=J*L ↔ H=J := by exact mul_left_inj' h

theorem infrared_positive_side (w t s ε A : ℝ) (hs : 0<s) (ht : s≤t) (hw : 1≤w)
    (he : 0<ε) (ha : 0<A) : 1-w*(t/s)-ε*A<0 := by
  have hq : 1≤t/s := (le_div_iff₀ hs).mpr (by linarith)
  have hwq:=mul_le_mul_of_nonneg_left hq (le_trans (by norm_num) hw)
  nlinarith [mul_pos he ha]

theorem infrared_decay_identity (d r : ℝ) (a : r^2-3*r+d=0) : r*(3-r)=d := by nlinarith


/-- The differentiated Friedmann and stationarity equations contracted with dφ/dV.
    A is the contracted Jordan Hessian before subtracting the Planck-mass term. -/
theorem scalar_tensor_response (F h x v A B : ℝ) (hF : 0<F)
    (friedmann : 3*F*x=1+3*h*v) (field : A=6*x*v)
    (hessian : B=A-6*h*v^2/F) : x=1/(3*F)+h*B/2 := by
  have fid:=congrArg (fun z:ℝ => z*v) friedmann
  have fB : F*B=2*v := by field_simp [hF.ne'] at hessian; nlinarith [congrArg (fun z:ℝ=>F*z) field]
  field_simp [hF.ne']; nlinarith [congrArg (fun z:ℝ=>z*h) fB]

theorem stable_susceptibility (F h x B : ℝ) (hh : 0<h)
    (response : x=1/(3*F)+h*B/2) (stable : 0≤B) : 1/(3*F)≤x := by
  rw [response]; nlinarith [mul_nonneg hh.le stable]

theorem strict_screening_requires_negative_direction (F h x B : ℝ) (hh : 0<h)
    (response : x=1/(3*F)+h*B/2) (screen : x<1/(3*F)) : B<0 := by
  by_contra! hs
  linarith [stable_susceptibility F h x B hh response hs]

theorem exact_screening_curvature (F h B : ℝ) (hF : 0<F) (hh : 0<h)
    (response : 0=1/(3*F)+h*B/2) : B= -2/(3*F*h) := by
  field_simp [hF.ne',hh.ne'] at response ⊢; nlinarith

theorem many_field_contraction {n : ℕ} (q f Aq : Fin n → ℝ) (F h x : ℝ)
    (hF : 0<F) (fried : 3*F*x=1+3*h*∑ i,f i*q i)
    (stationary : ∀ i,Aq i=6*x*f i) :
    x=1/(3*F)+h*((∑ i,Aq i*q i)-6*h*(∑ i,f i*q i)^2/F)/2 := by
  apply scalar_tensor_response F h x (∑ i,f i*q i) (∑ i,Aq i*q i) _ hF fried _ rfl
  simp_rw [stationary,mul_assoc]
  simp only [Finset.mul_sum]

theorem einstein_potential_hessian_numerator (F p p₂ V u u₂ h : ℝ)
    (stationary : u=6*h*p) (energy : V=3*F*h) :
    u₂*F-u*p-2*V*p₂=F*(u₂-6*h*p₂)-6*h*p^2 := by rw [stationary,energy]; ring

theorem compensator_branches (F b m φ V h : ℝ) (nonzeroField : φ≠0)
    (field : (m-12*b*h)*φ=0) (energy : 3*h*(F+b*φ^2)=V+m*φ^2/2) :
    m=12*b*h ∧ 3*h*b*φ^2=3*h*F-V := by
  have e:=(mul_eq_zero.mp field).resolve_right nonzeroField
  constructor
  · linarith
  · have eq : m=12*b*h := by linarith
    rw [eq] at energy; nlinarith

theorem compensator_tachyon (b s : ℝ) (hb : 0<b) (hs : 0<s) :
    -(24*b*s)/(1+(1+6*b)*s)<0 := by
  exact div_neg_of_neg_of_pos (neg_lt_zero.mpr (by positivity)) (by positivity)

theorem jordan_einstein_growth (a rate : ℝ) (ha : 0≤a) :
   (1+6*a)*(rate^2+3*rate)-24*a=0 ↔ rate^2+3*rate-24*a/(1+6*a)=0 := by
  have h : 0<(1+6*a) := by positivity
  field_simp [h.ne']; constructor <;> intro q <;> nlinarith


/-- Obtain the response from actual differentiable solutions near the source V. -/
theorem stationary_branch_derivative (F U Fp Up φ h : ℝ → ℝ) (V χ q F₂ U₂ : ℝ)
    (pos : 0<F (φ V)) (dh : HasDerivAt h χ V) (dφ : HasDerivAt φ q V)
    (dF : HasDerivAt F (Fp (φ V)) (φ V)) (dU : HasDerivAt U (Up (φ V)) (φ V))
    (dp : HasDerivAt Fp F₂ (φ V)) (du : HasDerivAt Up U₂ (φ V))
    (fried : (fun v => 3*F (φ v)*h v) =ᶠ[nhds V] (fun v => U (φ v)+v))
    (field : (fun v => Up (φ v)) =ᶠ[nhds V] (fun v => 6*h v*Fp (φ v))) :
    χ=1/(3*F (φ V)) + h V/2*(q^2*(U₂-6*h V*F₂ - 6*h V*(Fp (φ V))^2/F (φ V))) := by
  have dL:=((dF.comp V dφ).const_mul 3).mul dh
  have dR:=(dU.comp V dφ).add (hasDerivAt_id V)
  have dE:=dL.unique (dR.congr_of_eventuallyEq fried)
  have dA:=du.comp V dφ
  have dB:=(dh.const_mul 6).mul (dp.comp V dφ)
  have dG:=dA.unique (dB.congr_of_eventuallyEq field)
  have hs:=field.self_of_nhds
  change Up (φ V)=6*h V*Fp (φ V) at hs
  change 3*(Fp (φ V)*q)*h V + 3*F (φ V)*χ = Up (φ V)*q+1 at dE
  change U₂*q=6*χ*Fp (φ V)+6*h V*(F₂*q) at dG
  rw [hs] at dE
  have c : 3*F (φ V)*χ=1+3*h V*(Fp (φ V)*q) := by linarith
  have g : q^2*(U₂-6*h V*F₂)=6*χ*(Fp (φ V)*q) := by nlinarith [congrArg (fun x:ℝ=>q*x) dG]
  have r:=scalar_tensor_response (F (φ V)) (h V) χ (Fp (φ V)*q)
           (q^2*(U₂-6*h V*F₂)) _ pos c g rfl
  rw [r]; ring


end
end MassiveVacuum
#print axioms MassiveVacuum.recurrence_of_actual_digamma
#print axioms MassiveVacuum.rationalized_stress
#print axioms MassiveVacuum.removable_division_point
#print axioms MassiveVacuum.one_finite_coefficient
#print axioms MassiveVacuum.shifted_einstein_equation
#print axioms MassiveVacuum.finite_terms_at_equal_curvature
#print axioms MassiveVacuum.de_sitter_quadratic_terms
#print axioms MassiveVacuum.constant_and_newton_degeneracy
#print axioms MassiveVacuum.log_small
#print axioms MassiveVacuum.small_stress
#print axioms MassiveVacuum.spectral_powers
#print axioms MassiveVacuum.scaled_polynomial
#print axioms MassiveVacuum.large_remainder
#print axioms MassiveVacuum.large_stress
#print axioms MassiveVacuum.parts_antitone
#print axioms MassiveVacuum.log_cell
#print axioms MassiveVacuum.mid_cell
#print axioms MassiveVacuum.middle_stress
#print axioms MassiveVacuum.small_upper
#print axioms MassiveVacuum.large_upper
#print axioms MassiveVacuum.physical_minimal_bounds
#print axioms MassiveVacuum.negative_alpha_excluded
#print axioms MassiveVacuum.species_bound
#print axioms MassiveVacuum.published_dictionary
#print axioms MassiveVacuum.equal_local_tidal_acceleration
#print axioms MassiveVacuum.infrared_positive_side
#print axioms MassiveVacuum.infrared_decay_identity
#print axioms MassiveVacuum.scalar_tensor_response
#print axioms MassiveVacuum.stable_susceptibility
#print axioms MassiveVacuum.strict_screening_requires_negative_direction
#print axioms MassiveVacuum.exact_screening_curvature
#print axioms MassiveVacuum.many_field_contraction
#print axioms MassiveVacuum.einstein_potential_hessian_numerator
#print axioms MassiveVacuum.compensator_branches
#print axioms MassiveVacuum.compensator_tachyon
#print axioms MassiveVacuum.jordan_einstein_growth
#print axioms MassiveVacuum.stationary_branch_derivative
