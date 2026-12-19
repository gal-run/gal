# Causal-sector selection of the Lorentzian six-point vertex

## Abstract

We test the six-point acceleration mechanism against the two-vertex Lorentzian Barrett–Crane action of Dekhil, Jercher and Pithis. Its $(4,1)$ interaction carries one spacelike tetrahedron and four timelike tetrahedra. Its $(3,2)$ interaction carries five timelike tetrahedra. The two-vertex one-loop graph therefore has zero projection onto six purely spacelike external legs. The first causally allowed perturbative graph in that channel uses six $(4,1)$ vertices and twelve timelike propagators, giving seven loops. We derive the mixed-sector one-loop terms and independently verify the first pure-sector combinatorics. The calculation determines which diagrams can contribute and isolates the physical matching data required for their evaluation.

## Specified Lorentzian action

We use the real-field simplicial action in Section 4.1 of [1]. Its bare kinetic operator is diagonal in the tetrahedron sector, with the kernel in Eq. (16). Its two geometric vertices are Eq. (76). Write $+$ for a spacelike tetrahedron and $-$ for a timelike tetrahedron, following the paper's labels. The corresponding normal vectors have the opposite causal character. The interactions have species content

$$
(4,1):\ \lambda_{41}\,{\rm Tr}_{\gamma}(\Phi_+\Phi_-^4),
\qquad
(3,2):\ \lambda_{32}\,{\rm Tr}_{\gamma}(\Phi_-^5).
$$

Here $\gamma$ denotes the complete simplicial gluing pattern. The labels $(4,1)$ and $(3,2)$ count simplex vertices in adjacent spatial slices. The field multiplicities above count the tetrahedral boundary cells. The Lorentzian signature refers to the quantum geometry. The local Laplacian in Eq. (16) acts on the scalar variables in [1]. It supplies no choice of real-time contour for the relational clock in the calculation below.

The chosen action is a concrete member of a larger family. The complete model also allows other causal assignments [2], including vertices for which the bound derived below changes. A separate two-sector cosmology uses one clock, three rods and an additional matter scalar, and takes the spatial volume from the spacelike sector [3]. Its cosmological state includes timelike excitations. This motivates a pure spacelike projection for the external legs and a separate check of mixed-sector terms. We keep the published action in [1] and the cosmological construction in [3] distinct.

## One-loop matching in the two sectors

Two quintic vertices that produce six external legs have two internal lines. A one-particle-irreducible contribution requires both lines to connect the vertices, since a single connecting line would be a bridge. Each vertex carries at most one spacelike leg. Their union therefore supplies at most two spacelike external legs. In particular, the coefficient of six external spacelike legs is zero at order two, before any spin, group or rod-momentum integral. This conclusion needs neither a low-spin approximation nor a choice of propagator magnitudes.

To calculate the surviving causal channels, reduce each sector to one real amplitude, $a$ for $+$ and $b$ for $-$. Let $g$ and $h$ be the projected $(4,1)$ and $(3,2)$ couplings, so the projected vertex polynomial is $P(a,b)=gab^4+hb^5$. This reduction absorbs the chosen mode overlaps into $g,h$. Let $C_+,C_-$ be the diagonal Gaussian covariances. The table gives the weights for equal propagators within a sector and a single factor per vertex. The full action retains separate strand and representation dependencies for each contraction.

| Vertex pair | Internal lines | External monomial | Wick weight |
| --- | --- | --- | ---: |
| $(4,1)$ and $(4,1)$ | $--$ | $a^2b^4$ | 36 |
| $(4,1)$ and $(4,1)$ | $+-$ | $b^6$ | 8 |
| $(4,1)$ and $(3,2)$ | $--$ | $ab^5$ | 120 |
| $(3,2)$ and $(3,2)$ | $--$ | $b^6$ | 100 |

An independent calculation expands the real Gaussian determinant $\tfrac12\log\det(C^{-1}+P'')$ in the Hessian $P''$. Its degree-six term is $-\tfrac14{\rm Tr}[(CP'')^2]$. With
$P''_{aa}=0$, $P''_{ab}=4gb^3$ and $P''_{bb}=12gab^2+20hb^3$, this term equals

$$
-\tfrac14 C_-^2(12gab^2+20hb^3)^2-8C_+C_-g^2b^6.
$$

The loop weights agree with the direct contraction count. At $b=0$ the interaction Hessian is zero and the Gaussian determinant is independent of $a$. In the one-mode local projection along $b=ra$, the lowest power in the sextic coefficient is $r^4$. A nonzero mixed background can contribute at one loop, with strength determined by its timelike component. This algebraic suppression at fixed covariances is a statement about the vertex projection. The dynamics and stability of a cosmological trajectory require their own calculation.

## First allowed purely spacelike contribution

For an arbitrary connected diagram made solely from the two quintic bare vertices and bare two-point lines, let $N$ be the number of vertices, $I$ the number of internal lines and $L$ the number of independent loops. Six external spacelike legs require at least six $(4,1)$ vertices, since each supplies at most one. The degree identity is $5N=2I+6$ and $L=I-N+1$. Hence $N\geq6$ and $L\geq7$. At $N=6$, all vertices are of type $(4,1)$ and every internal line is timelike. The octahedral graph connects six vertices with degree four and twelve edges. It exhibits a permitted connected contraction at the causal-label level. The full noncompact group and strand integrals must still be evaluated for its physical weight.

This lower bound is independent of whether self-contractions are kept. In fact any connected graph at the first allowed order is one-particle-irreducible with respect to its timelike lines. Across a cut through a subset of its vertices, the number of crossing lines is even because every internal vertex degree is four. A bridge would give a cut of size one.

For an exact finite control, integrate a single real Gaussian timelike amplitude $B$ with variance $s>0$ and regard $a$ as external. The coefficient of $a^6$ from six insertions of $gaB^4$ in the formal connected action $-\log\langle \exp(-gaB^4)\rangle$ is

$$
-\frac{g^6}{6!}\kappa_6(B^4)=-418185216\, g^6s^{12}.
$$

Here $\kappa_6(B^4)=301093355520\,s^{12}$. Direct enumeration of labeled multigraphs finds 30,075 connected adjacencies and 301,093,355,520 distinct connected half-edge pairings at unit variance. There are also 61,557,719,040 connected pairings with no self-contractions. The moment-cumulant recursion and the series for the logarithm reproduce the same coefficient independently. This is the regulated Gaussian Wick normalization. The graph count supplies no Lorentzian value or sign for the continuum coupling.

If the projected scalar propagators were to fall as inverse momentum squared in four scalar coordinates, ordinary scalar power counting at fixed group labels would give superficial degree $4L-2I=4$ at the first allowed order. This conditional count omits group integrations and subgraph subtractions. The finite physical coefficient cannot be inferred from the loop order alone.

## Inputs for an absolute prediction

The action in [1] specifies the vertex graphs and gives a family of kinetic kernels with masses $\mu_\alpha$ and functions $Z_\alpha^\phi,Z_\alpha^g$. The two interaction couplings are parameters. The study analyzes the Landau–Ginzburg regime and leaves the full renormalization-group calculation open. For the surviving loop channels, a physical matching calculation needs a normalized Lorentzian spectator covariance and prescription for its clock-frequency boundary values, the vertex overlaps and couplings, and a renormalization condition or continuum selection rule for the finite six-point amplitude. The one-loop zero uses none of those numerical inputs.

The clock and volume dictionary needs a separate physical state. The spacelike and timelike coherent states of [3] contain clock peaking parameters, for example the $\pi^+_0$ of Eq. (3.3). The peak momentum labels a state in that construction. A match to the physical clock charge density of the one-mode Friedmann map would need an independent state selection and normalization. With that map and a matched sextic density $\bar c_{6,L}$, the conditional curvature is

$$
G\Lambda_\infty=\frac{4G\bar c_{6,L}}{3v^2 Z_L}
\left(\frac{\pi_\chi}{\mathcal V_C}\right)^2.
$$

Here $v$ is volume per quantum, $Z_L$ is the Lorentzian kinetic normalization, and $\pi_\chi/\mathcal V_C$ is clock momentum per unit rod-coordinate volume. These are the inputs that connect the action to an absolute scale. The result excludes the leading projected mechanism in the pure spacelike sector of this two-vertex model. A mixed-state mechanism or an action with additional vertices needs a separate analysis, including a stable Lorentzian evolution.

## Reproduction

Run from the project research directory with SymPy available.

~~~sh
python verification/python/gft_bc_matching.py /tmp/gft-bc-matching.json
~~~

[Numerical and exact graph results](results/gft-bc-matching.json)

## References

1. R. Dekhil, A. F. Jercher and A. G. A. Pithis, *Phase transitions in TGFT: Landau–Ginzburg analysis of the causally complete Lorentzian Barrett–Crane model*, Sections 3 and 4.1. [arXiv:2407.02325](https://arxiv.org/html/2407.02325)
2. A. F. Jercher, D. Oriti and A. G. A. Pithis, *The Complete Barrett–Crane Model and its Causal Structure*, Phys. Rev. D **106**, 066019 (2022). [arXiv:2206.15442](https://arxiv.org/abs/2206.15442)
3. A. F. Jercher, L. Marchetti and A. G. A. Pithis, *Scalar Cosmological Perturbations from Quantum Entanglement within Lorentzian Quantum Gravity*, Phys. Rev. D **109**, 066021 (2024). [arXiv:2308.13261](https://arxiv.org/abs/2308.13261)
