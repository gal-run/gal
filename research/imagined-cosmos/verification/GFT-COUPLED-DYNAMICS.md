# Coupled Lorentzian condensates and the limit of the one-loop acceleration mechanism

## Abstract

We examine the proper-time evolution of the homogeneous two-mode projection of the Lorentzian Barrett–Crane action with the $(4,1)$ and $(3,2)$ vertices. With spatial volume proportional to the square of the spacelike amplitude and a conserved canonical scalar clock, the bare coupled dynamics exclude every late-time Hubble history bounded above and away from zero. The bound holds for arbitrary timelike growth and either sign of the constant kinetic coefficients. A local mixed sextic in the growth sign can generate an attracting constant-Hubble branch. Along every such mixed ray the two-mode Gaussian kernel used to generate the sextic loses positive definiteness at a finite radius. The result delimits the one-loop mechanism and identifies a fully interacting Lorentzian calculation as the test of its survival.

## Projected dynamics and clock

The two vertices of the published Barrett–Crane action [1] reduce on one real homogeneous mode per sector to $P_5=gab^4+hb^5$. Here $a$ and $b$ are the amplitudes of the spacelike and timelike sectors. The spatial volume construction in [2] motivates $V=va^2$ with $v>0$. We use the canonical clock dictionary of the earlier condensate study [3], $\dot\chi=\pi_\chi/V$ with constant $\pi_\chi\ne 0$. Time reversal of the clock label lets us take $\pi_\chi>0$. This is a stipulated clock-local truncation with a constant, nonsingular diagonal second-order kinetic operator. Matching this reduction to a specific state with a normalized physical clock is a separate step.

With primes denoting derivatives in $\chi$, the most general bare equations in this projection have the form

$$
a''=m_a a+\gamma b^4,\qquad b''=m_b b+\beta a b^3+\eta b^4 .
$$

The coefficients include the projected kinetic normalizations and can have either sign. The argument below applies to any finite real values and does not use a positive energy. The proper-time Hubble rate is $H=\dot V/(3V)=\pi_\chi V'/(3V^2)$.

## Exclusion for the bare two-mode system

Assume a solution is defined at arbitrarily late proper time and $0< H_{\min}\le H(t)\le H_{\max}< \infty$ thereafter. Its volume grows at least exponentially in $t$, so the scalar clock has a finite endpoint $\chi_*$ and $V\to\infty$. Write $\tau=\chi_*-\chi$. Integrating $(1/V)'=-3H/\pi_\chi$ up to $\chi_*$ gives positive upper and lower constant bounds on $V\tau$. Therefore $|a|$ grows as $\tau^{-1/2}$ up to constant factors, and $|a'|=3vH|a|^3/(2\pi_\chi)$ grows as $\tau^{-3/2}$ up to constant factors. The sign of $a$ is fixed sufficiently late and $a$ is integrable in clock time.

If $\gamma=0$, the linear equation for $a$ gives a finite limit at finite $\chi_*$. For $\gamma\ne0$, define the nondecreasing integral $J(\chi)=\int_{\chi_0}^{\chi} b(s)^4\,ds$. Integrating the spacelike equation shows that $J$ is bounded above and below by positive constants times $\tau^{-3/2}$ for sufficiently small $\tau$. This follows from the bounds on $|a'|$ and the bounded integral of $a$.

Young's inequality gives $|a b^3|\le |a|^4/4+3|b|^4/4$. Together with $|b|\le1+|b|^4$ it yields $|b''|\le C(1+|a|^4+|b|^4)$ for some finite $C$. The integral of $|a|^4$ is at most of order $\tau^{-1}$. Integration of the timelike equation therefore bounds $|b'|$ by a constant times $\tau^{-3/2}$ and $|b|$ by a constant times $\tau^{-1/2}$. Feeding this back gives $J=O(\tau^{-1})$, contradicting its lower bound. Thus a positive constant limit for $H$ is excluded, as is an indefinitely sustained oscillation confined to any fixed positive finite interval. The proof allows the unmeasured timelike amplitude to grow arbitrarily fast at the outset.

Acceleration with $H\to0$ is possible. As an exact control with unit kinetic coefficients, take $g>0$, $h=m_a=m_b=0$ and $b=2a$. The bare equations admit $a=(5/72g)^{1/3}\tau^{-2/3}$. In the chosen proper-time dictionary, the FLRW scale factor is proportional to $(t-t_0)^{4/3}$ and $H=4/[3(t-t_0)]$. Numerical integration reproduces this solution and the decay of $H$ under a nearby perturbation.

## Attraction when a local sextic is present

Now stipulate canonical positive kinetic coefficients and the local acceleration sign $q''=\nabla W(q)$, where $q=(a,b)$. Let the highest term be

$$
W_6=Aa^2b^4+Bab^5+Cb^6,\qquad A>0,\quad C>0.
$$

This sign choice and the values of $A,B,C$ are conditional physical inputs. The preceding one-loop analysis fixes their monomials in a Gaussian projection. It supplies no Lorentzian matching condition for their magnitudes or sign.

Set $q=R(\cos\theta,\sin\theta)$, $\ell=\log R$, and $w(\theta)=W_6(\cos\theta,\sin\theta)$. Let $u=R'/R^3$ and $z=R\theta'/R^3$ be the normalized radial and tangential velocities. In the limit of large $R$ the equations are

$$
\frac{d\theta}{d\ell}=\frac{z}{u},\qquad
\frac{du}{d\ell}=\frac{6w+z^2-3u^2}{u},\qquad
\frac{dz}{d\ell}=\frac{w_\theta}{u}-4z .
$$

A strict angular maximum with $w_{\theta\theta}< 0$ and $w>0$ gives a fixed point $u_*=\sqrt{2w}$, $z_*=0$. The radial eigenvalue is $-6$. The angular eigenvalues solve $\lambda^2+4\lambda-w_{\theta\theta}/u_*^2=0$ and have negative real part. Adding $1/R$ as a variable gives an eigenvalue $-1$ and restores all lower polynomial terms as smooth decaying terms. The fixed point attracts an open set in the spatially homogeneous system. The proper-time rate for a mixed direction with $\cos\theta_*\ne0$ is

$$
H_\infty=\frac{2\pi_\chi\sqrt{2w(\theta_*)}}{3v\cos^2\theta_*}.
$$

Since $R'=uR^3$ and $V$ grows as $R^2$, proper time is infinite along the attracting solution. This stability is for the two homogeneous modes. Spatial perturbations require their own calculation.

Write $x=a/b$ along a mixed direction. The angular profile is $(Ax^2+Bx+C)/(1+x^2)^3$. Its derivative has numerator $-4Ax^3-5Bx^2+(2A-6C)x+B$. For $B>0$ the cubic has exactly one positive root, counted with multiplicity, by Descartes' rule. The profile rises before it and falls afterwards, and the value at any positive $x$ exceeds its reflected value. This gives a strict mixed maximum. Reflection handles $B< 0$. At $B=0$, strict mixed maxima exist precisely for $A>3C$, with $x^2=(A-3C)/(2A)$. For $A\le 3C$ the maximum is purely timelike and cannot supply this fixed-angle branch with spacelike volume. This determines which sign and ratio data can support the conditional local solution. Uniform rescaling of all sextic coefficients changes $H_\infty^2$ in direct proportion, leaving the direction fixed. The absolute scale also depends on the clock state.

### A second attracting direction

For the illustrative projection with equal unit loop integrals, set $\xi=h/g$ and divide out the common $g^2$. Then $(A,B,C)=(36,120\xi,100\xi^2+8)$. The stationary equation is

$$
6x^3+25\xi x^2+(25\xi^2-1)x-5\xi=0.
$$

Its discriminant is $15625\xi^6-11250\xi^4-11975\xi^2+24$. As a polynomial in $\xi^2$ it has exactly two positive roots, since it changes sign on both $(0,1)$ and $(1,2)$ and Descartes' rule allows only two. For $\xi>0$, one root in $x$ is positive. The other roots, when distinct and real, are negative. Neither negative root can cross $x=-1$, where the cubic evaluates to $-5(5\xi^2-4\xi+1)< 0$. At small $\xi$ both negative roots have $|x|< 1$. For large $\xi$ they scale as $-5\xi/2$ and $-5\xi/3$, so both have $|x|>1$. The two negative roots reappear beyond the upper discriminant zero, $\xi\simeq1.14278$. The more negative root is a strict local maximum and gives a spacelike-dominant attracting branch in squared amplitudes. The positive root is the global angular maximum. Negative $\xi$ reflects these directions.

At $\xi=1.8$, the spacelike-dominant control gives $a/b\simeq-4.371$ and $a^2/b^2\simeq19.11$. The two nearby initial conditions converge to the same predicted rate. The existence of this second attractor makes it possible to retain spacelike dominance in the conditional local equations. The Gaussian boundary below applies to this branch as well.

## Finite boundary of the generating Gaussian approximation

The bare Hessian in the two-mode Gaussian calculation satisfies

$$
(P_5'')_{aa}=0,\qquad (P_5'')_{ab}=4gb^3,\qquad
\det P_5''=-16g^2 b^6.
$$

For a mixed direction and $g\ne0$, it has one negative eigenvalue at every nonzero radius. Along a fixed ray write the local Gaussian stiffness as $K+R^3 M$, where $K$ is any fixed positive-definite free stiffness and $M=P_5''(\cos\theta_*,\sin\theta_*)$. The generalized Hessian $K^{-1/2} M K^{-1/2}$ has one strictly negative eigenvalue $\lambda_-$. The Gaussian kernel is positive until $R=(-1/\lambda_-)^{1/3}$, where it develops a zero eigenvalue, and is indefinite beyond that radius. The same limitation holds along a trajectory asymptotic to a mixed direction because the negative eigenvalue stays bounded away from zero in unit-radius variables. The one-loop expansion about this Gaussian therefore fails before the asymptotic local attractor is reached. The statement concerns the Gaussian that generates the term. It does not assert dynamical instability of a different non-Gaussian state.

The 14 mixed local trajectories reproduce their analytic Hubble limits to a maximum relative error of 1.9e-07. The bare power-law control agrees to 2.2e-16. In the five illustrative directions with free stiffness entries 1 and 2, the zero eigenvalue occurs at radii from 0.447 to 2.147. Direct generalized-eigenvalue and determinant calculations agree to a relative tolerance of $10^{-12}$. These numbers use illustrative dimensionless inputs.

The obstruction narrows the physical question to a nonperturbative Lorentzian evolution with a specified spectator state, or a different completion that supplies the sextic independently of the failing Gaussian. A positive asymptotic curvature would still need an independently normalized clock and independent control of spatial perturbations.

## Reproduction

With NumPy, SciPy and SymPy available, run from the project research directory.

~~~sh
python verification/python/gft_bc_dynamics.py /tmp/gft-bc-dynamics.json
~~~

[Measured trajectories and thresholds](results/gft-bc-dynamics.json)

This is a mathematical and computational test of a specified truncation. The analytic bound and independent numerical and spectral controls are reported here. External reproduction remains open. The study makes no survey detection claim and does not draw on reserved Euclid or DESI measurements.

## References

1. R. Dekhil, A. F. Jercher and A. G. A. Pithis, *Phase transitions in TGFT: Landau–Ginzburg analysis of the causally complete Lorentzian Barrett–Crane model*, Section 4.1. [arXiv:2407.02325](https://arxiv.org/html/2407.02325#S4.SS1)
2. A. F. Jercher, L. Marchetti and A. G. A. Pithis, *Scalar Cosmological Perturbations from Quantum Entanglement within Lorentzian Quantum Gravity*, Phys. Rev. D **109**, 066021 (2024). [arXiv:2308.13261](https://arxiv.org/abs/2308.13261)
3. [Acceleration scale with scalar reference coordinates](GFT-ROD-SCALE.md) and [causal-sector selection of the Lorentzian six-point vertex](GFT-LORENTZIAN-MATCHING.md), Imagined Cosmos research notes.
