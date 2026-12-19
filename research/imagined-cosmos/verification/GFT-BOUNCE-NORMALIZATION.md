# What the quantum bounce fixes about the acceleration scale

## Two bounce observables leave the sextic scale free

Pang and Oriti derive an asymptotic cosmological constant proportional to the sextic coupling in a dominant mode of group field theory. The same mode can have a nonzero minimum volume. We ask which measurements of that bounce would determine the late-time scale. The calculation uses the single-mode reduction in their Eqs. (20)–(24), (47)–(50), with the canonical scalar lapse and a constant quantum volume weight $v$. [Pang and Oriti, *Classical and Quantum Gravity* 42, 155003 (2025)](https://doi.org/10.1088/1361-6382/adecdb)

Let $r$ be the real positive condensate modulus, $m^2\ge0$ its quadratic coefficient, and $Q>0$ the conserved charge identified with the momentum of the canonical scalar clock. Primes denote scalar-time derivatives. The volume and proper-time map are $V=vr^2$ and $dt/d\chi=V/Q$. With sextic $\lambda< 0$, octic $\mu\ge0$, and conserved mechanical energy $E$,
$$
 (r')^2=m^2r^2+2E-\frac{Q^2}{r^2}
        -\frac{\lambda}{3}r^6-\frac{\mu}{4}r^8,
 \qquad H^2=\frac{4Q^2}{9v^2}\frac{(r')^2}{r^6}.
$$
Given a prescribed positive bounce radius $r_b$, the energy required by $(r'_b)^2=0$ is
$$
 2E=\frac{Q^2}{r_b^2}-m^2r_b^2+\frac{\lambda}{3}r_b^6+\frac{\mu}{4}r_b^8 .
$$
For $\mu=0$, $(r')^2$ is strictly increasing as a function of $r>0$, since $m^2\ge0$, $\lambda< 0$ and $Q>0$. The bounce is the unique turning point. Every negative $\lambda$ therefore has a valid expanding mean-field solution with the same $V_b=vr_b^2$ and clock energy density $\rho_{\chi,b}=Q^2/(2V_b^2)$. Knowing $v$ and calibrating $m^2$ from the intermediate scalar Friedmann regime adds no constraint on $\lambda$ as long as $E$ is free. The late-time curvature remains
$$
 \Lambda=3H_\infty^2=\frac{4Q^2(-\lambda)}{3v^2}.
$$
Four direct trajectory controls match the same bounce volume and clock density while their limiting $H^2$ spans a factor of $4\times10^7$. The code also checks conservation of $E$ and obtains the proper-time rate independently from the trajectory. [Numerical controls](results/gft-bounce-normalization.json)

## Bounce curvature is a third input, with a scale-separation cost

Set $x=V/V_b$ and define the nonnegative coefficients
$$
 A=\frac{4Q^2m^2}{9v^2r_b^4},\qquad B=\frac{4Q^4}{9v^2r_b^8},\qquad
 C=\frac{4Q^2(-\lambda)}{27v^2},\qquad D=\frac{Q^2\mu r_b^2}{9v^2}.
$$
Eliminating $E$ using the bounce condition gives
$$
 H^2=A(x^{-2}-x^{-3})+B(x^{-3}-x^{-4})
      +C(1-x^{-3})-D(x-x^{-3}).
$$
For spatially flat FLRW, $x\propto a^3$ and $\dot H=(3/2)x\,dH^2/dx$ on the expanding side. Its limit at the regular bounce gives the Ricci scalar $\mathcal R_b=9(A+B+3C-4D)$. When $D=0$, an independent measurement of $\mathcal R_b$ at fixed $A$ and $B$ could determine the cosmological constant from $\Lambda=\mathcal R_b/9-(A+B)$. This needs the subtraction of two bounce-scale quantities. If $A+B$ is of order one in Planck curvature units and the result is of order the base-$\Lambda$CDM reference value $\Lambda l_{\mathrm P}^2\simeq2.85\times10^{-122}$, the needed relative resolution is of order $10^{-122}$. This is a conditional scale comparison, using Planck's late-time inference only to set the reference magnitude. It is not a claim that the actual bounce, if any, is Planckian. The Planck spectra constrain the primordial perturbations. Inferring $\mathcal R_b$ for this condensate would require a model-dependent transfer calculation and independent normalization. [Planck Collaboration, *Astronomy & Astrophysics* 641, A6 and A10 (2020)](https://doi.org/10.1051/0004-6361/201833910) · [Primordial-spectrum analysis](https://doi.org/10.1051/0004-6361/201833887)

If $V$ represents a freely chosen comoving fiducial cell in a homogeneous geometry, multiplying its size by $s$ at fixed intensive state gives $V\mapsto sV$, $Q\mapsto sQ$, $r\mapsto\sqrt{s}\,r$ and $E\mapsto sE$. For the single homogeneous mode to give the same local expansion history, its normalized couplings must transform as $\lambda\mapsto s^{-2}\lambda$ and $\mu\mapsto s^{-3}\mu$. These powers also follow from a cell-local integrated interaction after writing its homogeneous amplitude in canonical normalization. The transformed $Q^2(-\lambda)$ is invariant. Simply making the cell larger therefore supplies no suppression of the physical acceleration scale. The test assumes a rescalable cell containing the same local physical state. A finite universe with a specified global state requires its own identification of the physical couplings.

## Positive octic stabilization supplies a finite accelerating window

For $\mu>0$ the large-radius radial mechanical potential is bounded below, and a branch that initially expands reaches a finite turnaround. The condition for an expanding nondegenerate bounce is $A+B+3C>4D$. Dividing the derivative of $(r')^2$ with respect to $r$ by $2r^7$ gives $m^2r^{-6}+Q^2r^{-10}+|\lambda|r^{-2}-\mu$, a strictly decreasing function. Thus the first integral has just one maximum and the outer turning point is simple. The ratio $C/D$ approximates the turnaround volume when it is large and the diluted terms are small. The replay gives a turnaround at $x=3703.7045$ for a case with $C/D=3703.7037$.

Subtract the specified clock, charge and mechanical-energy terms from the homogeneous $H^2$. The remaining effective dark term is $C-Dx$. With positive density and $0< Dx< C$, its reconstructed equation of state is
$$
 1+w_{\rm DE}=-\frac{d\log(C-Dx)}{d\log x}=\frac{Dx}{C-Dx}>0.
$$
A regular, finite phase can therefore accelerate on the $w_{\rm DE}>-1$ side. Here boundedness of the radial potential concerns the single-mode Hamiltonian. The calculation does not provide a stability test for the full spatial perturbations. A near-de Sitter episode with $1+w_{\rm DE}\le\varepsilon$, clock term $A/x^2\le\eta C$, and duration at least $N$ e-folds in $a$ needs
$$
 D \le \frac{\varepsilon}{1+\varepsilon}\,C
         \sqrt{\frac{\eta C}{A}}\,e^{-3N}.
$$
For the illustrative unit $A$ in Planck curvature units, the reference value of $C=\Lambda/3$, $\varepsilon=0.05$, $\eta=0.1$, and $N=1$ give $D/A\lesssim 10^{-186.16}$. These example tolerances specify the benchmark window. The required hierarchy follows from the assumed power-law terms and changes with a different bounce or completion.

## Public BAO profile of the finite phase

As a late-time distance comparison, include standard matter and radiation, and take the remaining bounce terms to be negligible throughout the survey redshifts. With $x/x_0=(1+z)^{-3}$, the octic residual above has the form
$$
 \frac{H^2(z)}{(100\ {\rm km}\,{\rm s}^{-1}{\rm Mpc}^{-1})^2}
 =\omega_m(1+z)^3+\omega_r(1+z)^4+d_0+d_1\big[1-(1+z)^{-3}\big],
 \qquad d_0>0,\quad d_1\ge0 .
$$
Here $d_0$ is the density at $z=0$ in these units, and $d_1/(d_0+d_1)$ is the present fractional octic correction to the sextic contribution. We fit the 13 public DESI DR2 radial, transverse and isotropic BAO coordinates and their full covariance with the Planck CMB-only baseline plus lensing calibration $\omega_m=0.1430$ and $r_d=147.09\,{\rm Mpc}$. The data and distances are those of the published surveys. Radiation and the calibration are fixed within each fit. [DESI DR2 galaxies, *Physical Review D* (2025)](https://doi.org/10.1103/tr6y-kpc6) · [DESI DR2 Lyman-alpha forest, *Physical Review D* (2025)](https://doi.org/10.1103/2wwn-xjm5)

| Fixed calibration | Constant-density $\chi^2$ | Octic $\chi^2$ | Best octic fraction | Upper fraction at $\Delta\chi^2=2.706$ |
|---|---:|---:|---:|---:|
| Central | 10.62 | 10.31 | 0.070 | 0.252 |
| Joint lower, three marginal standard deviations | 12.45 | 8.19 | 0.228 | 0.375 |
| Joint upper, three marginal standard deviations | 17.07 | 17.07 | 0.000 | 0.124 |

The central improvement is $0.306$ in $\chi^2$. The constant-density reference, fitted to the same distances and calibrated using 1024 Gaussian realizations of the public covariance, gives a tail fraction of $0.281$. Joint endpoint shifts are a sensitivity test and do not marginalize over the CMB calibration. The quoted upper profile crossing is a likelihood diagnostic. The calculation leaves a finite octic phase compatible with these data without establishing a preference for it. The ordinary matter terms are supplied to the distance comparison and have not been derived from the condensate. Neither the scale gap in the bounce calculation nor the need for controlled perturbations is removed by the background fit. [Likelihood replay](results/gft-stabilized-bao.json)
