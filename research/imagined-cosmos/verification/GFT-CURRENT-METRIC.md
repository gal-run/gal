# The conserved-current metric and the condition for a future event horizon

## Abstract

We test a homogeneous extension of the conserved-current reconstruction of the group field theory metric to local potential interactions. A flat Lorentzian metric with a canonical clock relates the scale factor to the homogeneous pressure of the group field. In this dictionary, any regular finite-field potential forbids a future event horizon on an unbounded expanding history. Attractive quintic and sextic interactions give decelerating proper-time power laws. A finite-field inverse-quartic pole can yield a constant Hubble rate classically. Its standard canonical quantum Hamiltonian is unbounded below and requires a boundary condition at the pole. The calculation identifies a necessary singularity for the proposed route to a cosmological constant and tests whether the finite-mode Gaussian threshold can supply it.

## Homogeneous current reconstruction

Gielen and Mickel reconstruct an effective metric by identifying the scalar reference currents with a group field theory energy–momentum tensor [1]. In homogeneous coordinates with the reference scalars equal to the coordinates, the flat Lorentzian line element has lapse $N$ and scale factor $A$. The current is $j^{AB}=-\sqrt{-g}\,g^{AB}$. Thus $j^{00}=A^3/N$ and $j^{ii}=-NA$ for each spatial direction. We apply that dictionary to a stipulated homogeneous mode action with positive canonical kinetic term and an interaction without scalar derivatives,

$$
L=\tfrac12\lVert q'\rVert^2-U(q),\qquad
E=\tfrac12\lVert q'\rVert^2+U(q).
$$

Here $q$ can contain any finite number of homogeneous amplitudes and $'$ is the derivative with respect to the scalar clock. We choose the orientation in which the conserved clock current is $j^{00}=E>0$. The canonical Noether tensor gives the spatial diagonal $j^{ii}=-L$. The source paper analyzes a free action. The use of its dictionary with these local potential interactions is the extension tested here, with fixed normalization and no improvement term. The reconstructed scale factor, lapse and proper time satisfy

$$
A^4=E(E-2U), \qquad N=\frac{A^3}{E}, \qquad \frac{dt}{d\chi}=N.
$$

The Lorentzian region in this orientation has $E-2U>0$. Different state, density or spatial-current prescriptions require a new matching calculation.

## Regular potentials exclude a future event horizon

Let $A(t)\to\infty$ in proper time. By the clock energy and metric identities,

$$
\left\lVert \frac{dq}{dt}\right\rVert
=\frac{E}{A^3}\sqrt{E+\frac{A^4}{E}}
=\frac{\sqrt E}{A}\sqrt{1+\frac{E^2}{A^4}} .
$$

If $\int_{t_0}^{\infty} dt/A(t)$ were finite, the total field-space distance traveled after $t_0$ would be finite. The fields would converge to a finite point $q_*$ in the canonical coordinates. For a potential continuous and finite at every finite field value, $U(q)$ would then remain finite. This contradicts $U=E/2-A^4/(2E)\to-\infty$. Thus the hypotheses forbid a future event horizon. They exclude a positive finite limit for the Hubble rate and asymptotic power-law expansion $A\propto t^p$ with $p>1$. They leave transient acceleration and a change in the metric reconstruction open.

For one mode and $U(q)=-Cq^d$ with $C>0$, the outgoing branch at large $q$ has $A\propto q^{d/4}$ and $dt/dq\propto A$. Thus $A\propto t^{d/(d+4)}$ for any fixed $d>0$. The attractive quintic gives exponent $5/9$ and the sextic gives $3/5$. These describe the current-reconstructed metric. For a canonical Hamiltonian with a potential bounded below by $-C_0$, the same homogeneous pressure identity gives $A^4\le E(E+2C_0)$. This bound also holds when the currents are defined by the corresponding finite-energy quantum expectations.

### Finite duration of acceleration in the monomial benchmark

For the outgoing monomial branch put $\eta=Cq^d/E>0$ and define the proper-time deceleration $Q=-1-\dot H/H^2$. Direct differentiation gives $Q=4/d+1/(1+\eta)-2(d-1)/(d\eta)$. Accelerated expansion ends at the positive root of $4\eta^2+(6-d)\eta-2(d-1)=0$. The acceleration interval from $\eta=0$ lasts at most $\tfrac14\log(1+2\eta_{\rm end})$ in log scale factor. For the bare quintic and local sextic this gives 0.320 and 0.357, respectively.

With the pure even sextic as the complete expansion history, $A$ has its minimum at $q=0$ on the outgoing branch. If the branch is still accelerating today, its past redshift is bounded above by $(1+2\eta_{\rm end})^{1/4}-1\simeq0.428$. The public DESI DR2 BAO measurement at $z=0.706$ already lies outside that range [4]. This comparison tests the pure monomial as a full history and does not fit a new survey likelihood. An effective sextic that applies only after a transition would need a derived earlier cosmological phase.

## A constant Hubble limit requires a finite-field pole

For one outgoing mode with $H(t)\to H_\infty>0$, $q(t)\to q_*$ and its velocity eventually has a fixed sign. Put $s=|q_*-q|$. The preceding speed formula implies $s\sim\sqrt E/(H_\infty A)$. This follows by integrating the speed to infinity and comparing with the derivative of $1/A$. Substitution into the metric identity requires

$$
U(q)\ \sim\ -\frac{C}{s^4},\qquad C=\frac{E}{2H_\infty^4}.
$$

For the exact illustrative potential $U=-C/s^\nu$ on $s>0$, the metric has $A\sim(2EC)^{1/4}s^{-\nu/4}$ and the remaining proper-time integral is proportional to $\int s^{-\nu/4}\,ds$. For $\nu< 4$, the scale factor diverges at finite proper time. For $\nu=4$, the Hubble rate tends to $(E/2C)^{1/4}$. For $\nu>4$, the expansion is asymptotically $A\propto t^{\nu/(\nu-4)}$, with $H\to0$. The derivative condition follows directly for these exact potentials. The coefficients in this illustration carry no independent calibration to observations.

The inverse-quartic pole also fails a canonical quantum stability requirement. A normalized wave packet supported at distances $s\in[\epsilon,2\epsilon]$ has positive kinetic energy proportional to $\epsilon^{-2}$ and negative potential energy proportional to $\epsilon^{-4}$. Its expectation tends to $-\infty$ for $\epsilon\to0$. The scaling applies to any smooth compactly supported packet on the scaled interval and to every self-adjoint extension that contains the local core. The two zero-energy solutions near a pure inverse-quartic endpoint are proportional to $s\cos(\sqrt{2C}/s)$ and $s\sin(\sqrt{2C}/s)$ in units $\hbar=1$. Both are square-integrable there. The endpoint is limit-circle and requires an additional boundary condition [2].

## The Gaussian threshold gives a weaker singularity

The two-mode Gaussian kernel in the preceding study loses positivity through a simple eigenvalue zero [3]. In a finite fluctuation space and with analytic source overlap, its static inverse has at most a simple pole. The finite-dimensional determinant gives a logarithm. The instantaneous zero-point energy of the affected oscillator behaves as the square root of the eigenvalue and stays finite on the stable side. These singularities cannot supply the inverse-quartic behavior. Even a simple attractive pole would terminate at finite proper time in this metric. Infinite spectra, degenerate thresholds and nonlocal dynamics have to be evaluated in their own physical domains.

## Reproduction and status

For 8 regular and singular benchmarks the clock and proper-time integration reproduces the predicted limiting exponent or Hubble rate to a maximum relative error of 6.2e-06. A separate scalar quadrature verifies the proper-time integrals to 1.5e-13. The inverse-quartic example gives $H_\infty=0.936514$, while the narrowest quantum endpoint packet has energy -7.6e+05. The calculated small Gaussian eigenvalue has local power 0.999997, consistent with a simple zero.

~~~sh
python verification/python/gft_current_metric.py /tmp/gft-current-metric.json
~~~

[Measured exponents, pole controls and Gaussian eigenvalues](results/gft-current-metric.json)

This calculation excludes a future event horizon for local regular potentials in the stated homogeneous metric reconstruction. The pole diagnosis constrains any proposed escape through a one-mode singularity. The study does not establish the current prescription of a full interacting continuum model or supply an observed dark-energy scale. It uses one published redshift as a history check and makes no survey detection claim. External reproduction remains open.

## References

1. S. Gielen and L. Mickel, *Reconstructing the metric in group field theory*, Class. Quantum Grav. **41**, 165002 (2024), in particular Eqs. (37) and (45)–(46). [arXiv:2312.10016](https://arxiv.org/abs/2312.10016)
2. D. R. Yafaev, *Semiclassical analysis in the limit circle case*. [arXiv:2106.04196](https://arxiv.org/abs/2106.04196)
3. [Coupled Lorentzian condensates and the limit of the one-loop acceleration mechanism](GFT-COUPLED-DYNAMICS.md), Imagined Cosmos.
4. DESI Collaboration, *DESI DR2 Results II. Measurements of baryon acoustic oscillations and cosmological constraints*, Table IV. [arXiv:2503.14738](https://arxiv.org/abs/2503.14738)

A physical measurement of the conserved current must specify its coupling to external curvature. Two admissible couplings on the same flat microscopic trajectory reverse the relative acceleration of neighboring geodesics. A neutron-star merger constrains which tensor waves can travel on that geometry. [Vacuum shifts, tides and tensor propagation](CURRENT-CONES.md)
