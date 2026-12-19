# The growth of higher interactions in the weak bare-coupling limit

## The first allowed octic term has the wrong weak-coupling hierarchy

In the published two-vertex Lorentzian Barrett–Crane construction, a $(4,1)$ vertex contributes one spacelike and four timelike tetrahedra, and a $(3,2)$ vertex contributes five timelike tetrahedra. We extend the causal counting of the pure spacelike sextic to arbitrary even external degree $n\ge6$. An $n$-point diagram needs at least $n$ copies of the $(4,1)$ vertex. At this first possible order all internal lines are timelike, each internal degree is four, and there are $2n$ lines and $n+1$ independent loops. A cycle with links to the first and second neighbors gives a connected degree-four witness. There is no one-line bridge because every cut of a degree-four graph has even size. This determines which graphs may contribute before the full Lorentzian strand integrals. [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025), Eq. (76)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014)

Suppose the first finite nonzero rates in this projected channel are $C=c_6|g|^6$ and $D_n=c_n|g|^n$ for a weak dimensionless bare vertex $g$, with the clock normalization, bounce scales, other couplings and the finite coefficients held fixed. This is a conditional scaling hypothesis, allowing an arbitrary sign of $c_n$. In the canonically reconstructed Hubble rate, a radial potential monomial of degree $n$ contributes as $D_n x^{(n-6)/2}$, where $x=V/V_b$. Write $s=(n-6)/2>0$. When the stiff term $A/x^2$ first falls to the sextic term, $x_{\rm eq}\propto |g|^{-3}$. There
$$
 \frac{|D_n|x_{\rm eq}^s}{C}\ \propto\ |g|^{n-6-3s}=|g|^{-s}.
$$
Thus every nonzero leading coefficient at its first allowed order eventually overwhelms the putative sextic plateau as $|g|\to0$. A positive octic must be of order $|g|^9$ or smaller to remain subleading at stiff equality. Its first possible order is $|g|^8$. The octic correction becomes comparable to the sextic at $x\propto |g|^{-2}$, before the stiff term falls out. The same ordering holds for any one of these higher monomials, independently of its sign. Equivalently the field combination $gr$ grows without bound at the proposed onset, since $r/r_b=x^{1/2}$. This result allows cancellations, extra symmetry, running coefficients or a different quantum clock to change the hierarchy. It does not establish that a Lorentzian eight-point amplitude actually equals its first allowed projected coefficient.

## Gaussian signs and a finite static resummation

For a single regulated Gaussian timelike variable $B$ with unit variance and mixed interaction $gaB^4$, where $a$ denotes the external spacelike field, the formal effective potential is $-\log\langle e^{-gaB^4}\rangle$. Every connected scalar Wick contraction is positive. The coefficient of $(ga)^n$ at each even $n$ is $-\kappa_n(B^4)/n!$. Moment recursion and independent formal division of the logarithmic derivative give $-418185216$ at degree six and $-4602863812608$ at degree eight. In this benchmark the octic has the same destabilizing sign as the sextic. The result does not determine the sign after physical Lorentzian propagation and renormalization.

We also keep the spectator measure normalizable for both signs of the source by taking a finite static integral
$$
 I(\zeta)=\int_{\mathbb R} \exp[-B^2/2-\eta B^p-\zeta B^4]\,dB,
 \qquad \eta>0,\quad p=6,8,12.
$$
The exact induced action is $-\log[I(\zeta)/I(0)]$. For positive $\zeta$, the substitution $B=\zeta^{-1/4}u$ gives $\frac14\log\zeta+O(1)$. For $\zeta=-Z$ at large $Z$, the dominant saddle $B\sim[4Z/(p\eta)]^{1/(p-4)}$ yields a negative action proportional to $Z^{p/(p-4)}$. Asymptotic Laplace quadrature reproduces the powers $3$, $2$ and $3/2$. None produces a large-field sextic in this completion. The underlying static calculation omits the spatial and relational-time propagators. It illustrates specifically how resumming the finite spectator avoids the high-order polynomial extrapolation while losing the proposed plateau. [Exact counts and static integral replay](results/gft-higher-interaction.json)
