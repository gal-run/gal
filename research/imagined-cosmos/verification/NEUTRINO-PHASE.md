# A neutrino mass phase and the gravitational vacuum

## Result and empirical inputs

Terrestrial oscillations determine a finite one-loop relative energy once the off-laboratory mass path and the common absolute mass are specified. Requiring nonnegative masses all around the circle limits the relative energy. At fixed normal-ordering benchmark inputs it falls short of the reference density over a continuous angular rectangle. A simultaneous change of several inputs supplies a counterexample to a stronger exclusion. Imposing the measured density under inverted ordering determines a conditional mass scale accessible to particle experiments. The gravitational energy is supplied as an input to this inversion.

Construct $A=U\,\mathrm{diag}(s+\ell_i)U^\dagger$ in the charged-lepton weak basis, with $s=m_\mathrm{lightest}^2$. Set $\ell=(0,a,a+b)-\min(0,a,a+b)$, where $a=\Delta m_{21}^2$ and $b=\Delta m_{32}^2$ is signed. The measured Dirac phase enters through $U$. In general it differs from the phase of $Z=A_{e\mu}A_{\mu\tau}A_{\tau e}$. Individual Majorana phases cancel out of $A$.

JUNO's solar inputs assume normal ordering and are used in both benchmarks. The collaboration reports compatible inverted results. The atmospheric splitting, reactor amplitude, atmospheric mixing and Dirac phase are ordering-specific one-dimensional modes from the T2K and NOvA joint result, Extended Data Table 3. Their combination is a benchmark. The published two-dimensional angular posterior includes solar priors. A fit updating those priors consistently would require the full likelihood. The reference is $3\bar M_{\rm Pl}^2H_0^2\Omega_\Lambda=2.51451433\times10^{-11}$ eV$^4$, using $H_0=67.36$ km/s/Mpc and $\Omega_\Lambda=0.6847$ from the flat base-$\Lambda$CDM Planck CMB result. [JUNO](https://doi.org/10.1038/s41586-026-10538-z) · [T2K and NOvA](https://doi.org/10.1038/s41586-025-09599-3) · [Planck](https://doi.org/10.1051/0004-6361/201833910)

The phase proposal of Barbieri, Hall, Oliver and Strumia has additional singlet degrees of freedom. The factors derived here realize a three-active-state infrared orbit. Its relation to the full theory requires matching the complete spectrum and interactions. The Octic branch $\rho_X(a)=C-Da^3$ also permits a freely specified normalization. A constant vacuum can match one positive energy by choice of its coefficient. [Original neutrino proposal](https://doi.org/10.1016/j.physletb.2005.08.075)

## The finite determinant

Keep the diagonal entries and off-diagonal magnitudes of $A$ fixed. The trace $T$ and pair sum $S$ of its three eigenvalues are constant. Set $B=2|Z|$, $x=\cos\theta$, $\theta=\arg Z$. Direct expansion gives $D(x)=\det A=D_c+Bx$. The eigenvalues are real. If $T,S,D\ge0$, then $P(q)=q^3+Tq^2+Sq+D$ is strictly positive for every $q>0$. A negative eigenvalue would give a positive root. Positivity on the whole circle is therefore equivalent to
$$
\prod_i(s+\ell_i)\ \ge\ 2(|Z|+\mathrm{Re}\,Z).
$$
At the two benchmarks the minimum lightest masses are 0.017316 and 0.0006993 eV. With $g=2$ Majorana or $4$ Dirac vacuum degrees of freedom per eigenvalue and the minimum subtracted, the quantum energy is
$$
G(x)=\frac{g}{32\pi^2}\int_0^\infty q\,dq\,\log[P(q,1)/P(q,x)] .
$$
The hard four-momentum cutoff $Q$ on momentum squared yields this expression with upper endpoint $Q$. From $\log(1+y)\le y$ and $P(q,x)\ge q^3$, the positive missing tail is at most $gB(1-x)/(32\pi^2Q)$. The integrand is bounded at a massless endpoint when $S>0$. Independent Hermitian diagonalization reproduces $G$ from the finite part of $-g\sum\lambda_i^2(\log(\lambda_i/\mu^2)-3/2)/(64\pi^2)$ at three different subtraction scales. The scale cancels because $T^2-2S$ is fixed. [Effective potential](https://doi.org/10.1103/PhysRevD.7.1888)

At fixed $x< 1$, increasing $s$ reduces $G$ since each factor of $P(q,x)$ increases. Equivalently $G(s)$ is proportional to $\int_s^\infty(t-s)\log[P(t,1;0)/P(t,x;0)]\,dt$ on its positive domain. The first derivative is negative and the second derivative is positive. An inversion therefore has at most one absolute-mass solution for a chosen $g$. The positivity floor gives the largest permitted gap at the laboratory phase.

## A continuous bound and its failure under nuisance freedom

At normal ordering let $R=\mathrm{Re}\,Z$ and $I=\mathrm{Im}\,Z$. Where $R>0$, the numerator of the laboratory logarithm obeys $2(|Z|-R)\le I^2/R$. Full-orbit positivity requires $s(s+a)(s+a+b)\ge4R$. Lower bounds on $s$ and the two offsets bound the resolvent integral from above. For distinct positive $u_i$ the exact integral is
$$
\int_0^\infty\frac{q\,dq}{(q+u_1)(q+u_2)(q+u_3)}
=\sum_i\frac{u_i\log u_i}{\prod_{j\ne i}(u_j-u_i)} .
$$
Outward-rounded 96-bit Arb balls cover 1,162 rectangular leaves spanning every $\delta_{\rm CP}$ and $0.37\le\sin^2\theta_{23}\le0.63$. Input decimals enter as rational numbers. The certified result at central remaining inputs is $G_{\rm Dirac}< 0.99\rho_{\rm ref}$. A separate search attains 0.862 centrally and 1.011 in the simultaneous three-standard-deviation box, independently integrated by adaptive quadrature. These are attained values. These boxes carry no assigned joint probability.

The collaboration supplies the angular contours as vector paths in the source of its published Fig. 3. The reduction separates the six levels by the original filled paths, excludes legend swatches, preserves wrap boundaries and implements even-odd filling. It independently classifies 4,941 normal and 5,512 inverted interior pixels in the rendered original. Raw agreement including the 1.5-point boundary strokes is retained. The contour analysis evaluates all vertices and a mesh with $\Delta(\delta/\pi)=0.0125$ and $\Delta\sin^2\theta_{23}=0.00417$. Its extrema are sampled, with other inputs held fixed. The continuous normal-ordering proof is independent of digitization. [T2K and NOvA](https://doi.org/10.1038/s41586-025-09599-3)

## Independent mass experiments

For inverted ordering at the central calibrated mass, Majorana neutrinos give $m_\beta=0.196314$ eV and Dirac neutrinos give 0.276258 eV. A beta-decay upper limit below 0.1900 eV would come below the entire sampled outer Majorana slice with remaining inputs fixed. KATRIN reports a 0.45 eV upper limit at 90% confidence. For Majorana weights $w_i=|U_{ei}|^2$ write $U_m=\sum_i w_i m_i$. The double-beta interference envelope has upper endpoint $U_m$ and lower endpoint $\max(0,2\max_i(w_i m_i)-U_m)$. Numerical minimization over both unknown phases checks the formula. At the central match the lower endpoint is 0.069064 eV. KamLAND-Zen's matrix-element range gives upper limits between 0.028 and 0.122 eV. At its weakest conversion the central target is a xenon-136 half-life lower limit exceeding $1.19\times10^{27}$ yr. This comparison presumes ordinary light Majorana exchange. Alternative amplitudes could interfere. [KATRIN](https://doi.org/10.1126/science.adq9592) · [KamLAND-Zen](https://doi.org/10.1103/jkf6-48j8)

For $L=\sum m_i$, $8L\sqrt D=(L^2-T)^2-4S$. Hence $d\sqrt D/dL=\sum_{i< j}m_i m_j-\sqrt D/L>0$ for positive masses. Two endpoints bound the whole orbit. The central inverted Majorana mass sum is between 0.58314158 and 0.58314179 eV. Planck Eq. (58b), TT,TE,EE+lowE, gives $\sum m_\nu< 0.26$ eV (95%) in the constant-mass cosmological-constant extension. Statistical exclusion for the coupled varying-mass model requires its perturbations and a dedicated CMB likelihood. CMB information was also used in the inversion. The xenon and tritium experiments were unused in its calibration. [Planck](https://doi.org/10.1051/0004-6361/201833910)

## Two oscillation clocks and three potential measurements

Newton identities yield $a^2+ab+b^2=T^2-3S$ and $m_\beta^2=A_{ee}$. For simple eigenvalues, $\lambda'_i=D'/\prod_{j\ne i}(\lambda_i-\lambda_j)$. At the terrestrial phase $\mathrm{Im}\,Z=Ja b(a+b)$, giving labelled derivatives $(-2Jb,2J(a+b),-2Ja)$. At two nearby epochs use $k=db/da=-(2a+b)/(a+2b)$. The variance of $\Delta b-k\Delta a$ is $\sigma_b^2+k^2\sigma_a^2-2k\,\mathrm{Cov}(\Delta b,\Delta a)$. For a finite displacement use the full invariant with both epochs' covariance. A null drift allows a frozen scalar. [Jarlskog](https://doi.org/10.1103/PhysRevLett.55.1039)

The three-state residual $R=(1-t)V(u)+tV(v)-V((1-t)u+tv)$ cancels an arbitrary $C+b_1x$. Its weights $w=(1-t,-1,t)$ give potential error variance $w^\intercal\Sigma_Vw$. $V''(x)>0$ for the pure loop, so the nonzero span gives $R>0$. A smooth multiple of $(x-u)(x-v)$ can reverse the sign. At known phases the optimal three-standard-deviation potential accuracy for the inverted calibrated case is $1.93\times10^{-8}\rho_{\rm ref}$ per state over the entire orbit. In a local interval with half-width $0.8\min(0.02,1-x_{\rm lab},1+x_{\rm lab})$ it is $4.58\times10^{-12}\rho_{\rm ref}$. Common additive energy calibration cancels. To first order the projected phase-coordinate sensitivity is $w_i[V'(x_i)-s_\mathrm{chord}]$ after refitting the two endpoints. Its contraction with the phase covariance supplies the additional variance, with cross terms if state and potential errors correlate. Reconstructing $V=(\rho_\phi-p_\phi)/2$ would also require independent constraints on the matter and exchanging neutrinos.

## The singular part

At the threshold $D=B(1+\cos\theta)$, and the other two eigenvalues have product $S>0$. With $h=\theta-\pi$, the light eigenvalue is $(|Z|/S)h^2+O(h^4)$. Its potential contains $-g(|Z|/S)^2h^4\log h^2/(64\pi^2)$. Positive-mass species and smooth local potential terms cannot change that coefficient; additional gapless species can. For a canonical field $\phi=f\theta$, the coefficient is divided by $f^4$.

For the pure loop define $\kappa_0=\operatorname{arcosh}(D_c/B)$ and $q(y)\ge0$ by $q^3+Tq^2+Sq=B(\cosh y-\cosh\kappa_0)$. Fourier expansion of $\log(\cosh y+\cos\theta)$ and integration by parts give the cosine coefficient
$$
(-1)^nV_n=\frac{g}{32\pi^2}\int_{\kappa_0}^\infty q(y)^2 e^{-ny}\,dy .
$$
At threshold $q(y)\sim By^2/(2S)$; rescaling and integrating $u^4e^{-u}$ yields $(-1)^nn^5V_n\to3g(|Z|/S)^2/(4\pi^2)$. With a gap $q(\kappa_0+h)\sim B\sinh(\kappa_0)h/S$; the leading coefficient is $g(D_c^2-B^2)/(16\pi^2S^2)$ multiplying $(-1)^n e^{-n\kappa_0}/n^3$. The elementary global majorant $q(y)\le B(\cosh y-\cosh\kappa_0)/S$ supplies a polynomial times an integrable exponential after rescaling for sufficiently large $n$. Independent angular transforms, scaled harmonics to 2048 and a 65-digit light-root calculation check the limits. Lean verifies the local logarithmic factorization. The integral asymptotics are derived analytically and checked numerically.

## Periodic mass factors and homogeneous dynamics

Choose a gauge with $A_{12}=u$, $A_{23}=v$, $A_{31}=r z$ for positive magnitudes and $z=e^{i\theta}$. With diagonal entries $d_i$ and $H=d_1d_2-u^2>0$ an explicit periodic Dirac factor is
$$
M(z)=\begin{pmatrix}
\sqrt{d_1}&0&0\\
u/\sqrt{d_1}&\sqrt{H/d_1}&0\\
rz/\sqrt{d_1}&(v-urz/d_1)/\sqrt{H/d_1}&p+qz
\end{pmatrix},\qquad
p\pm q=\sqrt{(D_c\pm B)/H}.
$$
The Schur complement proves $MM^\dagger=A$. Exchanging $p$ and $q$ changes the winding of the gapped determinant in the specified basis while preserving its modulus everywhere. At threshold both analytic factors cross zero. For a separated spectrum choose an eigenframe $W$ with positive real electron components where the corresponding projections are nonzero. A symmetric Majorana representative is $W\,\mathrm{diag}(\det M/(m_2m_3),m_2,m_3)W^\intercal$, with masses ordered ascending. A different eigenframe is needed if that electron projection vanishes. Additional Majorana phases are free. Neither factor determines the right-handed connection or the ultraviolet completion. In contrast, the alternative mass path $U(\theta)A_\mathrm{lab}U(\theta)^\dagger$ keeps the spectrum and its vacuum loop constant at every phase.

The forward evolutions assume spatially flat general relativity, a canonical scalar, a present field at rest, equal standard relic occupations with $T_{\nu0}=1.6764\times10^{-4}$ eV and zero chemical potential. At fixed comoving occupation, $\partial_\theta\rho_\nu=\sum_i\int d n_i\,\lambda_i'/(2E_i)$ and $E_i^2=p^2+\lambda_i$. The equation $f^2(\ddot\theta+3H\dot\theta)+V_\theta+\partial_\theta\rho_\nu=0$ transfers energy consistently with the Friedmann equation. Proper-time and e-fold integrations and a separate continuity check agree. Dust is chosen to satisfy the present Friedmann normalization. The resulting histories demonstrate lifetime dependence on an undetermined $f$. No perturbation likelihood was evaluated.

Adding a constant $C$ changes $\rho+3p$ by $-2C$ for identical particle physics. General relativity changes the relative radial acceleration of two freely falling test particles by $8\pi G C/3$ per unit separation in natural units. Furthermore $\mathrm{tr}(A^3)=T^3-3TS+3D$ is a local weak-basis invariant that allows a finite affine-in-$D$ term with an unknown coefficient. A term proportional to $(x-x_\mathrm{lab})^2$ preserves the measured height and slope while changing the barrier. These examples defeat an absolute-scale claim with the supplied inputs.

## Reproduction

From `research/imagined-cosmos/verification` use the pinned Python versions and the Lean/mathlib versions in `results/phase-environment.json`. The existing `tensor_sources.py` helper provides primary-source retrieval.

```bash
for analysis in spectrum cutoff mass region uniform rival harmonics lift dynamics; do
    python "python/phase_${analysis}.py"
done
python python/phase_replay.py
python python/phase_verify.py
(cd lean && lake env lean PhaseVacuum.lean)
```

The optional `phase_contours.py` rebuilds the archived input using the authors' vector source, pypdf, PDFium and NumPy. `phase_sources.py` verifies published journal records and author manuscripts. `phase_figures.py` accepts the manuscript figure directory as its output argument. Euclid and DESI reserved likelihoods were excluded as registered. The independent numerical methods and Lean checks were run by the research project. Replication by another team remains open.
