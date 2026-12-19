# Scalar-clock unitarity and sustained acceleration

## A concentration obstruction at finite scalar time

Let $\hat V$ be a fixed positive self-adjoint volume operator in the Schrödinger picture. Write $\bar V(\chi)=\langle\psi(\chi),\hat V\psi(\chi)\rangle$ and $\delta(\chi)=\Delta V(\chi)/\bar V(\chi)$. Use a canonical homogeneous massless scalar clock with nonzero conserved charge $\pi_\chi$. Orient the clock to make $\pi_\chi>0$ and assume the effective proper-time map and scale factor are
$$
 \frac{dt}{d\chi}=\frac{\bar V(\chi)}{\pi_\chi},
 \qquad a(t)\propto\bar V(\chi(t))^{1/3}.
$$
Assume the normalized relational state has a norm limit at each finite clock value it approaches. A strongly continuous unitary group on the full scalar-time line guarantees this assumption. The argument below needs only the norm limit at the future endpoint.

If expansion has $\dot a>0$ and $\ddot a\ge0$ from some sufficiently late time on, $a(t)$ grows at least linearly. Hence $\bar V\to\infty$, but
$$
 \chi_*-\chi(t)=\pi_\chi\int_t^\infty\frac{ds}{\bar V(\chi(s))}<\infty.
$$
The same step holds for any asymptotic lower bound $a(t)\ge c t^p$ with $p>1/3$. Let $\psi_*$ be the normalized state at the endpoint. For each fixed $0< \theta< 1$, denote by $P_\chi$ the spectral projection of $\hat V$ onto $[\theta\bar V(\chi),\infty)$. The spectral theorem gives $P_\chi\psi_*\to0$. The triangle inequality then gives $\|P_\chi\psi(\chi)\|\le\|P_\chi\psi_*\|+\|\psi(\chi)-\psi_*\|\to0$. For finite second moment the Paley–Zygmund inequality bounds the same probability from below. Together they give
$$
 \frac{(1-\theta)^2}{1+\delta(\chi)^2}
 \le \operatorname{Prob}_{\chi}\big[V\ge\theta\bar V(\chi)\big]
 \le \big(\|P_\chi\psi_*\|+\|\psi(\chi)-\psi_*\|\big)^2
 \longrightarrow 0.
$$
Thus relative fluctuations must diverge if the mean-volume trajectory satisfies the late-time acceleration hypothesis. If second moments are undefined, the upper bound still implies tightness of the volume distributions near the endpoint. Any volume quantile at a fixed probability strictly less than one stays bounded. The result also holds for density operators converging in trace norm, using the trace-norm bound on the difference of spectral probabilities. The Hamiltonian may couple arbitrarily many modes. The proof uses no positivity or growth law for its energy.

## A unitary control with an expanding mean and a bounded median

On $L^2(\mathbb R)$ take a translation group with self-adjoint generator $-i\partial_x$, volume $(\hat V\psi)(x)=|x|^{-4}\psi(x)$, and endpoint packet $\psi_*(x)=\sqrt{30}\,x(1-x)\mathbf 1_{(0,1)}(x)$. At distance $\tau=\chi_*-\chi>0$, let $\psi_\tau(x)=\psi_*(x-\tau)$. The state lies in the translation generator domain and its momentum second moment is $10$. The volume moments are finite before the endpoint. With the substitution $x=\tau y$ in the moment integrals,
$$
 \bar V=30\int_0^1\frac{x^2(1-x)^2}{(x+\tau)^4}\,dx
 \sim\frac{10}{\tau},\quad
 \langle V^2\rangle\sim\frac{2}{7\tau^5},\quad
 \delta\sim\frac{\sqrt{2/7}}{10}\tau^{-3/2}.
$$
Differentiating the same integral gives $-\partial_\tau\bar V\sim10/\tau^2$. The assumed proper time diverges logarithmically and the Hubble rate inferred from the mean tends to $\pi_\chi/30$. The median is $(\tau+1/2)^{-4}\to16$. At $\tau=10^{-7}$ the replay gives a mean volume of roughly $10^8$, while only $1.65\times10^{-5}$ of the probability lies above half that mean. The measured relative fluctuation slope is $-1.4999$ to four decimal places. An apparently de Sitter mean can therefore come from a diminishing probability tail even in a normalized, strongly continuous quantum evolution. [Numerical and probability replay](results/gft-clock-concentration.json)

## Relation to published quantum cosmology

[Pawłowski and Ashtekar, *Physical Review D* 85, 064001 (2012)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.85.064001) exhibit the finite scalar-time endpoint of classical positive-$\Lambda$ expansion and study self-adjoint extensions in loop and Wheeler–DeWitt quantizations. [Gielen and Menéndez-Pidal, *Classical and Quantum Gravity* 39, 075011 (2022), Sections 4–5](https://eprints.whiterose.ac.uk/id/eprint/184316/7/Gielen_2022_Class._Quantum_Grav._39_075011.pdf) obtain quantum reflection in a scalar-clock minisuperspace model. They use a finite volume cutoff when evaluating an integral for the plotted expectation value that has a logarithmic divergence [Eq. (87) and Appendix A.4]. Their result gives a model-specific realization of departure from unlimited classical expansion. The proof here gives a different statement about spectral probabilities and fluctuations under explicit assumptions, without assuming reflection or interpreting cutoff means as true operator moments.

The conclusion applies to late-time acceleration under a canonical scalar reconstruction with a fixed volume and a normalized endpoint. Accelerated expansion over a finite observational interval is compatible with the bound. A physical model with a different conserved-current map, a time-dependent physical volume operator, or evolution that has no normal endpoint requires a separate derivation of its observable predictions. The analysis does not determine $\Lambda$ or claim a measured departure from $\Lambda$CDM.
