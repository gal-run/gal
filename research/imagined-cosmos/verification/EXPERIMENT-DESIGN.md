# Choosing experiments that distinguish dark-energy models

A useful experiment can give different outcomes under competing explanations. We ask two questions with different physical inputs. Which feasible distance or growth measurement best separates two specified expansion histories? Which microscopic response distinguishes couplings that give identical two-point fluctuations? Both questions admit a numerical answer within a stated model and noise convention. The absolute cosmological constant still requires a physically normalized six-point interaction. [Cosmological survey design](https://doi.org/10.1103/PhysRevD.71.083517) · [Bayesian model-selection forecasts](https://academic.oup.com/mnras/article/378/3/819/1051543) · [Six-point matching](GFT-SEXTIC-MATCHING.md)

## Predict before measuring

For each candidate, specify a probability distribution for an observable, its independently fixed inputs and the conditions that would count against it. Keep a hypothesis with a free physical prediction on the list and record the missing input. A model with no probability law for that observable cannot receive a numerical forecast score. Freeze the observable, comparison, assumptions and decision rule before opening a reserved dataset. After the measurement, check whether all candidates fail on absolute goodness of fit, revisit calibration uncertainties, and seek an independent reproduction. A precise measurement can reject every model under consideration.

The first implementation reads existing CAMB predictions for constant dark energy and a canonical scalar with the octic background. Five public distance calibrations define five distinct scenarios. Each uses the published luminous red galaxy (LRG) and quasar (QSO) survey covariance matrices as noise templates for a hypothetical independent repeat. The program uses marginal covariance blocks for distances or growth and the complete within-sample covariance for their joint measurement. It takes no measured growth central value or observed goodness of fit as an input to its utility. It keeps the two samples separate because the calculation has no joint cross-sample covariance. These fixed model forecasts condition on fitted parameters. Parameter distributions, survey costs and a new observational likelihood would be needed to optimize an actual observing program. [eBOSS consensus cosmology](https://doi.org/10.1103/PhysRevD.103.083533) · [Public predictions and covariances](results/gft-stabilized-growth.json)

The separation of two Gaussian predictions with means $\mu_0,\mu_1$ and a common covariance $C$ is
$$
d^2=(\mu_1-\mu_0)^\mathsf{T} C^{-1}(\mu_1-\mu_0).
$$
The expected information gain is the mutual information between the chosen model label and a future outcome, in bits. The algorithm integrates the logarithm of the posterior-to-prior probability ratio over outcomes drawn under each model and averages over model priors. Equal prior odds give one bit of initial uncertainty and probability $\Phi(d/2)$ of classifying the two fixed models correctly in a fresh draw. This probability measures prospective discrimination. It gives neither model a posterior probability on the real sky.

## Where an observation buys information

With equal costs and equal model priors, the joint luminous red galaxy measurement ranks first in each of the five scenarios among the six tested designs. In the recalibrated DES scenario the output is

| Design | Separation $d$ | Expected bits | Correct choice |
|---|---:|---:|---:|
| LRG distances | 0.350 | 0.0218 | 57.0% |
| LRG growth | 0.404 | 0.0288 | 58.0% |
| LRG joint | 0.646 | 0.0716 | 62.7% |
| QSO distances | 0.079 | 0.0011 | 51.6% |
| QSO growth | 0.157 | 0.0044 | 53.1% |
| QSO joint | 0.220 | 0.0087 | 54.4% |

The incremental growth information after the LRG distances is 0.0498 bits. It uses the full cross-covariance. Across calibrations the LRG joint utility spans 0.0021–0.1803 bits. In the recalibrated DES example even this design selects the correct fixed forecast in only 62.7% of draws. Uniform standard errors would have to reach 0.252 times the published errors to reach 90%, under the same correlations and exact fixed predictions. Relative costs can change the choice. In this example a joint experiment costing over 2.48 times the growth-only experiment loses to growth alone per unit cost when other assumptions are held fixed. Identical forecasts give zero information at every noise level. [Experiment-design replay](results/experiment-design.json) · [Program](python/experiment_design.py)

## Which theory calculation comes first

We independently applied the same decision principle to six distinct homogeneous parameter points from the paper's microscopic controls. All six have identical two-point responses. Adding the mixed three-point response separates four classes and leaves a factor of 189 between the extreme couplings within the unresolved class. Adding the four-point response to the two-point data separates all six in this exact, noiseless set. Its information is $\log_2 6$ bits with equal weight per parameter point. No physical observing cost or measurement noise was assigned to these microscopic responses. This finite example supplies no new value of the cosmological constant. The theoretical priority is to derive an independently normalized physical six-point response and test its stability when the cutoff is removed. A separate observable prediction can advance even while that scale is open. [Exact controls](GFT-QUINTIC-RESPONSE.md) · [Published interaction model](https://doi.org/10.1103/PhysRevD.111.026014)

## Three-dimensional replay of Figure 1

The two expanding solutions share an initial Hubble rate, scale and arrangement of comoving tracers. Figure 1 fixes the illustrative normalized curvature terms at 0.20 and 0.40. We integrate $\mathrm{d}\ln a/\mathrm{d}(H_i t)=H/H_i$ from the same initial slice and draw each tracer at its physical position $a(t)\mathbf{x}$. At two initial Hubble times the tracer separations reach 2.839 and 3.861 times their initial values. The instantaneous Hubble rates are 0.449 and 0.633 times the initial rate. An independent proper-time quadrature checks the evolution. The same camera, time, seeded comoving coordinates and spatial ruler are used in both views.

These are homogeneous solutions in model units. The dots are tracers of the expansion. Galaxy formation and an observational galaxy distribution would require different physical inputs. Three.js draws 65,536 tracers per WebGL2 view or 1,536 per view in the software projection. Both rendering paths consume exactly the same numerical trajectory. The browser demo embeds its engine and needs no network once it is saved. Interactive 3D simulation (`public/condensate-expansion-3d.html`; `scripts/fetch_data.py films`) · [Paper equation and figure](../whitepaper/figures/neutral_sextic_matching.py) · [Trajectory generator](python/condensate_expansion_3d.py)


### Cinematic flight and stereo sonification

Open Across the cosmic web (`public/cosmic-flight.html`; `scripts/fetch_data.py films`) to follow the 32-second flight. The reference and doubled interactions reuse the Figure 1 proper-time trajectories, camera and initial coordinates. The first camera target is a stylized spiral. The surrounding matter tracers come from a separate, periodic, seeded first-order [Zel’dovich displacement field](https://www.giss.nasa.gov/staff/mway/cluster/zeldovich.pdf). Its arbitrary normalization illustrates large-scale geometry. It is held fixed in comoving space across both backgrounds. Tracers A and B illustrate the physical separation ratio. The rendering makes no prediction of galaxies, nonlinear growth or the observed spatial distribution.

The stereo tones are a sonification. At a shared proper time each channel’s fundamental is 110 Hz times its physical separation ratio. Left is the reference interaction and right is the doubled interaction. Each doubling raises its fundamental by one octave. Volume, pause, seek and mute operate locally in the browser. The frequency scale and camera duration are presentation choices.

The flight page links a captured H.264 movie with stereo AAC and a ZIP containing the same scientific coordinates as VTK PolyData and Stanford PLY. Regenerate the point files with `python verification/python/flight_field.py OUTPUT_DIR`. The browser master comes from `python verification/tests/record_flight.py public/cosmic-flight.html OUTPUT_DIR` in the Playwright environment, then `python verification/tests/encode_flight.py OUTPUT_DIR` with imageio-ffmpeg. The display field is quantized to signed 16-bit coordinates for transport. The independent background calculation uses CPU double precision.

The [survey study](SURVEY-PREDICTION.md) integrates the acoustic calibration and model-parameter distributions in a retrospective distance test and a prospective growth forecast. The cinematic edition opens with the founder’s words and identifies its model, observed and forecast quantities on screen.
