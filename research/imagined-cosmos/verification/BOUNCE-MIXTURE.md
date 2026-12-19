# Which interaction does the curvature of a quantum bounce measure?

A homogeneous sextic–octic condensate has two interaction coefficients. Within that model, two bounce curvatures fix both if the free-sector constants and proper clock are known. We construct two different local interaction laws at identical mass, volume quantum, regional bounce radii and individual clock charges. Their aggregate curvatures $R_b$ and $\ddot R_b$ agree exactly. A fourth proper-time derivative separates the laws. Allowing a tenth-power interaction produces an interval of indistinguishable homogeneous bounces and a signed prediction at every larger common volume. All numbers below come from synthetic data. [Protocol and sequence of tests](BOUNCE-MIXTURE-PROTOCOL.md) · [Lean proofs](lean/BounceMixtures.lean) · Inputs (not in this repository; see README) · [Results](results/bounce-mixture.json)

## Dynamics and clocks

Pang and Oriti's single-mode radial field equation and scalar-time energy integral motivate our effective interaction, with attractive sextic strength $g=-\lambda>0$ and stabilizing octic $h=\mu\ge0$. The paper treats these as phenomenological parameters. We extend the single mode to independently evolving cells with common microscopic coefficients. Gerhardt, Oriti and Wilson-Ewing derived separate-universe perturbations for small, long-wavelength fluctuations of a GFT condensate. Our nonlinear examples extend that modeling assumption and lack a controlled error estimate for neglected gradients and shear. [Pang and Oriti, *Classical and Quantum Gravity* 42, 155003](https://doi.org/10.1088/1361-6382/adecdb) · [Gerhardt, Oriti and Wilson-Ewing, *Physical Review D* 98, 066011](https://doi.org/10.1103/PhysRevD.98.066011)

Each cell starts at radial rest at the common proper time $t=0$. Set $z_i=r_{b,i}^2$, $\omega_i=Q_i/z_i$, $v>0$ the quantum of volume and $x_i=r_i^2/z_i$. The scalar-time equations and canonical lapse are
$$
r_i''=Q_i^2/r_i^3+m^2r_i+g r_i^5-h r_i^7,\qquad
dt_i/d\chi_i=v r_i^2/Q_i .
$$
The initial volume weights are $w_i=z_i/\sum_jz_j$. At equal elapsed local proper time define $X=\sum_i w_i x_i$. Here $R=2\ddot X/X-(2/3)(\dot X/X)^2$ is the Ricci scalar of the flat FLRW metric constructed from the aggregate volume. Individual regions have their own spacetime Ricci scalars.

Writing $k_i=\omega_i/v$ gives $A_i=4k_i^2m^2/9$, $B_i=4k_i^2\omega_i^2/9$, $C_i=4k_i^2g z_i^2/27$, $D_i=k_i^2h z_i^3/9$. Each cell obeys $\ddot x=G(x)$, with
$$
G(x)=\tfrac92[(A-B+C-D)x^{-2}+2B x^{-3}+2Cx-3Dx^2].
$$
At $x=1$, let $s=A+B+3C-4D$, $K=A+2B$, $u=G(1)=9s/2$, $b=G'(1)=-9(K+2D)$ and $c=G''(1)=9(6A+18B+6C-12D)/2$. The second, fourth and sixth volume derivatives are $u$, $bu$ and $b^2u+3cu^2$. Write $U,V,W$ for their weighted means. Then $R_b=2U$, $\ddot R_b=2V-10U^2/3$ and $R_b^{(4)}=2W+28U^3-58UV/3$. Time-reversal symmetry at radial rest removes the odd derivatives.

## A sign test across regions

The homogeneous inverse applied to the aggregate gives $D_{\rm fit}=(-V/(9U)-\langle K\rangle)/2$. Therefore
$$
\mathcal N=2\langle s\rangle D_{\rm fit}-{\rm Cov}(s,K)=2\langle sD\rangle .
$$
For positive weights, regular bounces $s_i>0$ and $D_i\ge0$, this statistic is positive exactly when at least one region has $D_i>0$. A common $K$ makes $D_{\rm fit}$ a weighted mean with weights proportional to $w_i s_i$. Variation in $K$ can create a positive fit with every $D_i=0$. Independently determining the covariance requires regional curvatures $R_{b,i}/9$ and local free-sector calibrations in the same state. A positive measured $\mathcal N$ determines the sign only when its total absolute uncertainty is smaller than that value. Separate deterministic bounds on the two terms add in the worst case. The covariance is bounded in magnitude by $\sigma_s\sigma_K$. For independently known common $m,v$, $B_i=A_i^2/\alpha$ with $\alpha=4(m^2)^2/(9v^2)$, hence $\langle B\rangle-\langle A\rangle^2/\alpha={\rm Var}(A)/\alpha$ checks for varying clock density.

For common initial clock rates, averaging at equal scalar-clock values and applying the global canonical lapse increases the fourth volume derivative by $4\,{\rm Var}(u)$ relative to equal local proper times. The inferred octic shifts by $-{\rm Var}(s)/\langle s\rangle$. Our pure-sextic control gives zero in proper time and $-4/63$ on the scalar slices.

When $A,B$ are common and all $D_i=0$, both proper-time curvatures coincide with their homogeneous values at $C=\langle C\rangle$. The first difference in even curvature derivatives is
$$
\Delta R_b^{(4)}=12\langle(u-U)^2(u+2U)\rangle+(108A+432B)\,{\rm Var}(u).
$$
It is positive for nonuniform $u$ on regular bounces with $A,B\ge0$. Our control gives 960 in model units, above its lower bound 816. With differing clock rates a purely sextic model already yields a positive apparent octic at a relative clock contrast of one part in a thousand. The corrected statistic is exactly zero there.

## Two distinct interactions at identical lower-order inputs

Take $v=m^2=1$, $z=(1,2)$, $\omega=(1,2)$ and weights $(1,2)/3$. The pair has $(g,h)=(1/2,0)$ and $(g,h)=(225957/1984,114213/1984)$. Every cell is a regular bounce in both models. Fixing the first aggregate curvature determines $g$ linearly in $h$. Fixing the second curvature derivative then gives
$$
h\left(\frac{13844}{243}-\frac{7936}{8019}h\right)=0 .
$$
These are all roots for these state data and these two common couplings. Both models give $R_b=78$, $\ddot R_b=-15862$ and a positive homogeneous fit $D_{\rm fit}=748/351$. Regional curvatures distinguish them. The corrected statistic is zero in the pure sextic and $304568/2511$ in its rival.

| Prediction | Pure sextic | Stabilizing octic |
|---|---:|---:|
| $R_b^{(4)}/R_b^3$ | 32.682715 | 31.096190 |
| $X(0.06)$ | 1.0675678415 | 1.0675117636 |

The shape ratio is invariant under constant changes of time units. An absolute uncertainty below 0.79326 separates the two ideal shape intervals. At proper time 0.06 in the stipulated units, the half-separation in normalized volume is $2.804\times10^{-5}$. An observational transfer function from a primordial bounce is still needed. This example has substantial contrast. Increasing both $z_i$ by a factor $L$ and decreasing $g,h$ by $L^2,L^3$ respectively preserves the dynamics and makes the numerical bare couplings small. This rescaling supplies no bound on omitted interactions.

An independent rational series calculation solves the scalar-time radial equation, integrates the lapse and inverts the proper-time series. It reproduces all three volume derivatives in both universes. Two independent DOP853 formulations agree on the evolved normalized volumes to better than $10^{-11}$. The signed identities passed in 120 reproducible sampled families. On the additional prescribed grid of 450 states with two through six regions and linear input profiles, 14 of the 90 two-region states possessed a distinct regular positive-octic partner. All 14 separated at the fourth curvature derivative. No such partner occurred among the 360 three- through six-region linear-profile states in this grid. These counts describe the sampled inputs. They supply no probability for the actual universe. [Numerical methods](python/bounce_mixture.py)

## A continuous family of homogeneous universes

Add a tenth-power potential. Its positive stabilizing coefficient induces $-E(x^2-x^{-3})$ in $H^2$, with $E=4Q^2\nu r_b^4/(45v^2)$ for radial force $-\nu r^9$. Holding $A,B$ fixed and starting from $C,D$, the family
$$
(C_E,D_E,E)=(C-5E/3,D-5E/2,E)
$$
preserves $F'(1)$ and $F''(1)$ for $F=H^2$. Its coefficients keep their physical signs on an interval if $C,D>0$. For any larger volume on a common expanding branch,
$$
F_E(x)-F_0(x)=-\frac{E(x-1)^3(6x^2+3x+1)}{6x^3}.
$$
The sign is strictly negative for every $E>0$. At $x=2$ the change in squared expansion rate is $-31E/48$. A rate measurement here identifies the member of this family, with absolute uncertainty in $E$ equal to $48/31$ times the uncertainty in the squared-rate difference for fixed baseline, volume ratio and units. The whole interval $0\le E\le0.04$ reaches $x=2$ for $A=B=C=1$, $D=0.1$. Direct radial integrations at five points reproduce the predicted rates. This construction identifies exactly which interaction-order assumption made the two-curvature inverse unique.

The microscopic interaction strengths, quantum state and accuracy of the gradient expansion require independent physics. The stability sign inferred from $\mathcal N$ applies within the sextic–octic truncation. The observed scale of acceleration remains unexplained. No Euclid or DESI holdout data were opened for this unit.

Run the Lean source in the project's Lean environment. From the research root, run <code>python verification/python/bounce_mixture.py</code> with NumPy and SciPy installed. The default input is the checked-in JSON. The figure script takes the results JSON and the output SVG as arguments and requires Matplotlib.

A higher-order stability proof and a four-epoch tensor inverse extend this result to an arbitrary finite stabilizing mixture and identify the missing matter clock. [Which expansion history can a gravitational wave distinguish?](TENSOR-INVERSE.md)
