# Reproduce the light-cone boundary calculation

The experiment asks what boundary data select the curvature response of the causal action put forward by Shaw and Barrow. All spacetime histories in this calculation are constructed. The accepted long manuscript defines the null action in Sec. III, the volume scalar in Eq. (8), the on-shell action in Eq. (9) and the leading homogeneous response in Eqs. (22)–(26). The published short paper gives the stationarity equation in Eq. (3). We used the authors' version accepted by Physical Review D for the detailed intermediate equations. [Journal article](https://doi.org/10.1103/PhysRevD.83.043518) · [Accepted manuscript](https://arxiv.org/abs/1010.4262v2) · [Short journal article](https://doi.org/10.1103/PhysRevLett.106.101302) · [Source hashes](inputs/null-state-sources.json).

## Run the calculation

Start in the Imagined Cosmos research directory with Python, NumPy, SciPy, SymPy and mpmath. The tensor calculation generates both the direct and the source geometric scalars from Christoffel symbols. Their dust control has three distinct rational answers.

~~~sh
p=verification/python
o=$(mktemp -d)
python "$p/null_state_tensor.py" "$o/null-state-tensor.json"
python -c "import json,sys; print(json.load(open(sys.argv[1]))['unit_depth'])" "$o/null-state-tensor.json"
~~~

The other four drivers test the original integral, generator changes, physical radiation and fixed massive particles. The worker replayed all five JSON files in a fresh directory. The figure renderer reads the dust calculation output. The integrators use identical BLAS thread counts during the byte-level replay.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for m in geometry generators charge dust; do
  python "$p/null_state_$m.py" "$o/null-state-$m.json"
done
python "$p/null_state_figure.py" "$o/null-state-dust.json" "$o/null-state.svg"
~~~

From the project's existing Lean environment, run the following. Eight named statements check the kernel decomposition, positivity integrals, nonzero-curvature conclusion, incompatible single-cone rates and rational identities. Their assumptions expose the physics entering the mathematical proof.

~~~sh
(cd verification/lean && lake env lean NullBoundaryState.lean)
~~~

The first protocol predates scoring this follow-up. The fixed-charge sign and dilute-particle tests each have a separate registration on the research PR before their respective numerical checks. The preceding unit-depth discrepancy was already known. The exact cancellation in the fixed-profile counterterm calculation was discovered during this follow-up. [Boundary protocol](NULL-STATE-PROTOCOL.md) · [Fixed-charge protocol](NULL-STATE-FIXED-CHARGE.md) · [Dilute-particle protocol](NULL-STATE-DUST.md).

## Face, area and orientation

In ordinary conformal coordinates $(\eta,\chi)$ let $S_K=\sin(\sqrt K\chi)/\sqrt K$ for $K>0$, with the regular open and flat continuations, and let $V_K(r)=\int_0^r S_K(x)^2 dx$. With $p=t+r=f(\eta+\chi)$ and $q=t-r=f(\eta-\chi)$, write $g=f^{-1}$. The area-normalized metric is $C^2(-dt^2+dr^2+r^2 d\Omega^2)$ with $C=a((g(p)+g(q))/2)\sqrt{g'(p)g'(q)}$. The cone ends at $U=f(T)$. Holding $U$ and holding $T$ give the same bare curvature slope at flat space because the background bare density vanishes for every observer depth. They need separate consideration for an action with a nonzero flat value.

Set $\sigma=\ln C$, $A=C^2 r^2$, $D=\partial_t-\partial_r$. The future null generator on the cone gives $-D A-A D\sigma$ for its action density in units of $4\pi/\kappa$. The second term is the outward flux of $F^t=-A\sigma_t$, $F^r=A\sigma_r$. After combining with the angular Einstein equation and a pressure-reference matter action, the full density is $-2C^2r\sigma_r$. For a truncated chart interval $[x,y]$ the difference between direct bulk plus null face and that volume integral is

$$
A(x,U-x)-A(y,U-y)+\int_0^{U-x}F^t(x,r)dr-\int_0^{U-y}F^t(y,r)dr .
$$

Keeping this expression matters when checking the orientation. Both endpoint contributions vanish in the full regular histories tested here. At finite curvature the radial stress in this chart can differ from the fluid's rest-frame pressure. In the code its contribution is $R^\theta{}_\theta-R^r{}_r$. It is retained when comparing actions.

In the spherical normalized chart the radial unit vector is $C^{-1}\partial_r$, its expansion is $2C^{-1}(\sigma_r+1/r)$, and the radial lapse acceleration is $C^{-1}\sigma_r$. The Ricci projection of the spatial slice is $C^{-2}(-2\sigma_{rr}-2\sigma_r/r)$. The difference of Eq. (8) and the geometric scalar obtained from the face flux is $\mathcal L_l a_r-2a_r\mathcal K_l$. The tensor driver evaluates the two Ricci tensors from their connections. The geometry driver integrates the finite result against the same spacetime region and independently evaluates the original comoving bulk and face.

To first order in $K$, $\partial_K\sigma_r=-r(1+t\mathcal H)/2$ with $\mathcal H=a'/a$. Dividing the linear response of the full volume density by $a^2r^2$ yields $1+t\mathcal H$ for the face, $5(1+t\mathcal H)/2$ for the geometric scalar in Eq. (8), and $3+2t\mathcal H$ for the later perturbative expression. The last equality with Eq. (8) requires $t\mathcal H=1$. Integrating at $T=1$ for $a=\eta^p$ gives $1/[(2p+1)(2p+3)(2p+4)]$ for the direct slope and $2/[(2p+1)(2p+2)(2p+4)]$ for the leading reduction. These refer to their common gravitational action units. [Exact algebra](results/null-state-tensor.json) · [Full and regulated cones](results/null-state-geometry.json).

## Which changes are changes of state?

On the original chart the generator speed in ordinary conformal time is $n^\eta=\sqrt{f'(T)/f'(2\eta-T)}/a$. An affine photon of unit energy at the observer has $n^\eta_{\rm aff}=a(T)/a^2$. Define its boost relative to the chart by $\exp(\beta)=n^\eta_{\rm aff}/n^\eta$. Parameter changes alter the bare null face by $-\int A\,d\beta$. The joints change by $[A\beta]$, and the signed expansion-log counterterm changes by $-\int\beta\,dA$. Their sum vanishes on both full and finite cuts. For the affine photon the inaffinity vanishes and its measured energy ratio is $a(T)/a(\eta)$. The constant logarithmic rate shift which mimics the disputed area on one cone fails the initial area gauge and requires two different rates at a shared null coordinate on two differently deep cones.

A conventional invariant completion produces a further discriminator. For the held profile $a=\eta$, $K=0$, $\Theta=2(1-2\eta)/(\eta^2(1-\eta))$. The area maximum has zero expansion. Splitting the quadrature at this maximum treats its integrable logarithm explicitly. Polynomial log moments give the exact flat counterterm $-1/12$ and its curvature derivative $1/60$. For a conserved radiation scalar the exact solution instead has $\partial_K a=-\eta^3/6$ at $L=K=0$. Then the total completed slope is $1/30$, and its vacuum derivative is $-3/1400$. No choice of the constant logarithm length changes the action between the two vanishing-area endpoints. [Boost, joint and affine-clock checks](results/null-state-generators.json) · [Null boundary and joint prescriptions](https://doi.org/10.1103/PhysRevD.94.084046).

## Verify the stationary vacuum equation from the physical field

The homogeneous scalar $P(X)=X^2$ has pressure $P$, density $3P$ and satisfies $\partial_\eta(\phi'^3)=0$. At $\kappa=1,\ \phi'=\sqrt2$ its action density $a^4P$ is one. The dimensionless units used in the synthetic tests are fixed before varying $L=\Lambda/3$. On the expanding branch $a'^2=1-Ka^2+La^4$. The action evaluated before eliminating its metric derivatives is

$$
\mathcal I=\int_0^T\!\left[V_K(3aa''+3Ka^2-3La^4+1)
+a^2(2S_K S'_K+S_K^2 b)-3aa'S_K^2\right]d\eta,
\qquad b=K f(2\eta-T)/2 .
$$

A time integration by parts cancels the $aa'$ surface term. Varying this off-shell functional at fixed scalar charge and then imposing the bulk field equation gives

$$
\partial_L\mathcal I
=\int_0^T\!\left[-3V_Ka^4+
(-6 S_K^2a'+4a S_K S'_K+2a S_K^2b)a_L\right]d\eta .
$$

At $T=1$, $K=L=0$ the explicit term and the boundary response are $-1/280$ and $+1/280$. Their cancellation holds for every allowed $L$ at flat curvature with this bare action. The sign proof in the chapter uses $2V_K-S_K^2 f(r)/2=(r-S_K)/K=\int_0^r(r-x)S_K(x)dx$ for $K\ne0$. It applies before conjugate points and on the strictly expanding Friedmann branch. A smooth fixed-density fluid whose on-shell action equals pressure obeys the same sign reasoning when its lower endpoint has vanishing surface contribution and $a_L>0$. A change of microscopic boundary phase or pressure deficit enters the vacuum equation explicitly.

The mixed derivative and its finite-precision replay use a separate 52-decimal-digit calculation of the unreduced action across four $(K,L)$ pairs at each step. It differentiates the metric from the independently generated Friedmann series, retaining the Einstein–Hilbert, scalar, vacuum and null terms. The finite-curvature grid also compares the vacuum tangent with a derivative of the inverse Friedmann time integral. [Physical field results](results/null-state-charge.json).

## An inverse with conserved particles

For fixed comoving massive particles, $\kappa a^4(P-\mathcal L_m)=12ma$. Both the scalar and the particles source the geometry. The dimensionless problem uses $k=KT^2,d=mT/s,\lambda=L s^2 T^4$ and $y=a/(sT)$. With $z=\partial_\lambda y$ the direct stationarity equation becomes $\int z(2yW_k-12dV_k)\,dx=0$, $x=\eta/T$. In the dilute limit the response ratio is

$$
c(\lambda)=\lim_{d\to0^+}k/d
=\frac{12\int z V_0\,dx}{2\int y z\,w\,dx},
$$

where $w=\lim_{k\to0} W_k/k$. Expanding $y=x+\lambda x^5/10+\lambda^2 x^9/120+\cdots$ gives $c(0)=5/2$, $c'(0)=-3/22$. The leading reduction gives $10/9$ and $-662/11583$, respectively. The nonzero derivative in curvature gives local existence and uniqueness by the implicit-function theorem. The nonzero vacuum derivative of $c$ supplies a local conditional inverse for dilute positive dust. No global inverse is assumed.

The synthetic inverse uses a centered difference of the primitive scalar, particle and gravitational action to generate curvature, then uses a distinct tangent equation to recover the vacuum input. With all other inputs fixed, the exact dilute ratios at $\lambda=0$ and $0.1$ are $2.50000$ and $2.48635$. Their difference corresponds to a three-standard-deviation separation at a Gaussian standard error of 0.00455 in $k/d$. Applying that number to a survey would require an independently justified matter state and a model appropriate to the observed expansion history. [Numerical roots and precision calculation](results/null-state-dust.json).

A direct way to overturn the conclusion is to supply a surface, joint or matter-state term required by the authors' initial data and reproduce its vacuum variation, the dust coefficient and both radiation controls with that same term. Another is to give an expanding curve with the specified charge and boundary conditions which violates the sign identity. The local terrestrial and astronomical comparisons in the previous chapter are distinct from the constructed tests here.
