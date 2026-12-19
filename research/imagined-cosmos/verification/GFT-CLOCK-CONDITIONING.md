# Finite-resolution quantum clocks and large-volume conditioning

In a relational quantization, the geometry associated with a clock reading can be defined by conditioning a joint state on a clock effect. The free GFT construction by Calcinari and Gielen gives a case where changing to the Page–Wootters representation reproduces the canonical dynamics. The positive-operator-valued measurement framework also describes nonideal clocks. [Calcinari and Gielen, *Quantum* 9, 1610 (2025)](https://quantum-journal.org/papers/q-2025-01-27-1610/) · [Höhn, Smith and Lock, *Physical Review D* 104, 066001 (2021)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.104.066001)

Consider a normalized joint state $\Omega$ on a clock and geometry Hilbert space, a positive geometry volume $\hat V$, and any clock effect $0\le E_\chi\le I$. Let $r_\chi=\operatorname{tr}\Omega(E_\chi\otimes I)>0$ be the probability of the clock outcome. The conditional volume probability for its spectral projector $P_B$ is
$$
 \Pr(V\in B\mid E_\chi)=
 \frac{\operatorname{tr}\Omega(E_\chi\otimes P_B)}{r_\chi}.
$$
The positive operator inequality $E_\chi\otimes P_B\le I\otimes P_B$ gives
$$
 r_\chi\,\Pr(V\in B\mid E_\chi)\le \Pr_{\rm prior}(V\in B).
$$
If the conditional mean is $\bar V_\chi$, with bounded relative standard deviation $D$, set $B=[\bar V_\chi/2,\infty)$. Paley–Zygmund gives conditional probability at least $1/[4(1+D^2)]$. The unconditional probability in the same interval tends to zero as $\bar V_\chi\to\infty$. Thus $r_\chi\to0$, even if the clock effects have no operator limit. More quantitatively, if the prior geometry has a finite moment $M_m=\langle V^m\rangle_{\rm prior}$ for $m>0$, Markov's inequality yields
$$
 r_\chi\le 2^{m+2}(1+D^2) M_m\,\bar V_\chi^{-m}.
$$
For a de Sitter mean under the canonical clock reconstruction, $\bar V_\chi$ grows as $(\chi_*-\chi)^{-1}$, so every finite prior moment supplies a corresponding power of endpoint suppression. This test assumes a fixed normalized joint state and a fixed geometry volume. An idealized generalized history state without a normalized prior measure is outside the stated bound and requires its own probability construction.

The usual regular conditioning case gives a stronger statement. If $E_\chi\to E_*$ in operator norm and $r_*>0$, the unnormalized reduced states converge in trace norm. Indeed the trace norm of their difference is bounded by $\|E_\chi-E_*\|$ via duality with bounded geometry observables. Dividing by $r_\chi$ preserves trace-norm convergence. The normalized conditional volume distributions are therefore tight.

## A normalizable control with fixed and shrinking clock resolution

Let the true clock distance $s$ have density $3s^2$ for $0< s< 1$. Given $s$, take $V=R/s$ where $R$ is uniform on $[0.9,1.1]$. This specifies a normalized joint density on the two positive coordinates $(s,V)$. Its square root is an ordinary bipartite Hilbert-space vector. The prior has finite first and second volume moments. To register a reading at $y>0$, use a bounded Gaussian effect $E_{y,\epsilon}(s)=\exp[-(s-y)^2/(2\epsilon^2)]$.

At fixed resolution $\epsilon=0.02$, observations approaching the endpoint give a finite limiting mean volume of approximately $\sqrt{2/\pi}/\epsilon=39.89$ in the chosen units. The half-line approximation in this expression omits an exponentially small upper-boundary correction. If instead $\epsilon=y^2$, the clock window remains narrow relative to the distance from the endpoint. Then
$$
 \bar V_y\sim y^{-1},\qquad
 \frac{\Delta V_y}{\bar V_y}\to\frac{0.1}{\sqrt3},\qquad
 r_y\sim3\sqrt{2\pi}\,y^4.
$$
The replay resolves both cases down to $y=10^{-7}$. The moving narrow effect can maintain low relative fluctuations in this control, while its observation probability falls to roughly $7.52\times10^{-28}$. The inverse volume–clock correlation was specified explicitly. A cosmological model would need to derive that correlation and describe what physical clock readout supports its normalized probabilities. [Numerical replay](results/gft-clock-conditioning.json)
