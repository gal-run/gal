# Evolving dark energy with full Planck spectra and public galaxy shear

This study compares two flat background and perturbation models using the same public likelihoods. The null model uses a cosmological constant. The evolving model uses $w(a)=w_0+w_a(1-a)$. The measured quantity is the reduction in fitted chi-squared when the two equation-of-state parameters can vary. We test how that reduction changes when a galaxy cosmic-shear likelihood is added.

The best-fit advantage of the evolving model changes from 4.85 to 4.90 in penalized chi-squared on adding DES Year 1 shear to the Pantheon+ panel. For the DES-Dovekie panel it changes from 8.18 to 8.54. Adding the Planck PR4 reconstruction separately to the Pantheon+ panel gives 6.07. Adding DES Y1 shear to that result gives 6.49.

## Models and likelihoods

Both models use the same baryon and cold dark matter densities, Hubble parameter, primordial amplitude and tilt, optical depth, and calibration parameters. They use CLASS with one 0.06 eV massive neutrino, the same radiation convention and helium abundance, and Halofit nonlinear matter power. The evolving model adds $w_0$ and $w_a$ with the CLASS PPF treatment of phantom crossing and the restriction $w_0+w_a< 0$ so its density relative to matter vanishes as $a\to0$.

The baseline uses the full Planck primary spectra through PR4 NPIPE CamSpec high-multipole TT, TE and EE plus the public low-multipole temperature and SRoll2 polarization likelihoods. It combines these with DESI DR2 BAO and one supernova compilation. Separate runs use Pantheon+ and DES-Dovekie. The supernova absolute magnitude is marginalized. The common pipeline and input hashes are included in the machine-readable record. [CamSpec PR4](https://arxiv.org/abs/2205.10869) · [SRoll2 polarization](https://arxiv.org/abs/1908.09856) · [DESI DR2](https://arxiv.org/abs/2503.14738) · [Pantheon+](https://arxiv.org/abs/2202.04077) · [DES-Dovekie](https://arxiv.org/abs/2511.07517)

The matched growth test adds the public DES Year 1 galaxy cosmic-shear likelihood in Cobaya. It evaluates the cut tomographic $\xi_+$ and $\xi_-$ vector with the released covariance. Both models use the same shear calibration, redshift calibration and intrinsic-alignment nuisance parameters. The joint likelihood is a product across probes with covariance included within each survey likelihood. A separate sensitivity panel adds the public Planck PR4 lensing reconstruction to the same Pantheon+ baseline. A final panel adds galaxy shear to the primary spectra and reconstruction together. [DES Y1 cosmic shear](https://arxiv.org/abs/1708.01538) · [Planck PR4 lensing](https://arxiv.org/abs/2206.07773)

## Matched fit results

$\Delta\chi^2$ is the flat $\Lambda$CDM score minus the evolving-model score. Positive values favor the evolving model in best fit. The final column uses the same statistic after adding the Gaussian calibration penalties for each model. The tabulated scores come from optimizing the joint likelihood with those calibration constraints.

| Supernova data | Additional lensing | Flat $\Lambda$CDM $\chi^2$ | Evolving $\chi^2$ | $\Delta\chi^2$ with calibration |
|---|---|---:|---:|---:|
| DES-Dovekie | None | 12606.683 | 12598.544 | 8.182 |
| DES-Dovekie | DES Y1 shear | 12836.081 | 12827.541 | 8.545 |
| Pantheon+ | None | 12377.245 | 12372.407 | 4.854 |
| Pantheon+ | DES Y1 shear | 12606.672 | 12601.779 | 4.897 |
| Pantheon+ | Planck PR4 reconstruction | 12387.905 | 12381.860 | 6.065 |
| Pantheon+ | PR4 reconstruction and DES Y1 shear | 12617.239 | 12610.702 | 6.492 |

The galaxy-shear contribution changes the score difference by +0.04 with Pantheon+ and by +0.36 with DES-Dovekie. The separate Planck reconstruction panel changes the same Pantheon+ baseline by +1.21. Adding galaxy shear with that reconstruction already included changes the gap by +0.43. The two supernova compilations are alternative panels, and the lensing panels share the baseline data.

These comparisons measure best-fit preference for a two-parameter extension. A Bayesian model comparison also depends on how much of each model's parameter space fits. Newer probe combinations provide useful context. The KiDS-Legacy extended analysis found that newer cosmic shear and CMB lensing alone favored flat $\Lambda$CDM, while adding other probes yielded a mild preference for CPL in its Bayesian comparison. These data mixtures and statistics differ from the controlled one-probe additions here. [KiDS-Legacy extended analysis, Table 3](https://arxiv.org/html/2512.11041v2)

## Replay and interpretation

The shear likelihood uses 227 measured correlations after the release scale cuts. 12 fits were rerun at a smaller trust radius. The largest shift in their penalized scores was 0.50609. Fresh likelihood evaluations agreed with the saved scores to 0 in total chi-squared. Across all fits the direct supernova covariance differed from the compressed statistic by at most 3.47e-05. The maximum total chi-squared discrepancy in the 4 nested-limit controls was 0.

The nested limit uses identical parameters in both implementations with $w_0=-1$ and $w_a=0$. The exact covariance check compares the compressed supernova evaluation to the original public redshifts, magnitudes and covariance at the fitted points. The scores address a phenomenological expansion and growth model. Establishing a physical explanation still requires a mechanism that independently predicts the strength and evolution of dark energy. The designated future Euclid and DESI products remained frozen.

[Machine-readable fits, likelihood components, and control results](results/current-planck-shear.json)

## Reproduction

Use Cobaya and CLASS in the project's existing Planck profile environment. Install the public Cobaya likelihood data for the listed components. The optional PR4 lensing package is version 1.0.3 at the commit recorded in the results. Use a separate output directory for each fit and each refinement.

    python verification/python/profile_current_dark_energy.py minimize \
      --cosmology lcdm --packages /path/to/cobaya-packages \
      --sn pantheonplus --lensing none --output /path/to/first-pass
    python verification/python/profile_current_dark_energy.py minimize \
      --cosmology lcdm --packages /path/to/cobaya-packages \
      --sn pantheonplus --lensing none --rhoend .008 \
      --start /path/to/first-pass/result.json --output /path/to/refinement
    python verification/python/replay_current_dark_energy.py \
      /path/to/refinement/result.json --packages /path/to/cobaya-packages \
      --raw-sn /path/to/pinned-raw-sn

Repeat for the evolving model and the lensing options shown in the table. Keep the first and refined results under directories named SAMPLE-MODEL-LENSING and SAMPLE-MODEL-LENSING-refine. Save each replay under replay-SAMPLE-MODEL-LENSING.log and the Pantheon+ nested controls under nested-LENSING.log. Run the aggregation command with the same data packages.

    python verification/python/summarize_profiles.py /path/to/profile-results \
      --packages /path/to/cobaya-packages
