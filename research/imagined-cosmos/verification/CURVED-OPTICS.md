# Can a cosmic horizon hide an additive vacuum shift?

This study asks what freely falling observers could distinguish if two homogeneous Li–Miao universes differed only in an additive constant vacuum energy and in allowed initial data. It gives an exact classification of identical radial histories, a local clock prediction, and a finite test of a large negative-vacuum benchmark against two supernova catalogues. The Octic hypothesis and the origin of the observed acceleration scale are open.

## Model and theorem

Use $a_0=1$, natural units, radial past distance $\chi$, positive auxiliary comoving length $u=\chi+R$, dust normalization $m$, spatial curvature $k$ (positive for closed geometry), $\gamma=c/3>0$ and $b=\rho_{\rm ext}/(3M_P^2)$. The optical reduction gives $a''=m/2+2ba^3-ka+\gamma a/u^2$. In curved space the measured transverse distance is $D_M=S_k(\chi)$, where $S_k''=-kS_k$ and the initial slope is one. Ordinary radiation and the horizon integration constant enter the initial data. The scale factor is positive and the two histories are compared at the same physical radial coordinate. Converting a transverse distance into a unique radial distance requires specifying curvature and the distance branch. [Original action, Eqs. 2.1–2.4](https://arxiv.org/abs/1210.0966) · [Nonflat background study](https://doi.org/10.1103/PhysRevD.88.023503) · [Covariant formulation](https://doi.org/10.1088/1475-7516/2021/07/003)

With the same matter and curvature, a positive fixed coupling forbids identical $a(\chi)$ on any open interval for $b_1\ne b_2$, whatever initial radii and radiation data one chooses. Grant each universe its own positive coupling. Exact overlap then requires equal radii, $m=k=0$, $a=A/(\chi+R)$, $A>0$, and $\gamma_i=2-2b_iA^2$. This profile directly realizes the exception for positive couplings. The asymptotic and instantaneous expansion rate is $1/A$. The freedom to choose $A$ prevents an independent scale prediction.

Subtract the two optical equations and write $f=a^2=N/D$ with
$$
N=\gamma_2(\chi+R_1)^2-\gamma_1(\chi+R_2)^2,\qquad
D=2(b_1-b_2)(\chi+R_1)^2(\chi+R_2)^2 .
$$
On the physical interval the first equation implies
$$
 2ff''-(f')^2+4kf^2-8b_1f^3-4\gamma_1 f^2/(\chi+R_1)^2=2m f^{3/2}.
$$
Square and multiply by the denominator powers. The polynomial so obtained vanishes on the interval and hence throughout the real line. Let $p=\sqrt{\gamma_1}$ and $r=\sqrt{\gamma_2}$. For unequal radii, $z=-(rR_1+pR_2)/(p+r)$ is a simple root of $N$, with $N'(z)=2pr(R_1-R_2)$, away from both poles. Evaluating the polynomial there leaves a strictly positive multiple of $(N'(z))^4$ equal to zero. The scale factor itself is never required at this point. At equal radii, subtraction makes $a(\chi)(\chi+R)$ constant. Inserting that profile into the original equation forces the remaining three coefficients. The necessity argument introduces no physical solutions by squaring. The exceptional family is verified by direct substitution.

## Local observable and independent controls

Use proper-time derivatives for $H=\dot a/a$, $q=-\ddot a/(aH^2)$, jerk $j=a^{(3)}/(aH^3)$, and snap $s=a^{(4)}/(aH^4)$. If $a,H,q,j$ match at one event in two universes with common positive coupling but different vacua, their local inverse radii $x,y>0$ differ. Matching through jerk gives $aH=(x^2+xy+y^2)/(x+y)$. Differentiating again gives
$$
 s_1-s_2=-4\frac{b_1-b_2}{H^2}(q-q_*),\qquad
 q_*=-1+3\left(\frac{xy}{x^2+xy+y^2}\right)^2,\qquad -1< q_*<-2/3 .
$$
The conversion follows by four applications of $d/d\chi=-a\,d/d\tau$. When the lower proper-time derivatives agree, only $a^4(a^{(4)}_1-a^{(4)}_2)$ survives the subtraction of the radial fourth derivatives.

* With $a=1,H=1/2,m=1,k=1/12,\gamma=1$ and $(b,R)=(-1/2,1),(-1/8,2)$, both free-fall laboratories measure $\ddot a/a=1/6$. Their radial third derivatives are $-23/24$ and $1/24$. Independent DOP853 and Radau evolutions also split at $\chi=0.4$.
* With the same two vacua and radii, $m=43/9,k=0,H=7/6$, the radial second, third and fourth derivatives of both universes are $43/18,1/3,-41/18$. This positive-dust counterexample to universal local separation lies at $q=-37/49$.
* As a forecast, set $q=-0.55$ and $|b_1-b_2|/H^2=0.01$. The minimum snap separation exceeds $7/1500$. At a fixed null prediction a single Gaussian statistic would need $\sigma_s< 7/4500$ for three standard deviations of separation. The conditional design fixes the lower derivatives. An experiment needs their joint covariance and an independent scale for the putative vacuum contribution. An arbitrarily small shift need not yield a finite detectable difference.

The symbolic check differentiates the original optical equation, composes the time-to-radius derivative four times, and tests 20 rational parameter cases. These are internal cross-checks of a theorem about this action.

## Curved light rays and the finite survey test

Use a foreground radial floor $D=1$ pc and two fixed averaging widths $W=10^8$ m and $D/1000$. Write $\delta=\sqrt{|k|}\,\chi_{\max}$ and restrict to the monotone transverse pre-equator region for closed models. The optical kernel error of the preceding chapter gains $(\delta\,\hbar c/D)^2/(2|b|)$, which bounds the curvature term using $\chi_{\max}\ge D$. In the notation of the preceding chapter put $w=W/D$, $d=a_l^2-a_h^3/a_l-\eta(1+a_h/a_l)$, $\lambda=\eta/a_e^2$, $e=(\eta+\lambda)/(2d^{3/2})$. When $d>0$ and $(z_h-z_l)/\sqrt{1+\lambda}>e$, retain $X=\chi_l/\chi_h$ in both pair constraints before eliminating the unknown length. This gives
$$
 X\le\min\{1,\ z_l/z_h+2w+e\sqrt{1+\lambda}/z_h\}.
$$
The sine-distance ratio at fixed radial fraction increases with distance. The hyperbolic-sine ratio decreases. If every high source has room for its averaging window, the resulting pairwise caps bound the low-minus-high shape contrast $T$ by positive averaging. Otherwise the endpoint inequality bounds the outer-minus-guard raw distance contrast $G$. In a closed universe its magnitude cap is $5\log_{10}(1+w)$. In open geometry it is $5\log_{10}[\sinh\delta/\sinh(\delta/(1+w))]$. The flat limit is continuous. The nearest foreground needs a transverse lower bound $D_{M,f}>D$ for closed geometry or $D_{M,f}>D\,\sinh(\delta)/\delta$ as a sufficient open-geometry criterion. A standard siren's luminosity distance needs the redshift correction and standard propagation. [Distance conventions](https://ned.ipac.caltech.edu/level5/Hogg/Hogg5.html) · [Standard siren analysis](https://doi.org/10.1038/nature24471)

The Pantheon test freezes the preceding study's four groups. Both observables are differences in magnitudes with the heliocentric factor removed. $T$ also removes the logarithm of the expansion redshift. Use the entire group covariance, including the off-diagonal correlation, and the simultaneous two-dimensional Gaussian 99% ellipse. At the electroweak benchmark $b=-6.6683787702\times10^{-12}$ eV$^2$ the closed-geometry sufficient limit is $\delta< 0.8299560056$ for $10^8$ m or $\delta< 0.8085999817$ for $D/1000$. Open geometry passes the exclusion inequality throughout $0\le\delta\le\pi/2$. At $\delta\le0.1$ the weaker negative-vacuum threshold over both signs is $3.380301925\times10^{-37}$ eV$^2$ at $D/1000$. Thresholds refer to sufficient inequalities. The electroweak energy is an explicitly chosen contribution, whose net gravitational value admits a counterterm. [Pantheon](https://doi.org/10.3847/1538-4357/aab9bb)

The original DES five-year release v1.2 supplies 1,829 rows and 1,635 DES discoveries. Join transient positions by SNID to survey ID 10 and compare with the canonical and valid alternate astrometry of all 1,048 Pantheon names. A published position resolves the Vespasian spelling alias. Drop exact normalized matches and all matches within 30 arcseconds. Four positions match within 0.15–0.31 arcseconds (rounded), so 1,631 DES objects remain. The fixed redshift ranges 0.25–0.45, 0.65–0.77, 0.82–0.90 and 0.97–1.10 contribute 494, 240, 55 and 25 objects. Sky overlap is checked both by chord distance and by an independent spherical-angle calculation. Photometric calibration and standardization can be shared, and this programme has previously studied the DES catalogue. No pooled cross-survey likelihood is quoted. [DES analysis](https://doi.org/10.3847/2041-8213/ad6f9f) · [Pinned original release](https://github.com/des-science/DES-SN5YR/tree/95cf14c8e057ef3c2d6bf72ae22cf0d5ee796e1c) · [Pantheon astrometry](https://doi.org/10.26093/cds/vizier.19020014) · [High-redshift source coordinates](https://doi.org/10.3847/1538-4357/aaa5a9)

| Survey and reduction | $T$ (mag, $1\sigma$) | $G$ (mag, $1\sigma$) | Closed $\delta$ limit for benchmark, $W=10^8$ m |
|---|---:|---:|---:|
| Pantheon, equal | $0.32188\pm0.03464$ | $0.43133\pm0.08405$ | 0.829956 |
| DES, registered equal | $0.23255\pm3.59646$ | $0.23345\pm12.04130$ | Inconclusive even at $\delta=0$ |
| DES, subsequent positive weights | $0.19739\pm0.02555$ | $0.26836\pm0.05142$ | 0.662258 |

The primary DES analysis keeps equal weights. Its large errors come from the release's BEAMS uncertainty convention. The follow-up freezes inverse published statistical variance within each original group. The weights are positive but can depend on the survey's photometry and classification. There is no residual optimization. For the original v1.2 likelihood add the released effective statistical diagonal to the dense systematic matrix; project the full covariance after source selection. Pairwise means, direct covariance projection and projection of the complete Cholesky factor agree. The lower supports in the weighted DES follow-up are 0.11984 and 0.11232 mag. At $\delta=0.1$, for fixed means, the projected errors would have to grow together by a factor of 1.72 to erase separation for the shorter window. At $D/1000$ the sufficient threshold over both signs is $3.928516677\times10^{-37}$ eV$^2$. The original null result and the data-informed timing of the follow-up both belong in any description of this comparison.

A prospective independent $D_M/\chi$ measurement centered at unity would need $\sigma< 0.04768$ at $z=1.70$ (Pantheon) or $\sigma< 0.03074$ at $z=1.10$ (DES) to establish the closed curvature range at one-sided 99%, under Gaussian errors. Each measurement would need its own radial integral and transverse calibration in common units. These are sensitivities for the geometry assumption alone. The supernova confidence statement is conditional on it, as well as on homogeneous monotone expansion, nonnegative dust, standard photons, a common luminosity intercept, the foreground floor and released covariances. Joint coverage would need a joint model or an explicit allocation of error probability.

## Reproduce

The code and all new data are under this directory. Earlier Pantheon and benchmark inputs are inherited at the same Git revision. The primary manifests give upstream releases, byte lengths and SHA-256 hashes. The PDF chapter is in the cumulative mono-whitepaper.

1. Use Lean 4.36.0 and Mathlib revision fc4f59e577feb1a4956671bc04ac18aaaf8cd842. From its Lake environment run bash on the absolute path to scripts/curved_replay.sh. This builds each module in a fresh directory, runs leanchecker on the compiled modules, and verifies that a consumer fails if the vacuum-shift theorem is replaced.
2. Use the exact Python versions in inputs/curved-versions.json. From a checkout run python3 verification/python/curved_numeric_replay.py under research/imagined-cosmos. This repeats each study, checks the archived output hashes and writes results/curved-numeric-audit.json. Independent DOP853 and Radau background solutions agree to $4.2\times10^{-13}$ across the three curvature controls. Reversing the curvature sign gives a difference above 0.036 on both curved controls. A 48-decimal reduction checks both sides of the Pantheon thresholds.
3. Run python3 verification/python/curved_figures.py and the repository whitepaper renderer to regenerate the figure and book. The proof, numerical results, raw catalogues and provenance are separately addressable.

The sequence of registrations records what each test had already seen. Curvature (private record monorepo#5338 comment 7252957411) · DES equal weights (private record monorepo#5338 comment 7253028849) · DES weighted follow-up (private record monorepo#5338 comment 7253137270) · Exact shift (private record monorepo#5338 comment 7253160296) · Local clock derivatives (private record monorepo#5338 comment 7253298367)
