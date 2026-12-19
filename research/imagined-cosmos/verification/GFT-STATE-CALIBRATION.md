# Spectral calibration of a quantum geometric interaction

The two-vertex Lorentzian Barrett–Crane model contains a spacelike field entering linearly against a quartic contraction of four timelike fields. We examine whether selecting an interacting ground state fixes the induced spacelike interaction, and what independent spectroscopy could supply. In the calculation below, two measured excitation gaps admit a continuous family of couplings. An additional spectral moment fixes the coupling magnitude within the stated canonical model. No late-time cosmological data enter the matching. [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025), Eqs. 16 and 76](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

## A state selected by the Hamiltonian

Set $\hbar=1$. The reduced system has two dynamical real coordinates, $s$ and $b$, with conjugate momenta and unit kinetic masses. A calibrated force $J$ couples to $s$. We use
$$
 H(J)=\frac{p_s^2+p_b^2}{2}+\frac{\Omega^2s^2+m^2b^2}{2}
       +\eta b^8+gsb^4-Js .
$$
The real mixed monomial retains the valence of the published $(4,1)$ interaction. We specify a positive timelike octic completion, set the timelike quintic to zero, and take canonical kinetic terms. These are benchmark inputs. Group labels, simplicial contractions and the microscopic relational clock are absent. In particular, an expansion about a real mean field can contain odd powers. Assigning its even coefficients to neutral group-field vertices requires a separate projection.

A canonical finite-mode Hamiltonian with the bare mixed vertex already illustrates the need for a state prescription. Minimizing a positive spatial quadratic form plus a linear coupling $s^{T}F(b)$ produces $-F(b)^{T}K^{-1}F(b)/2$. Along a timelike ray with a nonzero quartic $F$, this has degree eight and overwhelms a timelike quintic. Translated, fixed-width normalized packets on this ray have energies tending to minus infinity. This argument uses an unrestricted real configuration space, constant positive kinetic masses and a nonzero real projected vertex. It concerns the canonical potential interpretation of the bare action. A physical Hamiltonian for the noncompact Lorentzian group field requires its own construction.

For the specified completion, $\eta>g^2/(2\Omega^2)$ and $m,\Omega>0$ give a confining Hamiltonian by completing the square in $s$. Its ground state is unique and normalizable. Both coordinates fluctuate. We independently fix the lowest even-sector excitation dominated by $s$ at $g=0$ and the lowest odd-$b$ excitation. At $g=0$ their gaps are $\Omega$ and $E_{b,1}-E_{b,0}$. The latter increases strictly with $m$. On the positive half-line the ratio of the first odd to the even ground wavefunction increases because its Wronskian is $2(E_{b,1}-E_{b,0})\int_b^\infty\psi_0\psi_1\,du>0$. The odd state has larger mean $b^2$, so Hellmann–Feynman gives a positive mass derivative. With the even spatial excitation below the first even timelike excitation, the two-gap Jacobian in $(\Omega,m)$ is invertible. Form perturbation within the confining region and the implicit function theorem give a local continuous matched family through $g=0$.

## An independent coupling from two spectral measurements

Let $O=b^4$, let $\Delta_n=E_n-E_0$, and use the exact interacting zero-force ground state. The spatial equation of motion implies
$$
 (\Omega^2-\Delta_n^2)\langle n|s|0\rangle=-g\langle n|O|0\rangle,\qquad n>0 .
$$
The positive spectral weights $w_n=2\Delta_n|\langle n|s|0\rangle|^2$ sum to one by the canonical commutator. Their weighted mean of $\Delta_n^2$ is $\Omega^2$, since the energy-weighted cross sum is the equal-time double commutator of $s$ with $O$ and vanishes. The double commutator $[O,[H,O]]=16b^6$ then gives
$$
 \sum_n w_n(\Delta_n^2-\Omega^2)^2=16g^2\langle b^6\rangle_0 .
$$
Thus a normalized spatial spectrum and an independently normalized timelike sixth moment fix $|g|$. Retaining a subset of lines and centering the squared gaps at that subset's weighted mean gives a lower bound when the full $\langle b^6\rangle_0$ is known. Adding spectral lines increases the bound. A single line gives zero. For a canonical spatial eigenmode coupled linearly to a general real timelike composite $O$, the denominator becomes $\langle[O,[H,O]]\rangle$. The identity requires a known kinetic normalization and finite moments. Additional spatial forces or a frequency-dependent kinetic operator change it.

A second determination uses a weak force of complex frequency $z$ with positive imaginary part. Switching it on exponentially from the past defines the causal susceptibility $\chi_{XJ}$ of observable $X$. Then
$$
 (\Omega^2-z^2)\chi_{sJ}(z)+g\chi_{OJ}(z)=1 .
$$
Two frequencies with independent rows determine both $\Omega^2$ and signed $g$. In the examples the spectral-moment determination agrees with the known synthetic input to $5.4\times10^{-12}$ and the two-frequency determination to $2.4\times10^{-12}$. The unscaled response matrices have condition numbers 232 and 112. Numerical precision in this noiseless experiment confers no comparable precision on future measurements. [Spectra, moments and response matrices](results/gft-state-calibration.json)

## Local vertices and real-time response

An exact displacement of the spatial oscillator gives its ground energy under a force,
$$
 E(J)=-\frac{J^2}{2\Omega^2}+E_g(gJ/\Omega^2),\qquad
 E_g(\zeta)=\inf\operatorname{spec}\big[H(0)+\zeta O\big] .
$$
Four finite-force diagonalizations check the shift independently. We form the static one-particle-irreducible potential by Legendre transformation with $\bar{s}=-E'(J)$ and $\Gamma'=J$. The coefficients below multiply $(\bar s-\bar s_0)^n$ without factorials. The two models share target gaps 1.250000 and 1.565569 in the same oscillator units, with a maximum difference from target below $3.5\times10^{-10}$. We keep $\eta=1/8$ in both.

| $g$ | $\Omega$ | $m$ | Coefficient of degree six | Coefficient of degree eight |
|---:|---:|---:|---:|---:|
| 0.16 | 1.252165 | 1.016064 | $-1.4075\times10^{-7}$ | $-9.6353\times10^{-10}$ |
| 0.32 | 1.258799 | 1.063354 | $-1.0236\times10^{-5}$ | $-2.9058\times10^{-7}$ |

Doubling $g$ at matched gaps changes the two magnitudes by factors 72.73 and 301.58. Both local coefficients are negative. The analytic displacement includes full spatial backreaction in $E_g$. Because reversing $g$ is spatial parity at zero force, the dressed spectral coefficients are even functions of $g$. At weak coupling the first possible local powers are $g^6$ and $g^8$ respectively. The finite-coupling ratios include the dressing.

For a causal equal-frequency probe, displace the spatial oscillator along the solution of its forced equation, which generates a timelike drive $gD(z)J$, with $D(z)=(\Omega^2-z^2)^{-1}$. Let $R_k(z)$ be the connected order-$k$ response of $O$ to a positive drive multiplying $O$ in the interacting Hamiltonian. For $k\ge2$ the coefficient of $J^k$ in the spatial mean is
$$
 -g^{k+1}D(kz)D(z)^k R_k(z).
$$
We evaluated $k=5,7$ at $z=0.18+0.09i$ by driving the spatial coordinate directly and by transferring the dressed timelike response. The largest relative discrepancy was $1.6\times10^{-6}$. A separate density-matrix calculation reproduces the two dressed responses on a 70-state projection to $1.8\times10^{-15}$ relative. Reducing the switch rate from 0.060 to 0.015 brings the eight-leg response within 0.27 per cent of its static derivative on that projection. These are connected real-time functions on one frequency slice. The static columns above use the Legendre transform. [Primary treatment of causal nonlinear response](https://doi.org/10.1016/j.aop.2021.168523)

## Global stability and the physical scale

For any prescribed mean $q=\langle s\rangle$, minimizing the pointwise potential over $b^4\ge0$ after dropping the positive $b^2$ term gives the convex lower bound
$$
 L(q)=\frac{\Omega^2q^2}{2}-\frac{\min(gq,0)^2}{4\eta}\ \le\ \Gamma(q).
$$
The kinetic energy is positive and Jensen's inequality applies to $L$. Normalized product packets with spatial mean $q$ attain this leading term at large $|q|$. For $gq>0$ one can shrink a timelike Gaussian around zero. For $gq< 0$ center it at $[-gq/(2\eta)]^{1/4}$ and choose its variance from the local potential curvature. Each trial energy differs from $L(q)$ by $o(q^2)$. At $|q|=10^4$ the largest relative width of the four numerical brackets is $2.2\times10^{-5}$. Hence the exact static potential is asymptotically quadratic on both sides. Subtracting the free spatial quadratic can only leave a term of order $q^2$ or smaller. With the canonical single-mode volume and clock mapping, the induced potential divided by $q^6$ tends to zero. This excludes an asymptotic constant contribution from this ground-state mechanism. It leaves finite intervals and other microscopic state or clock constructions open.

For physical scale matching, the measured GFT quantities would need normalized operators, an independently calibrated clock, the appropriate continuum limits and a map to the condensate volume. The published Lorentzian interaction supplies the tensor structure. The condensate calculation relates the asymptotic curvature to the projected coupling. Neither of those two papers supplies the measured mixed spectrum used in this experiment. A later multimode preprint likewise leaves the projected coupling in its effective equation. The two oscillator reconstructions calibrate a deliberately specified Hamiltonian in oscillator units. They supply no value of the cosmological constant in physical units. [Pang and Oriti, *Classical and Quantum Gravity* 42, 155003 (2025)](https://doi.org/10.1088/1361-6382/adecdb) · [Granata and Oriti, preprint, Eq. 2.30](https://arxiv.org/html/2609.34917v2)

The numerical replay diagonalizes parity-resolved product bases with 156 and 378 states in each sector. Both fitted local coefficients change by less than $6\times10^{-8}$ relative under refinement. A complex-source contour on 75 states independently extracts the sixth and eighth energy coefficients, and a solvable oscillator checks the series through order eight. [Replay program](python/gft_state_calibration.py)
