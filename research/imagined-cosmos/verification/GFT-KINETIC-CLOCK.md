# Noncanonical clocks and the stability of spatial reference fields

## The clock range is controlled by the sound speed

Take flat FLRW spacetime in proper time $t$, with a shift-symmetric clock $\chi$, $X=u^2/2$, and $u=\dot\chi>0$. The classical action $P(X)$ has
$$
 J=a^3 u P_X,\quad \rho=2XP_X-P,\quad
 K=P_X+2XP_{XX},\quad c_s^2=P_X/K .
$$
The conserved current and the principal scalar coefficients use the standard k-essence normalization. [Garriga and Mukhanov, *Physics Letters B* 458, 219–225 (1999)](https://www.sciencedirect.com/science/article/pii/S0370269399006024)

Differentiating the conserved current where $P_X,K>0$ gives the exact clock-speed equation
$$
 \frac{d\log u}{d\log a}=-3c_s^2.
$$
If $H\ge H_{\min}>0$ and $c_s^2\ge c_{\min}^2>0$ at late times, then $u$ decays exponentially in proper time, and the clock has finite range. More generally, the range is controlled by the integral of the speed obtained by exponentiating this identity. A nonzero limiting speed with conserved $J$ instead requires $P_X\to0$. A regular kinetic minimum with $P_{XX}>0$ there keeps $K$ positive and suppresses $c_s^2$ to zero. This is the mechanism underlying the stationary branch of purely kinetic k-essence. [Scherrer, *Physical Review Letters* 93, 011301 (2004)](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.93.011301)

There is also a connectedness test. The flux function $F(u)=uP_X(u^2/2)$ has $F'(u)=K$. For a regular zero-gradient vacuum $F(0)=0$. If $K>0$ along $0< u\le u_*$, then $F(u_*)>0$ and a second stationary flux root at $u_*>0$ is impossible on that connected healthy interval. If $P_X\ge0$ on the same interval, the stationary energy difference relative to the vacuum value is $\rho_*-\rho(0)=P(0)-P(X_*)\le0$. A positive difference requires a region of negative $P_X$ between the zero-gradient vacuum and the kinetic minimum.

As a benchmark without an explicit additive constant, use $P=X-3X^2+X^3$ in dimensionless units. The upper stationary value gives $X_*=1+\sqrt6/3$, $P(X_*)< 0$, and $H_*^2=-P(X_*)/3$ for reduced Planck mass unity. On its local healthy branch with $J=1$, the clock advances by $54.57$ over 24 e-folds. A comparison clock with $P\propto X^2$ on fixed de Sitter has a total range of one in the chosen units. The cubic branch has a negative time-kinetic and gradient coefficient at $X=1/2$ on the interval from zero to $X_*$. Its Hubble scale is set by the coefficients and units assigned to $P$. Adding a constant changes $H_*$ without changing either flux or principal derivatives. [Numerical replay](results/gft-kinetic-clock.json)

## A longitudinal instability with the trace action

Gielen and Mickel match symmetric GFT stress-tensor components to the conserved currents of four reference scalars. Their Appendix A.2 allows a common action $P(X)$ with $X=-\tfrac12g^{\mu\nu}\sum_A\partial_\mu\chi^A\partial_\nu\chi^A$ and discusses restrictions from perturbing the metric. We test a kinetic minimum with the spatial rods retained. [*Classical and Quantum Gravity* 42, 225015 (2025), Appendix A.2](https://eprints.whiterose.ac.uk/id/eprint/233741/7/Gielen_2025_Class._Quantum_Grav._42_225015.pdf)

In the physical orthonormal frame let $u=\dot\chi^0$, $\chi^i=b x^i$ and $q=b/a$, with constant $b>0$. The background has $X=(u^2-3q^2)/2$. Write $p=P_X$, $s=P_{XX}$ and denote the perturbations by $\varphi^A$. The matter principal quadratic action is
$$
 \mathcal L_2=
 \frac p2\sum_A\big((\dot\varphi^A)^2-|\nabla\varphi^A|^2\big)
 +\frac s2\big(u\dot\varphi^0-q\nabla\cdot\boldsymbol\varphi\big)^2 .
$$
This statement concerns the local two-derivative characteristics. In minimally coupled Einstein gravity the linearized stress contains first matter derivatives, and the matter equation contains first metric derivatives. Thus the matter characteristic is also a principal characteristic of the coupled system in a hyperbolic metric gauge. Hubble damping and finite-frequency mixing are lower-order effects. Two transverse rod components have squared speed one and kinetic coefficient $p$. For the mixed clock and longitudinal rod, set $y=\omega^2/k_{\rm phys}^2$. The determinant factors as
$$
 \big[(p+su^2)y-p\big]\big[py-p+sq^2\big]-s^2u^2q^2y
 =p(y-1)\big[(p+su^2)y-p+sq^2\big].
$$
The two squared speeds are $1$ and $(p-sq^2)/(p+su^2)$. On an infinite-range branch with $u\to u_*>0$ and positive current $J$, one has $p\sim J/(u_*a^3)$, while $q^2=b^2/a^2$. If the clock kinetic coefficient stays bounded away from zero, $s$ is eventually positive and bounded below. Thus the non-luminal squared speed becomes negative at late times. In the cubic benchmark its ratio to $q^2$ tends to $-1/u_*^2$, as in the replay. Conversely, if the longitudinal mode is hyperbolic with $p+su^2>0$ and $p-sq^2\ge0$ throughout late times, then $p+su^2\le p(1+u^2/q^2)\to0$. Stability in this limit requires a degenerating clock kinetic term. The transverse rod normalization $p$ vanishes in both cases.

## A transverse obstruction for regular spectral actions

The requirement of symmetric conserved currents admits a wider class than the trace action if mixed scalar contractions are allowed. Define the symmetric kinetic matrix
$$
 X^{AB}=-\tfrac12 g^{\mu\nu}\partial_\mu\chi^A\partial_\nu\chi^B .
$$
Any differentiable $O(4)$-invariant action $P(X^{AB})$ has a matrix gradient $D$ commuting with $X$. In relational coordinates $X=-g^{-1}/2$ in matrix notation, making $Dg^{-1}$ symmetric as required by the current map. Multi-field actions with this kinetic matrix are established in the perturbation literature. [Langlois et al., *Physical Review D* 78, 063523 (2008)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.78.063523)

On the clock-and-rod background let $x_0=u^2/2$ and $x_s=-q^2/2$ be the clock and rod eigenvalues, and $p_0,p_s$ the corresponding eigenvalues of $D$. For a nondegenerate pair $i,j$, covariance under an infinitesimal internal rotation fixes the coefficient of $(\delta X^{ij})^2$ in the quadratic action to $(p_i-p_j)/(x_i-x_j)$. This follows by differentiating both $X\mapsto RXR^\top$ and $D\mapsto RDR^\top$ in the rotation parameter. The quadratic mixing coefficient in a degenerate rod block is bounded for a regular $C^2$ action. For a transverse perturbation of rod $2$ moving along axis $1$, the linear off-diagonal entries are $\delta X^{02}=u\dot\varphi^2/2$ and $\delta X^{12}=-q\partial_1\varphi^2/2$. Writing its kinetic term as $K_T(\partial_t\varphi^2)^2/2$ and its spatial-gradient term as $-G_T(\partial_1\varphi^2)^2/2$, the coefficients are
$$
 K_T=p_s+\frac{p_0-p_s}{x_0-x_s}x_0
     =\frac{p_0x_0-p_sx_s}{x_0-x_s},
 \qquad G_T=p_s+O(q^2).
$$
The exact current again gives $p_0=J/(a^3u)$. For $u\to u_*>0$ and bounded $p_s$, $K_T\to0$. If $p_s$ tends to a strictly positive limit, then $K_T\sim p_s q^2/u_*^2$ and the squared speed $G_T/K_T$ grows as $u_*^2/q^2$. If $p_s\to0$, changing the sign or scaling of the sound speed can leave the loss of transverse normalization in place. The alternative clock can therefore retain symmetric currents in this larger class only by losing uniform two-derivative control in the tested limit.

For $P=\operatorname{tr} f(X)$ with $f(x)=x-3x^2+x^3$, the spectral replay has $p_s\to1$. It exercises the divided difference directly and measures the coefficient of the divergent squared speed as $G_Tq^2/K_T\to3.633$. The reference fields have computable subleading density contributions. Their evolution need not be integrated to test the local characteristic limits as functions of $a$. The current and principal-symbol results do not test a completion with higher derivatives or a different microscopic current map.

A rescaling of the canonical scalar to send a finite endpoint to an infinite coordinate reading leaves the state and volume distributions unchanged along the same trajectory. It does not realize the noncanonical current used here. The kinetic-current construction changes the physical clock, but retains an unfixed acceleration scale and loses uniform perturbation control with symmetric rods. The separate question of whether a microscopic completion predicts both the clock and the observed density remains open.
