# Latitude transport through paired sinc returns

For comparable spins and fixed slack, the small-translation paired-return contribution vanishes on the growing family of sinc roots for every translation cutoff \(T\lesssim k^{-\gamma}\) with \(\gamma>1/8\). The proof below covers the region away from the poles, including the equator and \(z^2=1/3\). The polar part uses the earlier joint planar and spatial dilation. The four sinc factors and exact determinant chirp are retained.

## Transport at fixed total radius

Let \(Z=\rho e\), \(r=|v|\), and \(z=v\cdot e/r\). Work first on \(|z|\le z_0<1\) in the orthonormal frame \(p=P_{e^\perp}v/|P_{e^\perp}v|\), \(e\times p\), \(e\). Write \(v=(m,0,rz)\), \(m=r\sqrt{1-z^2}\), \(b=(x,y,0)\), and \(d=(u,w,0)\). The phase factors of interest are
\[
 -\rho\,r z+\frac{J\sqrt{k}}{t}\frac{A}{\rho},
 \qquad A=xw-yu.
\]
The coherent factors will be differentiated as part of the amplitude. Keep \(e,p,r,n\) fixed. Translate \(z\) to \(z+s\) and use
\[
 m_s=r\sqrt{1-(z+s)^2},
 \qquad F_s=\frac{m}{m_s},
 \qquad (x_s,u_s,\rho_s)=F_s(x,u,\rho).
\]
Both transverse components stay fixed. The area and the spatial radius acquire the same factor \(F_s\). Hence the chirp is exactly constant, including for \(A=0\), and
\[
 \frac{d}{ds}(-\rho_s r(z+s))\bigg|_{s=0}
   =-\frac{\rho r}{1-z^2}.
\]
All higher fixed-order derivatives in \(s\) are \(O_j(\rho r)\) on this chart. The density \(dv=r^2\,dr\,dz\,d\phi\) is smooth in these coordinates. In \(dz\,dx\,dy\,du\,dw\,d\rho\) the flow generator is
\[
 \partial_z+\frac{z}{1-z^2}
     (x\partial_x+u\partial_u+\rho\partial_\rho),
\]
with bounded divergence and fixed derivatives. The same bounds hold after inserting the smooth angular and shell cutoffs.

## Exact detunings and differentiated weights

Suppose \(r, |v+b|, |v+d|\) are all within \(C D\) of the same positive sinc zero \(r_j=2\pi j\), with \(0< D\le d_0\) for a fixed small \(d_0\). When the translations have size \(|b|+|d|\asymp T\) with a fixed small upper bound, the identity \(|v+b|^2-r^2=2mx+|b|^2\) gives
\[
 |x|+|u|\lesssim D+T^2/r_j.
\]
For the transported squared radii the changes are exactly
\[
 \begin{split}
 |v_s+b_s|^2-|v+b|^2&=(F_s^2-1)x^2,\\
 |v_s+d_s|^2-|v+d|^2&=(F_s^2-1)u^2,\\
 |3v_s+b_s+d_s|^2-|3v+b+d|^2&=(F_s^2-1)(x+u)^2.
 \end{split}
\]
These follow by \(m_sF_s=m\). The first two radii remain within \(O(E)\) of their root on a fixed small complex flow disk, where
\[
 E=D+T^4/r_j^3.
\]
Their variations from their real centers are \(O(E |s|)\). The anchored radius starts within \(O(B)\) of \(3r_j\), where \(B=D+T^2/r_j\), and also varies by \(O(E|s|)\). The bound at the center follows either from the exact anchored square or from the bound on \(x+u\). Total radius \(r\) is constant.

The fundamental matrices at the unanchored arguments vary by \(O(E|s|)\) from their real-center matrices. The sine of the real-center half radius is \(O(D)\), the axis changes by \(O(|s|)\) on the complex disk, and the radial change is \(O(E|s|)\). The total argument has fixed radius in this calculation. Products and inverses used in the relative rotations obey the same bound, with unit norm at real centers. Their spin tensor powers therefore have bounded operator norm on a disk of radius \(c/(1+kE)\) at comparable spins. Fixed-slack coherent matrix entries can be taken in this tensor representation with its real unitary norm. Cauchy's estimate gives derivative cost \((1+kE)^j\) at any fixed order \(j\).

Narrow the disk further to a radius proportional to \(\min(1,(kE)^{-1},D/E)\) when needed for the sinc weights. All fixed derivatives of the product then retain \(C D^3 B/r_j^4\), times the derivative cost \((1+kE+E/D)^j\). Smooth cutoffs in the two exact radial detunings incur at most the additional \(E/D\) cost. The cutoffs in physical radius, translated-source size and the angular chart have bounded flow derivatives on fixed-ratio dyads. The argument for the differentiated trigonometric weights uses the ordinary analytic continuation with the square-root branch through the positive real radius. The algebraic radial identities above extend on that same disk. [Duflo plane waves](https://arxiv.org/abs/1301.7750)

## Integration and growing-root sum

For each bounded translated-source shell the inserted source cutoffs allow removal of the relative Gaussian regulator at fixed spin before these integrations. On a spatial radial dyad \(\rho\asymp L\), if
\[
 L r_j\ge C k^\zeta(1+kE+E/D),
\]
repeated integration by parts along the displayed vector field costs one inverse power of \(L r_j\) per derivative. The chirp is constant and the derivative of the remaining spatial phase is bounded below by \(c L r_j\). The derivative and divergence estimates above then give an arbitrary inverse power in \(k\), preserving the four-sinc radial weight. Truncating to the physical spatial scale and summing its dyads costs at most a fixed polynomial and logarithmic prefactor. This is the nonstationary phase step. [Integration by parts for nonstationary phase](https://math.mit.edu/~dyatlov/semisnap/exercises2.pdf)

For the complementary spatial range assume \(D\ge k^{-1}\), so \(1+kE+E/D\lesssim kE\). At fixed \(v\) on the nonpolar chart the two return strips have planar areas \(O(DT)\) each by changing \(x,u\) to the exact shifted radii. Their longitudinal Jacobians are bounded below because \(m\gtrsim r_j\) and \(T\) is absolutely small. Combining the strips, the total radial width \(D\), the radial measure \(r_j^2\), and the four sinc factors gives the absolute \(v,b,d\) mass
\[
 C r_j^{-2}D^6T^2 (D+T^2/r_j).
\]
Multiplying by the relative-source Jacobian \(J^2k=O(k^3)\) and the low spatial length \(O(k^{1+\zeta}E/r_j)\), gives the bound
\[
 C k^{4+\zeta}r_j^{-3}
 \left(D^8T^2+\frac{D^7T^4}{r_j}
       +\frac{D^7T^6}{r_j^3}+\frac{D^6T^8}{r_j^4}\right).
\]
Take \(D=D_j\) with \(k^{-1}\le D_j\lesssim k^{-1/2+\delta}r_j^{0.17}\) and the fixed small cap. All four root sums converge even if one sums over the entire family: their largest exponent in \(r_j\) is \(-3+8(0.17)<-1\). After summing \(T\)-dyads below \(Ck^{-\gamma}\), their spin exponents have the respective leading terms \(-2\gamma,\ 1/2-4\gamma,\ 1/2-6\gamma,\ 1-8\gamma\), plus \(O(\delta+\zeta)\). They are all negative at \(\gamma>1/8\) with sufficiently small positive \(\delta,\zeta\).

The polar dilation keeps the determinant chirp constant by multiplying \(\rho\) and the planar area by the same square factor. Its spatial gradient is \(\rho r(1/z-3z)\), bounded away from zero in units of \(\rho r\) on \(|z|\ge z_1>1/\sqrt{3}\). There the previous lower-spatial bound is \(Ck^{4+\zeta}r_j^{-3}D_j^7T^2(D_j+T^2/r_j)(1+\log(r_j/T))\). Its two terms have the first two spin exponents above, with a harmless logarithm. Overlapping \(z_1<z_0<1\) covers every angle. This establishes the \(1/8\) sufficient threshold for the growing-root paired windows. The estimate leaves translations outside this range and nonpaired root neighborhoods open.

## Reproduction

Run the numerical controls with Python and mpmath from the verification directory.

    python python/gft_latitude_returns.py

The controls cover 96 cases across three root radii, including exact returns, the equator, and both signs of \(1/\sqrt{3}\). The Lean claims check the supporting algebra and exponent inequalities. The integration and summation estimates above are analytical.
