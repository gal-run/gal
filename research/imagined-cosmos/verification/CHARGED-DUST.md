# How much of the measured matter era must a rolling vacuum supply?

We compare general relativity with a cosmological constant to a shift-symmetric scalar which adjusts to different constant vacuum energies at a prescribed expansion rate. The background expansion alone admits an exact degeneracy. Requiring stable perturbations fixes how the scalar must participate in the matter era and limits the vacuum energy it can absorb. This calculation concerns a rival to Octic. It provides neither a measured scalar fraction nor a microscopic value of the acceleration.

## Equations that specify the experiment

Use a flat expanding FLRW metric, constant reduced Planck mass $M$, minimally coupled conserved material fluids and $K(X)-G(X)\Box\phi-T$, with $v=\dot\phi=\sqrt{2X}>0$. Define $h=H/H_*$, $\rho_*=3M^2H_*^2$, $k=K/\rho_*$, $x=\ln(X/X_0)$ and $z=-k_x$. We express every density, including $T$, in units of $\rho_*$ below. A prime is $d/d\ln a$. The chosen self-tuning identity is $G_X=-K_X/(3H_*v)$. On a shift-symmetric vacuum $0< z< 1$ is required for positive scalar gradient and kinetic terms. [Bernardo (2021)](https://doi.org/10.1088/1475-7516/2021/03/079)

Current and energy conservation give

$$a^3J=2\rho_*a^3 z(h-1)/v=\mathrm{constant},\qquad h^2=S+2z(h-1)-k,\qquad S'=-W,\quad W=3m+4r.$$

The constant-rate target has $J=0$. The calculation here follows the positive conserved-charge branch $h>1$. Substitution in the linear scalar action gives $\alpha_B=2z/h$, $\alpha_K=6(1-h)(z-2z_x)/h^2$, and $P=z^2-(h-1)(z-2z_x)$. The kinetic coefficient is $Q_s/M^2=3P/(h-z)^2$. On the regular trajectory the gradient coefficient is $F_s/M^2=z[h-z-3-hh'/(h-1)]/(h-z)^2$. We require both positive. The stability calculation assumes the usual effective action is valid at the scales considered. [Deffayet et al. (2010)](https://doi.org/10.1088/1475-7516/2010/10/026) · [Bellini and Sawicki (2014)](https://doi.org/10.1088/1475-7516/2014/07/050)

Eliminating the charge derivative gives the exact local identity $hP x'=z[W-6(h-1)(h-z)]$. For the logarithmic action $z=\lambda$, a healthy branch has $h< 1+\lambda$. More generally, a smooth charged solution cannot extend through an arbitrarily early dust-like regime with $a^3 h^2$ bounded, $h\to\infty$, $W/h^2\to3$, and $z/h\to0$. The identity would force $x'< 0$ throughout its early interval, while the conserved charge forces the positive velocity toward zero in the past. Lean checks the interval contradiction by the mean value theorem. The real universe has a finite matter era and an earlier radiation era. The theorem addresses the stated asymptote.

## An exact classification for a dust-shaped distance curve

Prescribe $h^2=1+m_g$, with $m_g=D a^{-3}$. Let the true, separately conserved material density be $(1-s)m_g$, with $0\leq s< 1$. The remaining $s m_g$ describes the scalar contribution to the Friedmann equation. Its perturbations are calculated from the action. Differentiating the two conservation equations gives

$$\frac{d[(h+1)z]}{dh}=s(h+1),\qquad z=\tfrac{s}{2}(h+1)+\frac{C}{h+1},\qquad C=2(z_f-s),$$

where $z_f$ is the slope at the final vacuum. The second integration constant in $X$ fixes the velocity units. The sign of the kinetic term obeys

$$2CP=z^2[2C-(h^2-1)].$$

For $s=0$, the same expansion uniquely requires $z\propto X^{1/4}$ along the trajectory, $z(h+1)=2z_f$ and $m_g< 4z_f< 4$. Beyond this density the scalar kinetic term changes sign. At fixed material normalization, a single quarter-power action and a fixed scalar charge also fix $z(h+1)$ and the vacuum offset in the exact dust solution. Two different constant offsets can reach the same late de Sitter state and cannot share this full exact history under those conditions.

For $0< s< 1$, stability at arbitrarily large $h$ instead requires $C< 0$, or $0< z_f< s$. At $C=0$ the current would require constant velocity and varying $z$ along a single-valued regular action. For $C< 0$ and $0< z_f< s< 1$, $z$ stays positive, $z< (h+1)/2< h$ for $h>1$, and $F_s>0$ at every finite $h$. The velocity approaches a finite singular boundary as $h$ grows. The mathematically healthy histories extend beyond the range on which their *counterfactual vacuum at the same kinetic value* is stable. This is the assumption the counterexample gives up. Higher-order interactions near the boundary and quantum stability remain untested. Earlier designer Horndeski work also constructs backgrounds indistinguishable from the standard expansion. The additional restrictions here come from the self-tuning identity, conserved charge and perturbation signs. [Arjona, Cardona and Nesseris (2019)](https://doi.org/10.1103/PhysRevD.100.063526)

## An explicit action and a finite vacuum range

Choose velocity units with $v=4w$, set $b=s/2$ and $w=b+C/(h+1)^2$. The connected $C< 0$ reconstruction has

$$ k=2C+4\sqrt{-C}\sqrt{b-w},\qquad G=-\frac{\sqrt{-C}}{3\sqrt b}\operatorname{artanh}\sqrt{1-w/b}.$$

The displayed $G$ uses $H_*=\rho_*=1$. An additive constant in $G$ has no effect on this experiment. We fixed the additive constant in $k$ so that the reference vacuum has $T=1$. A freely falling comoving pair in the matched histories has the same isotropic tidal acceleration per unit separation, $H_*^2(1-m_g/2)$. After a compatible vacuum shift its late value returns to $H_*^2$.

For the registered positive control $s=0.30$, $z_f=0.25$, the rolling branch has $Q_s,F_s>0$. It passes a separately integrated finite vacuum-to-radiation transfer of $0.2\rho_*$ with the charge fixed. A constant offset $+0.1\rho_*$ gives a different intermediate history and the same final rate. A direct audit of the unreduced $K$ and $G$ checks two positive examples and a negative example at seven rates between $h=1.0001$ and $10^4$.

The field cannot absorb an arbitrary vacuum shift. On the side of field space fixed by the distance reconstruction, the change toward lower $T$ is strictly less than $4(s-z_f)\rho_*$. In the positive control that bound is $0.20\rho_*$. Stable counterfactual vacua terminate even earlier, at a downward change of $0.140874\rho_*$. The full radical action, if extended to its entire real positive-velocity domain, spans $0.489898\rho_*$ in pressure. Continuing the action outside the reconstructed interval is an additional model assumption. Rescaling $G$ at fixed $K$ rescales $H_*=-K_X/(3vG_X)$. Specifying the shape and charge fixes no absolute curvature.

## Geometry and growth measurements

The numerical power-family scan includes seven functions, four matter or vacuum histories and the same charge in every run. It independently checks the undifferentiated current and the EFT coefficients. At $\lambda=1/2$ and $D=3/7$ the exact $s=0$ example loses positive kinetic energy at cosmological redshift $0.67110$. Even letting the healthy final slope tend to one only extends the bound to redshift $1.10545$. These example redshifts depend on the stipulated matter ratio. The exact dust distance curve formally gives $D_M/D_H=4.51730$ at redshift $2.334$. Its line enters both original pre-DESI SDSS-IV DR16 Lyman-alpha grids. Separate profile differences from their maxima are 1.191 and 2.358 in $-2\ln L$. These correlated grids are kept separate. Positive power-family scans reaching the survey redshift can also leave the comparison-vacuum window. Input, interpolation method, scan limits and every branch ending are recorded in the machine results. [du Mas des Bourboux et al. (2020)](https://doi.org/10.3847/1538-4357/abb085)

For constant $M$ and luminal tensors the extreme small-scale response is $\mu_\infty=1+\alpha_B^2/(2D_{\rm EFT}c_s^2)=1+z/[(5h-3)/2-z]$. In the early dust limit the source for material growth in the scalar model relative to GR tends to $5(1-s)/(5-s)$. A final scalar sound speed at most that of light implies $z_f\geq1/4$ and therefore $s>1/4$, giving a source below $15/19$. In the positive control it is $0.744681$ and the growing index is $0.83606$. The high-wavenumber limit is taken first. The early scalar sound speed tends to zero and a fixed observed mode can leave this limit. [Bellini and Sawicki, equation 32](https://arxiv.org/html/1404.3713)

Blake et al.'s three WiggleZ growth measurements at redshifts $0.44,0.60,0.73$ supply one shape contrast after fitting two late-time matter initial conditions for each theory. We use the growth submatrix of the *covariance* of their joint fit. The minimized $\chi^2$ values are 0.82527 for GR and 0.83250 for the positive scalar control. Both fit. The comoving $aH/c_s$ lies between $0.000575$ and $0.000669\,h_{100}\,\mathrm{Mpc}^{-1}$ there. The effective-redshift comparison does not evolve the full finite-wavelength perturbations or convolve them through the survey selection. In a GR design with $\sigma_8(0)=0.8$, a nominal three-standard-deviation shape distinction under the same covariance pattern requires marginal $f\sigma_8$ errors of $3.35,2.64,3.01$ times $10^{-5}$. This extreme requirement applies to this three-bin, two-free-mode contrast. A direct census yielding material fraction $1.00$ with absolute standard error below $1/12$ would instead cross the $0.75$ ceiling at three standard deviations, provided the census separates material dust from scalar gravitational response. [Blake et al., tables 1 and 2](https://doi.org/10.1111/j.1365-2966.2012.21473.x)

## Can measured particle physics supply the clock?

Suppose $K$ is an equilibrium pressure $p(\mu)$ of a neutral charge sector with $\mu\propto v$. Then $2XK_X=\mu n(\mu)$ where $n=\partial p/\partial\mu$. Convexity implies $\mu n(\mu)\geq0$, including at a cusp with supporting slopes and zero a supporting slope at the origin. But $z>0$ requires $\mu n(\mu)< 0$. This rules out the direct equilibrium-pressure identification even if a curved-space braiding coupling may be chosen. In the leading chiral pion condensate $\mu n=f_\pi^2\mu^2[1-(m_\pi/\mu)^4]$ above onset. The lattice convention assigns the up and down quarks potentials $\pm\mu_I$, with onset at $\mu_I=m_\pi/2$. The sign is invariant under this change of normalization. On each of the two published lattices, all six central values above onset are positive and five lower two-error endpoints are positive. The two finite-spacing simulations are benchmarks for QCD. They do not measure cosmological acceleration. [Son and Stephanov (2001)](https://doi.org/10.1103/PhysRevLett.86.592) · [Brandt, Cuteri and Endrődi, figure 10 (2023)](https://doi.org/10.1007/JHEP07(2023)055)

The previously examined Appleby–Linder linear tadpole sources the scalar current. Its separate instability and scale tests remain relevant, and the conserved-charge theorem here does not apply to it. Octic has a distinct microscopic hypothesis. This result changes how we use rolling rivals to test it. A distance curve admits an exactly degenerate stable scalar, while stable microscopic screening and the absolute acceleration remain independent tests. [Earlier calculation](ROLLING-VACUUM.md)

## Reproduction

Run the following from the research directory using the committed inputs. The replay file records dependency versions and output hashes. The proof uses Mathlib and the checked-in Lean toolchain. Its kernel audit lists the axioms used by every declaration.

```sh
python verification/python/charged_dust.py
python verification/python/mixed_dust.py
python verification/python/charged_independent.py
python verification/python/charged_replay.py
python verification/python/charged_verify.py
(cd verification/lean && lake env lean ChargedDust.lean)
```
