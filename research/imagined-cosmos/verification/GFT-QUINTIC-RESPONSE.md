# Which fluctuations determine the quintic interaction?

The Neutral Sextic Condensate Model needs an independently normalized interaction strength before it can predict an absolute curvature. Two peer-reviewed Lorentzian group-field calculations address different parts of that problem. Jercher, Marchetti and Pithis derive scalar cosmological perturbations in a regime where the microscopic interactions are neglected. Dekhil, Jercher and Pithis retain both quintic vertices in an interacting mean-field phase analysis. We use the second action to derive a conditional matching observable and to test its sensitivity to higher operators. The numerical checks in this chapter use exact rational arithmetic. [Jercher, Marchetti and Pithis, *Physical Review D* 109, 066021 (2024)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.109.066021) · [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

## Two-point response has a common scaling freedom

Fix the regulator, kinetic kernel and normalization of the real field coordinates. Write the action as a quadratic form plus homogeneous quintic polynomials with couplings $\lambda_i$. At a stationary background $\bar\Phi$, rescale all couplings and both background fields by
$$
 \lambda_i\longmapsto t\lambda_i,\qquad \bar\Phi\longmapsto t^{-1/3}\bar\Phi,\qquad t>0 .
$$
The quadratic and quintic forces acquire the same factor $t^{-1/3}$. The new background is stationary. Every interaction contribution to the Hessian has degree three in the background and is invariant. Hence the Gaussian inverse propagator, including its mixed entries, is identical along this family at fixed kinetic normalization. This leaves dependence on the ratio of the two couplings. A calibrated background amplitude would supply extra information. The common rescaling and the two interacting fields are explicit in the published two-vertex construction in Eqs. (76)–(85). The matching argument here uses its polynomial action.

For the spatial and timelike homogeneous coordinates $s,b$, absorb the fixed group-volume factor $V_L^{10}$ into $g,h$. The zero-mode action and stationary equations are
$$
 S=\tfrac12\mu_s s^2+\tfrac12\mu_b b^2+g s b^4+h b^5 ,
$$
$$
 \mu_s s+g b^4=0,\qquad \mu_b b+4g s b^3+5h b^4=0 .
$$
The first mixed inverse response is $B=\partial_s\partial_b S=4g b^3$. A third-order vertex with one spatial and two timelike insertions gives $T=\partial_s\partial_b^2 S=12g b^2$. At nonzero $B,T$ these imply
$$
 b=\frac{3B}{T},\qquad g=\frac{T^3}{108 B^2},\qquad
 s=-\frac{Bb}{4\mu_s},\qquad h=-\frac{\mu_b b+B s}{5b^4}.
$$
Recovering the original $\lambda_{(4,1)}$ also requires the physical regulator-volume matching. $T$ is a derivative of the effective action in specified field coordinates. Using a measured connected three-point function would require the propagators needed to amputate its external legs and a map to those coordinates. The fluctuation of an observed galaxy density is a different operator.

The mixed fourth-order vertex $U=\partial_s\partial_b^3 S$ gives a further test, $BU/T^2=2/3$. The ratio is unchanged by separate linear normalizations of $s$ and $b$. On the nonzero branch, a tree fluctuation vertex with $d$ legs scales as $t^{(d-2)/3}$. In a connected diagram with $n$ external legs and $L$ loops, summing the vertex powers gives $(n-2+2L)/3$, with fixed Gaussian propagators and regulators. Loop corrections can therefore lift the two-point scaling freedom. This count supplies no convergence or continuum renormalization claim.

## When the inverse fails

At $\mu_s=-2$ and $\mu_b=-1$ the example $s=1$, $b=2$, $g=1/8$, $h=-1/40$ gives $(S_{ss},S_{sb},S_{bb})=(-2,4,1)$. The Hessian is indefinite. We use this stationary branch to test identifiability, with no assumption about a physical ground state. Four choices of the common scaling span a factor of 216 in $g$ with exactly this same Hessian. Their measured cubic vertices differ and recover each input coupling through the inverse above.

For a control beyond the quintic truncation, add $u s b^6+v b^6$ to the polynomial. These homogeneous controls illustrate sensitivity to extra operators. Their tensor structure in the full theory would require a separate derivation. At fixed $B$ and $T$ its mixed derivatives instead give
$$
 u=\frac{bT-3B}{12b^5},\qquad g=\frac{5B-bT}{8b^3}.
$$
The stationary spatial equation fixes $s$. The timelike stationarity and the measured $S_{bb}$ fix $h,v$ for any chosen $b\ne0$. Taking $B=4$, $T=6$ and $S_{bb}=1$ produces the following exact controls. Each row has the same full two-coordinate Hessian and the same mixed cubic vertex.

| Timelike mean $b$ | Mixed quintic $g$ | $BU/T^2$ |
|---:|---:|---:|
| 1 | $7/4$ | $-2$ |
| 2 | $1/8$ | $2/3$ |
| 3 | $1/108$ | $22/27$ |

The largest and smallest quintic couplings differ by a factor of 189. Measuring $U$ distinguishes these examples. Agreement with the pure-quintic ratio at one point would still be a necessary consistency check for that truncation. To avoid using the inverse formula to generate its own evidence, the replay reconstructs each derivative by interpolation of sampled action values. [Exact replay](results/gft-quintic-response.json) · [Program](python/gft_quintic_response.py)

## What the published perturbations can constrain

The 2024 perturbation calculation makes the negligible-interaction assumption explicitly in its derivation and Assumption DS4. The two causal sectors can still correlate through the chosen entangled state. At fixed state, kinetic data and clock, the retained equations contain neither quintic coupling. Varying a dropped coupling gives zero response within this truncation. A coupling-dependent state, an independently justified map to a physical observable, or interaction corrections would change that statement. The calculation therefore supplies no measurement of the normalized $B,T,U$ required here. The 2025 interacting calculation supplies an action and correlations under mean-field assumptions. Its parameters specify a phase analysis and have yet to be matched to such a measured triple. [Published perturbation calculation](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.109.066021) · [Published interacting model](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

The next physical test is to compute or constrain this triple for the same normalized group-field mode and clock, including the higher operators generated at that scale. Only after controlling those terms can the inferred coupling enter a cosmological scale prediction. No acceleration data enter the inversion. The source comparison, exact checks and conclusion in this chapter are independent of the null-cone preprint.
