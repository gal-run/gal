# Dynamical spectator feedback and the proper-time expansion rate

## Result

The compact condensate model continues to expand after its first spectator frequency squared becomes negative. In three coupled evolutions the expansion accelerates at late sampled radii, and the proper-time Hubble rate falls approximately as $R^{-1/2}$. An analytic bound excludes a positive constant Hubble limit for the finite quadratic-spectator system with the prescribed scalar-clock dictionary. An accelerating scale factor can have a Hubble rate that tends to zero.

## Coupled dynamics

Use the compact SU(2) BF projection and clock gaps from [the six-point clock calculation](GFT-SIX-POINT-CLOCK.md). The complex mean condensate is $z$ with $R=|z|$. The normalized bare vertex for five external singlets is $-z^5/8$. For positive real coupling $g$ the mean-field potential is $-|z|^2-g\,\mathrm{Re}(z^5)/4$, in units with unit kinetic normalizations and $E^2=1$. This retains the oriented quintic term. A static sextic would double-count the effect of the spectators evolved below.

The five complex spectators give $(\mu_s,|b_s|,m_s)=(1,1/4,1),(2,1/16,2),(2,3/16,2)$ after diagonalizing the two vertex blocks, with gap $\mu_s$, pairing eigenvalue $b_s$, and multiplicity $m_s$. Opposite signs of the pairing eigenvalue are equivalent by a constant rotation of the real oscillator coordinates. The chosen initial states respect this rotation.

Let $F_s$ be a real $2$ by $4$ matrix of oscillator mode functions and $Q_s=F_sF_s^{\mathsf{T}}$ its position covariance. The real stiffness is $D_s(z)=\mu_s^2I+2g b_s M(z^3)$, where
$$
M(x+iy)=\begin{pmatrix}x&-y\\-y&-x\end{pmatrix}.
$$
The conserved clock-time energy is
$$
\mathcal{E}=|z'|^2-|z|^2-\frac{g}{4}\mathrm{Re}(z^5)
 +\frac12\sum_s m_s\,\mathrm{tr}\left(F_s'F_s'^{\mathsf{T}}+D_s Q_s\right).
$$
Primes denote scalar-clock derivatives. The spectator equation $F_s''=-D_s F_s$ evolves the Gaussian covariance exactly for a prescribed mean field. Varying the same Hamiltonian with respect to the condensate gives
$$
z''=z+\frac{5g}{8}\bar{z}^{\,4}
 -\frac{3g}{2}\bar{z}^{\,2}\sum_s m_s b_s
 (Q_{s,11}-Q_{s,22}-2iQ_{s,12}).
$$
The covariance therefore changes the mean field, which changes the oscillator frequencies in turn. The energy and oscillator commutators are conserved through the first zero of a stiffness eigenvalue. The initial state is a pure Gaussian in the positive-frequency basis, with an optional initial squeeze. This truncation treats the condensate as a classical mean field and retains spectator terms through quadratic order. [Time-dependent Gaussian variational dynamics](https://arxiv.org/abs/quant-ph/9610013) · [Scalar-clock GFT convention, Oriti et al., Eq. (62)](https://arxiv.org/html/1602.05881)

Use the condensate volume $V=vR^2$ and the prescribed dictionary $d\chi/dt=K/R^2$, with constant $K=\pi_\chi/v>0$. Then $H=(2K/3)R'/R^3$ and $a\propto R^{2/3}$ in proper time. The simulations use $K=1$. This closure leaves the derivation of the clock dictionary and the spectator contributions to the physical volume operator open.

## Conditional theorem on the Hubble limit

Assume $H(t)\to h>0$ at late proper time. The dictionary implies $R\to\infty$ and a finite clock endpoint $\chi_*$. Write $\delta=\chi_*-\chi$. Integrating $(R^{-2})'=-3H/K$ gives
$$
R^{-2}\sim\frac{3h}{K}\delta,\qquad R'\sim\frac{3h}{2K}R^3 .
$$
For any condensate phase, each stiffness norm is $O(\delta^{-3/2})$. Integrating the oscillator equation twice from $\chi_0< \chi_*$ gives a Volterra integral with kernel $(\chi-u)D_s(u)$:
$$
F_s(\chi)=F_s(\chi_0)+(\chi-\chi_0)F_s'(\chi_0)
 -\int_{\chi_0}^{\chi}(\chi-u)D_s(u)F_s(u)\,du.
$$
Since $\chi-u\le\chi_*-u$, the norm of the kernel is bounded by a constant times $(\chi_*-u)^{-1/2}$. This bound is integrable. Grönwall's inequality bounds every $F_s$ and therefore every $Q_s$ uniformly up to the putative endpoint. The bound holds for either sign of the instantaneous stiffness.

The covariance force is consequently at most $O(R^2)$ and the bare quintic force is $O(R^4)$. Thus $|z''|=O(\delta^{-2})$ and $|z'|=O(\delta^{-1})$. The inequality $|R'|\le|z'|$ contradicts the required $R'\propto\delta^{-3/2}$. This excludes the positive constant limit for expanding solutions of this finite closure with the fixed clock dictionary.

## Numerical evolution

The fixed initial radius is $8$, with initial radial velocity equal to the radius. The three runs use $g=10^{-4},10^{-4},3\times10^{-4}$, initial phases $0,0.08,-0.06$, initial phase rates $0,0.03,0.06$, and Gaussian width factors $1,1.15,0.85$, respectively. The first stiffness crossing is at $R_c=(2/g)^{1/3}$. Each run samples the expanding solution from $0.5R_c$ through $64R_c$, with samples on both sides of the crossing.

At the final sample, the deceleration parameters lie between $-0.24997$ and $-0.24994$. The log slope of $H$ against $R$ between $16R_c$ and $64R_c$ ranges from $-0.50021$ to $-0.50018$. A dominant real oriented quintic yields $R'^2\propto R^5$, $H\propto R^{-1/2}$ and $a\propto t^{4/3}$. The observed finite-interval trend agrees with this power law. The analytic argument establishes the exclusion of a positive constant limit independently of the sampled trend.

![The Hubble rate decreases through the instability, and the deceleration parameter becomes negative at larger radius.](../whitepaper/figures/causal-feedback.png)

**Figure.** The upper panel divides each Hubble history by its value at $4R_c$. The dashed guides show the oriented-quintic power law. The vertical line marks the first stiffness crossing.

Switching off the covariance force changes the final Hubble rate by $2.5\times10^{-5}$ to $7.7\times10^{-5}$ relative to the corresponding run. The largest sampled spectator-to-condensate variance ratio is $1.31\times10^{-2}$. This checks the amplitude hierarchy. The omitted interactions could still be important near a zero of the stiffness.

DOP853 in clock time and RK45 in $\log R$ agree in $H$ within $3.2\times10^{-11}$ relative across samples. The energy residual divided by the sum of absolute Hamiltonian terms is below $3.1\times10^{-11}$. The real-mode commutator check is below $1.7\times10^{-10}$ absolute. Finite differences independently check the force at fixed covariance. [Measured JSON](results/gft-clock-feedback.json)

## Scope and reproduction

The exclusion applies to the compact finite model, the quadratic spectator closure, and the fixed clock dictionary. The full Lorentzian geometric theory, nonlinear spectator interactions, and an independently normalized dark-energy prediction remain open.

From the verification directory, run the following with SciPy and SymPy.

    python python/gft_clock_feedback.py

Render the figure from that JSON with the companion plotting script and Matplotlib.
