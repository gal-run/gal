# Area selection in paired sinc-root windows

The paired-return contribution falls to zero for every fixed \(\gamma>0\) on \(T\lesssim k^{-\gamma}\), including growing root radii and all angles. Here \(k\) is the comparable spin scale, \(T\asymp |b|+|d|\) is the translated-source dyad, and the coherent slack is fixed. Set \(r_j=2\pi j\), \(j\ge1\), and take smooth root widths
\[
 c k^{-1/2}\le D_j\lesssim \min(d_0,k^{-1/2+\delta}r_j^{0.17}),
\]
for fixed small \(d_0\) and sufficiently small \(\delta>0\). The three arguments \(v,v+b,v+d\) lie in the same \(D_j\) window of \(r_j\). The full determinant still requires the wider translations and neighborhoods without paired returns.

## Exact tracking of the two shifted radii

Use the coordinates of [the latitude estimate](GFT-LATITUDE-RETURNS.md). Write \(Z=\rho e\), \(r=|v|\), \(z=v\cdot e/r\), \(m=r\sqrt{1-z^2}\), and \(v=(m,0,rz)\) in the moving plane frame. For \(b=(x,y,0)\) and \(d=(u,w,0)\), the two coordinates of each translation remain in the plane perpendicular to \(e\). Work on \(|z|\le z_0<1\). Set \(A=xw-yu\) and \(D=D_j\).

Use the hyperbolic latitude flow \(z_s=(z\cosh s+\sinh s)/(\cosh s+z\sinh s)\), while holding \(r,e\), the planar frame, the transverse coordinates \(y,w\), the coherent state \(n\), and the exact squared detunings \(q_b=|v+b|^2-r^2\), \(q_d=|v+d|^2-r^2\) fixed. The positive-root formulas are
\[
 x_s=\frac{q_b-y^2}{m_s+\sqrt{m_s^2+q_b-y^2}},
 \qquad
 u_s=\frac{q_d-w^2}{m_s+\sqrt{m_s^2+q_d-w^2}},
 \qquad
 m_s=\frac{m}{\cosh s+z\sinh s}.
\]
Scale \(\rho_s=(m/m_s)\rho\), so \(-\rho_s r z_s=-\rho r(z\cosh s+\sinh s)\). The flow preserves all three unanchored radii exactly. On a fixed small complex flow disk, its axes have bounded derivatives with respect to \(s\), and the unanchored half-radius sine factors are \(O(D)\). Thus the relative fundamental matrices vary by \(O(D|s|)\), and they are unitary on the real flow. The fixed-slack spin amplitude costs \(C_\ell(1+kD)^\ell\) at \(\ell\) derivatives, using the tensor representation and Cauchy estimates. The anchored argument is within \(O(B)\) of \(3r_j\) on this disk, where \(B=D+T^2/r_j\). The squared anchor identity gives this bound because each preserved squared detuning is \(O(r_j D)\) and its extra quadratic terms are \(O(T^2)\). All four sinc weights retain \(C D^3 B/r_j^4\) at the same derivative scale. [Duflo Fourier conventions](https://arxiv.org/abs/1301.7750)

The coordinates \((z,q_b,q_d,y,w,\rho)\) have chart density proportional to \((m+x)^{-1}(m+u)^{-1}\) at fixed \(r\) and planar azimuth. These denominators are comparable to \(r_j\) and have bounded fixed-order logarithmic derivatives, since the shifts are absolutely small. The same holds for the spatial density and the dyadic cutoffs. In particular the cutoffs in the two exact shifted radial detunings are constant along this flow.

## The area derivative and the phase partition

The flow has \(z_s'=1-z_s^2\) and \(m_s'=-m_s z_s\). Set \(c_z=z\) at the center. Differentiating the exact radial equations gives
\[
 x'=c_z x-c_z\frac{x^2}{m+x},
 \qquad
 u'=c_z u-c_z\frac{u^2}{m+u}.
\]
Accordingly \(\rho'=c_z\rho\) and the chirp derivative is proportional to the defect
\[
 \mathcal D=A'-c_z A
   =-c_z\left(\frac{x^2w}{m+x}-\frac{yu^2}{m+u}\right).
\]

There is an area factor in the centered defect. At \(q_b=q_d=0\), put
\[
 h(y)=-\frac{y}{m+\sqrt{m^2-y^2}},
 \qquad
 j(y)=\frac{y^3}{(m+\sqrt{m^2-y^2})^2\sqrt{m^2-y^2}}.
\]
Then the centered area is \(A_* = yw(h(y)-h(w))\) and the centered defect is \(-c_z yw(j(y)-j(w))\). On the real chart, \(|h(y)-h(w)|\gtrsim |y-w|/r_j\) for small translations. On a fixed complex flow disk, the divided difference of \(j\) has size \(O(T^2/r_j^3)\). The centered parts on that disk are consequently controlled by the real-center area, even at coincident and zero transverse coordinates. Perturbing either squared detuning by \(O(r_jD)\) shifts its axial coordinate by \(O(D)\). The map \(x\mapsto x^2/(m+x)\) has derivative \(O(B/r_j)\) throughout the resulting segment. Also \(|A-A_*|\lesssim DT\). It follows, including fixed flow derivatives of every order \(\ell\), that
\[
 |\partial_s^\ell\mathcal D(s)|_{s=0}
 \le C_\ell\left(\frac{T^2}{r_j^2}|A|+\frac{DTB}{r_j}\right).
 \tag{1}
\]
The proof uses the analytic bounds just given and Cauchy's estimates. The same argument plus \(A'=c_z A+\mathcal D\) bounds all fixed derivatives of \(A\) by \(C_\ell(|A|+DTB/r_j)\). At collapsing chords the centered factor is the exact difference of quotients, so this estimate requires no area floor.

Let \(\rho\asymp L\). The normalized spatial radial derivative of the spatial phase plus the determinant chirp is
\[
 \rho\partial_\rho\left(-\rho r z+\frac{J\sqrt{k} A}{t\rho}\right)
 =-\rho r z-\frac{J\sqrt{k} A}{t\rho}.
\]
On a smooth sector \(|A|\ge C L^2 r_j/k^{3/2}\) with large constant \(C\), the chirp dominates, for fixed \(t\) bounded away from zero and infinity and \(J\asymp k\). The gap has size at least \(cLr_j\), with higher normalized derivatives bounded by its scale. The coherent factors and sinc product are constant in the spatial radial derivative.

Now take the high spatial part \(L\ge L_0\), \(L_0=k^{1+\zeta}D/r_j\), and its complementary area selector \(|A|\lesssim L^2 r_j/k^{3/2}\). Along the latitude flow the spatial linear derivative is exactly \(-\rho r\) at the center. The derivative of the residual chirp is \((J\sqrt{k}/(t\rho))\mathcal D\). By (1) its size relative to \(Lr_j\) is at most
\[
 C\left(\frac{T^2}{r_j^2}
       +\frac{k^{3/2}DTB}{L^2r_j^2}\right)
 \le C\left(\frac{T^2}{r_j^2}+k^{-1/2-2\zeta}\frac{TB}{D}\right).
\]
Since \(D\gtrsim k^{-1/2}\), the last term is \(O(k^{-1/2-2\zeta}T+k^{-2\zeta}T^3/r_j)\). A fixed small translation bound gives a positive phase gap of size \(Lr_j\). The fixed higher phase derivatives have the same upper scale. On the area cutoff transition, the derivative bounds for \(A\), divided by the area scale \(L^2r_j/k^{3/2}\), are bounded by constants by the same inequality. Repeated integration by parts gives arbitrary inverse powers since \(Lr_j\ge k^{1+\zeta}D\) and the amplitude derivative costs \(1+kD\). The high-area radial part has at least the same suppression. [Nonstationary integration by parts](https://math.mit.edu/~dyatlov/semisnap/exercises2.pdf)

In the polar charts \(|z|\ge z_1>1/\sqrt3\), use the earlier coupled dilation of both planar shifts, the planar part of \(v\), and \(\rho\). It keeps the chirp fixed, preserves the root widths and has spatial gap \(cLr_j\) with derivative cost \(1+kD\). Taking \(z_1<z_0<1\) makes the high estimates cover the sphere. On the low spatial part \(L\lesssim L_0\), use a **fixed** area threshold \(Q=Ck^{1/2+2\zeta}D^2/r_j\). At \(|A|\ge Q\) the normalized spatial radial chirp gradient has size at least \(c L_0r_j\) on every low spatial dyad and dominates the other term. The area selector is independent of \(\rho\) at fixed \(r_j,D,T\). This eliminates the large-area low spatial part. Its spatial dyads sum by the factor \(L\) in the measure. The retained low spatial part has \(|A|\lesssim Q\).

## Area sublevel measure and root summation

If \(T^2\lesssim r_jD\), the previous two-strip absolute bound suffices. The four sinc weights, the \(v\) radial measure, and the two planar areas give \(C r_j^{-2}D^6T^2 B(1+\log(r_j/T))\). After multiplying by the relative-source Jacobian \(O(k^3)\) and length \(L_0\), use \(B\lesssim D\) to obtain
\[
 C k^{4+\zeta}r_j^{-3}D^8T^2(1+\log(r_j/T)).
 \tag{2}
\]

Consider \(T^2\ge C_0 r_j D\) with sufficiently large \(C_0\). At fixed \(v\), write \(V=P_{e^\perp}v\) and \(m=|V|\). The planar endpoints \(V+b,V+d\) have radii \(m_b,m_d\) with \(|m_b^2-m^2|+|m_d^2-m^2|\le C r_j D\). One translation has length comparable to \(T\), so \(2V\cdot b+|b|^2=O(r_j D)\) or the corresponding equation for \(d\) implies \(m\gtrsim T\). It follows that \(m_b,m_d\asymp m\) and \(|m_b-m|+|m_d-m|\lesssim r_jD/m\).

Replace both planar endpoint radii by \(m\) at fixed endpoint angles \(\theta_b,\theta_d\). The corresponding centered chords, \(\tilde b,\tilde d\), differ from the original shifts by \(O(r_j D/m)\). Their area changes by \(O(r_jDT/m)\) and at least one chord still has length \(\gtrsim T\). Suppose it is the first chord. Their exact area identity is
\[
 |\tilde b\times\tilde d|
  =4m^2\left|
    \sin(\theta_b/2)\sin(\theta_d/2)
       \sin((\theta_d-\theta_b)/2)\right|.
\]
Here \(|\sin(\theta_b/2)|\gtrsim T/m\). On the circle, at least one of the distances of \(\theta_d\) to \(0\) and to \(\theta_b\) is \(\gtrsim T/m\). If the area is at most \(U\), the other distance is therefore \(O(U/T^2)\). The full admissible angular interval for a shift of size \(O(T)\) has length \(O(T/m)\). Uniformly at fixed exact endpoint radii and first angle, the absolute second angular measure is bounded by
\[
 C (T/m)\min\!\left(1,\frac{Qm}{T^3}+\frac{r_j D}{T^2}\right).
 \tag{3}
\]
Interchanging the first and second chords covers the other selection. This estimate uses an absolute upper bound for the angular measure, so it applies even when the exact annular portion is smaller than the full window.

The planar measures in the exact endpoint radii and angles are \(r_b\,dr_b\,d\theta_b\) and \(r_d\,dr_d\,d\theta_d\), where \(r_b=|v+b|\) and \(r_d=|v+d|\). The angular cap (3) thus multiplies the earlier two-strip mass. Bounding \(m\le C r_j\) in this cap gives the same gain before integration over the direction of \(v\). The spherical angular integral of \(\min(1,T/m)^2\) is \(O((T/r_j)^2(1+\log(r_j/T)))\), since the polar measure near \(m=0\) is comparable to \(m\,dm/r_j^2\). Together with \(B\lesssim T^2/r_j\), the low-region contribution is bounded by
\[
 C\left(k^{9/2+3\zeta}r_j^{-4}D^9T
       +k^{4+\zeta}r_j^{-3}D^8T^2\right)(1+\log(r_j/T)).
 \tag{4}
\]
For the specified growing root widths, the root exponents are at most \(-4+9(0.17)<-1\) and \(-3+8(0.17)<-1\). The spin powers gain \(k^{-\gamma}\) and \(k^{-2\gamma}\) respectively when \(T\lesssim k^{-\gamma}\), up to factors \(k^{O(\delta+\zeta)}\) and logarithms. Taking, for example, \(9\delta+4\zeta<\gamma\) is sufficient after summing the positive-power translation dyads. This also covers (2). The argument is uniform for the paired root windows and all orientations.

## Reproduction

Run the numerical controls with Python and mpmath from the verification directory.

    python python/gft_small_area_returns.py

The controls check exact radius preservation, the area-factor derivative through collapsing chords, the high-spatial phase gap, and the annular angular sublevel bound. The Lean claims check supporting identities and the exponent implications. The integration and sublevel estimates above are analytical.

The guest run passed 192 exact-flow controls and 72 annular controls with 3,600 angles per annular case. The maximum radius identity error was \(4.66\times10^{-89}\). The minimum normalized high-spatial phase gap was 0.999996725, and the maximum sampled normalized defect-derivative ratio was 21.602 against the control bound of 50. The initial linear-latitude flow exceeded that bound for a second derivative. The hyperbolic flow passed the same bound and is the flow used in the derivation.
