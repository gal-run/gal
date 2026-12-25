# Part A. What stands behind the paper

## 1. The numbers of the paper

Every number of the paper is either calculated by `whitepaper/check_paper.py` or looked up by it in a recorded result. The script stops if a number has gone from the text or no longer agrees with its source. The value is given in the unit in which the script compares it.

NUMBERS

## 2. The two worlds with the same beginning

**Statement.** Let $G,Z,v,p,E,Q$ and the starting values $R_0,(dR/d\chi)_0$ be fixed, with $R_0>0$. For each strength $c$ there is exactly one constant $C(c)$ for which the solution has these starting values, and for $c>0$ on an expanding branch without a turning point the expansion rate tends to $H_\infty^2=4p^2c/(9v^2Z)$. So $c$ and $2c$ begin with the same expansion rate and end with $\Lambda_2=2\Lambda_1$.

**Proof.** The integrated equation at the start is linear in $C$ with coefficient one, and gives $C(2c)=C(c)-cR_0^6/Z$. Insert $V=vR^2$ in $H=\tfrac23(p/V)(dR/d\chi)/R$. The terms of $H^2$ fall as $V^{-2}$, $V^{-3}$ and $V^{-4}$, except the one that is written above. The term $|\sigma|^6$ and its derivatives up to the fifth vanish at $\sigma=0$, so every matching condition with five or fewer quanta at the symmetric state is the same for both. $\square$

**What was checked.** Eight Lean statements, with a second check by an independent kernel. Exact arithmetic for 16 matched examples. The contraction of two elementary acts with one cut-off: the factor $2\binom52^2=200$, 32 assignments of spin one half, 27 integrals over the frequency. Study 1, study 24 and the earlier version of the main text give the details.

**What it doesn't say.** The calculation of the contraction is in imaginary time, with a cut-off, and for one mode. The limit without a cut-off, the full sum over all graphs and the stability of the whole theory are open. The statement is about what lower orders fix, and at this order only. If a complete theory fixes $c$, the statement no longer applies to it.

## 3. The response of a stable vacuum

**Setting.** Matter falls in one metric. The Lagrangian density is
$$
\tfrac12F(\phi)\mathcal R+f(\phi)\mathcal G-\tfrac12G_{ij}(\phi)\,\partial_\mu\phi^i\partial^\mu\phi^j-W(\phi)-T ,
$$
with any finite number of fields, $F>0$, $G_{ij}$ positive definite, the Gauss–Bonnet invariant $\mathcal G$ and a constant added energy $T$. The vacuum is a state with constant fields and constant $h=H^2>0$ that changes smoothly with $T$.

**Statement.** If the homogeneous stiffness $\mathcal M$ defined below has no negative eigenvalue, then $3F\,dh/dT\ge1$. In Einstein's theory with the same $F$ it is 1.

**Proof.** The state obeys $3Fh=W+T$ and $W_i=6hF_i+24h^2f_i$. Put $b_i=F_i+8hf_i$, and let $s^i=d\phi^i/dT$. Removing the disturbance of $H$ from the homogeneous equations by means of the constraint leaves the kinetic matrix $G+3bb^{\mathsf T}/(2F)$, which is positive, and the stiffness $\mathcal M=\nabla\nabla W-6h\nabla\nabla F-24h^2\nabla\nabla f-6h\,bb^{\mathsf T}/F$. A negative eigenvalue of $\mathcal M$ gives a disturbance that grows. Differentiating the two equations of the state along $T$ gives $\mathcal Ms=2b/F$ and $3F\,dh/dT=1+3h\,b^{\mathsf T}s$. Therefore
$$
3F\frac{dh}{dT}=1+\frac{3Fh}{2}\,s^{\mathsf T}\mathcal M\,s\ \ge\ 1 .\qquad\square
$$

**What was checked.** Lean checks, for any number of fields, the step from the two differentiated equations of the vacuum to the identity and the inequality, and an example that shows that the condition $H^2>0$ is needed ([`StableVacuumResponse.lean`](../verification/lean/StableVacuumResponse.lean)). It doesn't check the equation of the disturbances, which computer algebra derived a second time for one field. A second program solved the original nonlinear equations for 150 states with one to six fields: 56 were stable and all obeyed, 94 were unstable and 80 of them reduced the response.

**Why $h>0$ is needed.** Take $F=1$, $f=\phi/\mu$ and $W=24q^4\phi/\mu$, as Copeland, Ghataore, Niedermann and Padilla do ([arXiv:2111.11448](https://arxiv.org/abs/2111.11448)). The equation of the field gives $h=\pm q^2$ whatever $T$ is, so that $dh/dT=0$. The formula above gives $\mathcal M=-6hb^2$ with $b=8h/\mu$. This is positive, and the state stable, exactly where $h$ is negative. The theorem therefore ends at $h=0$, and on its own side the example confirms it.

**What was known.** Niedermann and Padilla ([arXiv:1706.04778](https://arxiv.org/abs/1706.04778)) treat small disturbances of flat and of expanding space, with any exchange of fields that conserves probability, and find that the response to a constant energy can't be made to vanish. Their class is wider than ours in the kind of exchange. Ours follows the whole curved family of states and gives a bound.

**What it doesn't say.** Fields that keep moving aren't covered, nor matter that falls in several metrics, nor laws that involve all of space and time. The comparison is made with the local value of $F$. A measured constant of Newton can contain a further force of the fields. Studies 61 and 79 give the details, and studies 69 to 72 and 80 to 96 examine the ways around it.

## 4. The forty-eight ideas

The question was put to each idea in the form in which its authors published it. The sorting into four groups is ours. *Sorted* means that we only asked where the number sits. *By hand* means that we examined the idea and found the place at which the number goes in. *Fails* means that it contradicts itself or a measurement, in the version that we tested.

IDEAS

The full record of each idea, with the protocol and the corrections, is in [the census](../verification/THEORY-CENSUS.md).

## 5. The two computed universes

**What is computed.** 256³ = 16,777,216 points move under Newton's gravity in an expanding box with a side of 240 megaparsecs divided by $h=0.69$, from redshift 49 to today. Gravity is calculated on a mesh of 512³ cells. Both universes have a matter fraction of 0.31, a baryon fraction of 0.048, $A_s=2.1\cdot10^{-9}$ and $n_s=0.965$, and the same random start. The starting unevenness is the linear spectrum of CAMB with displacements to second order. The dark density is $\rho_0$ in the one, and $\rho_0[1+\tfrac1{10}(1-a^3)]$ in the other.

**Why one tenth.** The change of the sum of squares against a constant energy, with the 13 distances of galaxies and one collection of exploding stars at a time. A positive number means that the constant fits better. The amount of matter, the length of the ruler and the brightness of the stars are free.

| Stars | $\beta=\tfrac1{10}$ | $\beta=\tfrac12$ | with the oldest light, $\tfrac1{10}$ | with the oldest light, $\tfrac12$ |
|---|---:|---:|---:|---:|
| none | −1.2 | −1.5 | +0.4 | +8.8 |
| Pantheon+ | −4.5 | +29.9 | −2.9 | +52.5 |
| DES, first evaluation | −9.4 | +5.7 | −9.4 | +26.3 |
| DES, new evaluation | −6.1 | +23.7 | −4.8 | +50.3 |
| Union3 | −5.5 | −5.0 | −4.3 | +8.3 |

The two evaluations of DES use mostly the same stars. The [program](../verification/python/rising_energy_distances.py) calculates the first two columns in two ways that share no code. The value one tenth was fixed from these distances before the universe was computed.

**Does the result depend on how it is computed?** We repeated both universes with 128³ points, with nearly twice the steps, with twice the mesh, and with three other random starts. The ratio of the two in the square of the clumping, between 0.1 and 1 $h$/Mpc, is 0.976. The steps change it by 0.0001, the mesh by 0.0009 and the starts by 0.0033 at most. The limit that we had set was 0.005.

**What had to be true before we used it.** Three of the nine tests are made for each universe, two compare the clumping with HMcode, a formula that was fitted to much larger calculations of others, and one compares the two universes with each other.

TESTS

**A test of the tests.** We also computed a small universe with gravity 10% too strong. Six of the nine tests refused it, and the same small universe with right gravity passed all nine.

**What is left out.** Gas, stars, light, neutrinos with mass, and everything smaller than about two million light-years. The dark energy is smooth. The masses are those of dark and ordinary matter together. The size of the box limits the largest waves.

**The film.** It shows this calculation, and the measurements themselves: 1543 exploding stars from 1701 light curves of Pantheon+ in their true directions, the 13 distances of DESI's second release, and the sky of WMAP. A line at the lower edge says at each moment what is measured, what is computed and what is only a drawing. Drawings are: the stones, the rings of sound, the 123 rings, the net of the quanta, the lights of the ideas and of the studies. Between two stored states of the universe the points are moved smoothly. At the start a small shift, which fades, hides the grid on which the points were placed. Colour shows density, since dark matter has none. The music is played by the same data. Its [folder](../simulation/README.md) makes everything from the beginning.

## 6. What we had to correct

- Version 0.1.0 of this paper compared a changing energy with the distances of galaxies alone, for $\beta=\tfrac12$, and concluded that the distances of today decide nothing. An own study, with exploding stars, had already preferred a much smaller change, and the paper didn't mention it. With the stars, $\beta=\tfrac12$ is in conflict with two of four collections. The second universe has been computed again with $\beta=\tfrac1{10}$.
- Version 0.1.0 said that the second universe is less clumped by 12 hundredths in the usual measure. In that measure it is 5 hundredths. The number 12 was the difference in the square, averaged over small scales. The program that compares the paper with its sources didn't notice, since the number agreed with its source, and only its name was wrong.
- Version 0.1.0 stated the theorem of § 5 without the condition that the vacuum expands, which stood only in this supplement.
- An earlier version of study 4 said that a vacuum which changes with the expansion fits the measurements of 2024 within about two standard errors. A sign in the program was wrong. With the right sign the fit is bad, and the model is disfavoured by that comparison. Its present density is free in any case.
- The leftover of the law that balances energy over the whole history had been recorded in our census as finite but arbitrary. For ordinary matter it is neither. Study 98 corrects this.
- Growth of structure in nonlocal gravity was at first counted among the failures. The registered verdict was that it can't be told from a constant. It is now in the group *by hand*.
- One of two published cases of the principle that counts observers couldn't be reproduced (study 108), and one of six numbers of the condition at the observer (study 103). We don't know the cause.
- Several studies registered a test that then turned out not to be informative, for instance the expansion to fourth order of study 93. They are printed as they are.

## 7. How the work was done

A question was written down first, with its sources, the calculation, the control that must fail, and the rule by which the result would be judged. Then AI agents carried out the calculation and the proof, and a second program, which doesn't share code with the first, repeated the numbers. Each change of a rule was recorded with its date. The later studies follow this order throughout, the earlier ones only partly. The author chose the questions and the order of the work, and answers for the text.

There are 358 files with more than 4000 statements in Lean that are marked as theorems. Most are small steps. A checked proof guarantees that the conclusion follows from the assumptions. It says nothing about whether nature obeys them.

Nobody outside has repeated the work yet. Everything that is needed for it is public: the programs, the results, the proofs, and a list of the files of others with their addresses and digests.

## 8. Data of others

| What | From | Terms |
|---|---|---|
| Distances of galaxies | DESI, second release, [arXiv:2503.14738](https://arxiv.org/abs/2503.14738) | The published values are used with their source |
| Exploding stars | Pantheon+, [arXiv:2202.04077](https://arxiv.org/abs/2202.04077) | Fetched from the authors' repository, not copied here |
| The oldest light, as a picture | WMAP, nine years, from NASA's LAMBDA archive | Fetched from the archive, not copied here |
| The oldest light, as numbers | Planck 2018, [arXiv:1807.06209](https://arxiv.org/abs/1807.06209) | The published values are used with their source |
| Growth of structure | 6dF Galaxy Survey, Sloan Digital Sky Survey | The published values are used with their source |
| Linear spectrum | [CAMB](https://camb.info) by A. Lewis and A. Challinor | Used as a program |
| Instruments of the music | VSCO 2 Community Edition and VCSL, Versilian Studios | CC0 |
