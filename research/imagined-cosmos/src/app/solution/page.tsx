import type { Metadata } from "next";
import Link from "next/link";
import ChapterNav from "@/components/ChapterNav";
import ChapterFooterNav from "@/components/ChapterFooterNav";
import WoWaPlane from "@/components/WoWaPlane";
import VacuumRunning from "@/components/VacuumRunning";
import DensityTracking from "@/components/DensityTracking";
import H0Tension from "@/components/H0Tension";
import { bestFit } from "@/lib/physics/optimizer";
import { CONSTRAINTS, FIDUCIAL } from "@/lib/physics/data";
import { LINEARIZED_NU_MAX_ABS } from "@/lib/physics/theory";
import { BlockMath, InlineMath } from "@/components/Math";

export const metadata: Metadata = {
  title: "The Proposed Model — Imagined Cosmos",
  description:
    "An educational running-vacuum background and its compressed-likelihood test against DESI DR1.",
  openGraph: {
    title: "The Proposed Model — Imagined Cosmos",
    description:
      "An educational running-vacuum background and its compressed-likelihood test against DESI DR1.",
    url: "https://imagined-cosmos.example.com/solution",
  },
  twitter: {
    title: "The Proposed Model — Imagined Cosmos",
    description:
      "An educational running-vacuum background and its compressed-likelihood test against DESI DR1.",
  },
};

const REQUIREMENTS = [
  {
    id: "R1",
    title: "Resolve the 10¹²¹ discrepancy",
    description:
      "Explain why the observed vacuum energy density is 10⁻⁴⁷ GeV⁴ rather than the QFT-predicted 10⁷⁴ GeV⁴. This is not a correction — it requires a mechanism that suppresses or reinterprets the quantum vacuum contribution to spacetime curvature.",
    equation:
      "\\rho_{\\text{obs}} \\approx 10^{-47}\\,\\text{GeV}^4 \\quad \\text{vs} \\quad \\rho_{\\text{QFT}} \\approx 10^{74}\\,\\text{GeV}^4",
  },
  {
    id: "R2",
    title: "Explain the coincidence problem",
    description:
      "Dark energy and matter have comparable energy densities today (ΩΛ ≈ 0.685, Ωm ≈ 0.315), despite scaling differently with the expansion. Matter dilutes as a⁻³; a pure cosmological constant does not dilute at all. That they are comparable precisely today requires a dynamical explanation.",
    equation:
      "\\frac{\\rho_\\Lambda}{\\rho_m} \\approx 2.2 \\quad \\text{today} \\quad (a = 1)",
  },
  {
    id: "R3",
    title: "Accommodate DESI 2024 — w ≠ −1",
    description:
      "DESI DR1+CMB reported a 2.5–3.9σ preference for evolving dark energy across supernova combinations; w₀≈−0.73, wₐ≈−1.05 are the DES-SN5YR central values. A viable model must be tested against DESI DR2, which is now released.",
    equation:
      "w(z) = w_0 + w_a \\frac{z}{1+z}, \\quad w_0 \\approx -0.73,\\; w_a \\approx -1.05",
  },
  {
    id: "R4",
    title: "Address the Hubble tension",
    description:
      "H₀ = 67.4 from the CMB versus H₀ = 73.04 from the local distance ladder — a 5σ discrepancy that grows with better data. Any modification to the expansion history must account for this gap without worsening other constraints.",
    equation:
      "\\Delta H_0 = 73.04 - 67.4 = 5.64\\,\\text{km/s/Mpc} \\quad (5\\sigma)",
  },
];

const LINEARIZED_W0_DELTA = LINEARIZED_NU_MAX_ABS * FIDUCIAL.alpha;
const LINEARIZED_WA_DELTA = 3 * LINEARIZED_W0_DELTA;

function chi2LCDM(): number {
  const rho = CONSTRAINTS.rho;
  const pW0 = (-1 - CONSTRAINTS.w0) / CONSTRAINTS.w0_err;
  const pWa = (0 - CONSTRAINTS.wa) / CONSTRAINTS.wa_err;
  return (1 / (1 - rho * rho)) * (pW0 * pW0 - 2 * rho * pW0 * pWa + pWa * pWa);
}

export default function SolutionPage() {
  const best = bestFit(CONSTRAINTS);
  const lcdmChi2 = chi2LCDM();

  return (
    <div className="flex flex-col min-h-screen bg-background text-foreground">
      <ChapterNav current="04" />

      <article className="max-w-4xl mx-auto w-full px-6 py-16">
        {/* Title */}
        <header className="mb-16">
          <p className="text-sm font-mono tracking-widest uppercase text-accent mb-4">
            Chapter 04
          </p>
          <h1 className="text-4xl sm:text-5xl font-bold tracking-tight mb-6">
            Causal Vacuum Correspondence
          </h1>
          <p className="text-lg text-muted leading-relaxed max-w-2xl">
            This chapter explores a horizon-motivated running-vacuum hypothesis. It is a
            pedagogical model, not a demonstrated solution to the cosmological-constant
            problem, and its H² consistency line is disfavoured by the DESI DR1 approximation used here.
          </p>

          <div className="mt-8 rounded-xl border border-amber-700/30 bg-amber-950/10 px-6 py-5">
            <p className="text-xs font-mono tracking-widest uppercase text-amber-400 mb-2">
              Model and Hypothesis
            </p>
            <p className="text-sm text-muted leading-relaxed">
              Causal Vacuum Correspondence is the educational model. Its hypothesis
              is that a horizon-scale description can produce a running vacuum.
              The displayed fit compares one model prediction with DESI DR1
              summary statistics. The repository also contains a separate DR2 analysis.
            </p>
            <Link href="/models#research-terms" className="mt-3 inline-block text-sm text-accent hover:underline">
              Research terminology
            </Link>
          </div>
        </header>

        {/* Four Requirements */}
        <section className="mb-20">
          <h2 className="text-2xl font-bold mb-3">Four Requirements</h2>
          <p className="text-muted mb-10 leading-relaxed">
            The previous three chapters establish what any solution must address.
            These are observational facts, not aspirational targets.
          </p>

          <div className="space-y-6">
            {REQUIREMENTS.map((req) => (
              <div
                key={req.id}
                className="rounded-xl border border-surface-light bg-surface p-6"
              >
                <div className="flex items-start gap-4">
                  <span className="flex-shrink-0 w-9 h-9 rounded-lg bg-accent-dim/30 flex items-center justify-center text-xs font-bold font-mono text-accent">
                    {req.id}
                  </span>
                  <div className="flex-1">
                    <h3 className="font-semibold text-foreground mb-2">{req.title}</h3>
                    <p className="text-sm text-muted leading-relaxed mb-4">
                      {req.description}
                    </p>
                    <div className="rounded-lg bg-background/80 border border-surface-light px-4 py-3">
                      <BlockMath math={req.equation} />
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Key Insight */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold mb-6">The Key Insight</h2>

          <div className="space-y-6 text-muted leading-relaxed">
            <p>
              Einstein found special relativity by questioning absolute simultaneity.
              He found general relativity by questioning absolute space. This
              proposal asks whether a horizon-dependent effective description can
              illuminate part of the cosmological-constant problem:
            </p>
          </div>

          <div className="my-8 rounded-xl border border-emerald-700/40 bg-emerald-950/10 p-7">
            <p className="text-sm font-mono tracking-widest uppercase text-emerald-400 mb-3">
              A Proposed Assumption to Revisit
            </p>
            <p className="text-foreground leading-relaxed font-medium">
              The quantum vacuum is treated as an observer-independent object — its energy
              computed in flat Minkowski space, then inserted into Einstein&apos;s equations.
              But the vacuum is{" "}
              <em>not</em> observer-independent. Hawking radiation and the Unruh effect
              illustrate observer dependence: an accelerating observer sees thermal particles where
              an inertial observer sees none. The vacuum state is defined relative to the
              observer&apos;s causal horizon.
            </p>
          </div>

          <div className="space-y-5 text-muted leading-relaxed">
            <p>
              One proposed reading is that extrapolating a flat-space zero-point
              estimate directly into curved-spacetime gravity misses relevant infrared
              structure. That possibility does not remove the renormalised cosmological
              constant or prove that the QFT contribution is absent.
            </p>
            <p>
              The proposed framing — the{" "}
              <strong className="text-foreground">Causal Vacuum Correspondence (CVC)</strong>
              {" "}— hypothesises that a horizon-scale effective description may contain
              a contribution set by the Hubble rate <InlineMath math="H" />, rather than
              only by a microscopic cutoff. The code tests one background ansatz built
              from that idea; it does not derive the hypothesis from first principles.
            </p>
            <p>
              The historical analogy is motivational only. Nothing in this implementation
              establishes what Einstein intended or selects a unique quantum-gravity completion.
            </p>
          </div>
        </section>

        {/* Mathematical Framework */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold mb-6">The Mathematical Framework</h2>

          <div className="space-y-5 text-muted leading-relaxed mb-8">
            <p>
              The proposal draws motivation from the Cohen–Kaplan–Nelson (CKN) bound,
              which states that an effective quantum field
              theory in a region of size <InlineMath math="L" /> is self-consistent
              only if the total zero-point energy does not exceed the mass of a black
              hole of that size:
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-6">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-3">
              CKN consistency bound
            </p>
            <BlockMath math="\rho_{\text{vac}} \cdot L^3 \leq M_P^2 \cdot L \implies \rho_{\text{vac}} \leq \frac{M_P^2}{L^2}" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              Choosing the infrared scale to be the Hubble horizon,{" "}
              <InlineMath math="L = H^{-1}" />, motivates an upper-bound scaling
              proportional to <InlineMath math="M_P^2H^2" />; the bound alone does not
              derive the observed normalisation or a complete cosmology.
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-6">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-3">
              CKN-motivated UV cutoff
            </p>
            <BlockMath math="k_{\max} \leq \left(16\pi^2\right)^{1/4}\!\left(M_P H\right)^{1/2} \implies \rho_\Lambda^{\rm eff} \sim M_P^2 H^2" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              This construction replaces the naive UV cutoff <InlineMath math="k_{\max} = M_P" /> (giving{" "}
              <InlineMath math="\rho_{\rm vac} \sim M_P^4" />) with the geometric mean{" "}
              <InlineMath math="k_{\max} \sim (M_P H)^{1/2}" />.
              This changes the scaling of the estimate, but it does not by itself solve
              the radiative-stability, normalisation, or boundary-condition problems.
            </p>
          </div>

          <div className="space-y-5 text-muted leading-relaxed mb-8">
            <p>
              Running-vacuum literature motivates even powers of <InlineMath math="H" />
              through covariance and renormalisation-group arguments. This repository
              implements the following late-time ansatz; it does not derive it by
              integrating out a specified particle spectrum:
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-6">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-3">
              Running vacuum density
            </p>
            <BlockMath math="\rho_\Lambda(H) = \rho_{\Lambda_0} + \frac{3\nu}{8\pi}\,M_P^2\!\left(H^2 - H_0^2\right)" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              Here <InlineMath math="\nu" /> is treated as a dimensionless phenomenological
              coefficient. The literature sometimes motivates estimates such as{" "}
              <InlineMath math="\nu \sim -\frac{1}{24\pi}\sum_i n_i M_i^2 / M_P^2" />,
              where <InlineMath math="n_i = +1" /> for bosons and{" "}
              <InlineMath math="-1" /> for fermions. This coefficient is the single
              free parameter in this implementation; the repository does not compute it
              from the Standard Model or any beyond-SM spectrum.
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-2">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-3">
              Effective background ansatz
            </p>
            <BlockMath math="\rho_\Lambda(H) = \rho_{\Lambda0} + \frac{3\nu}{8\pi}M_P^2\left(H^2-H_0^2\right)" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              The ansatz reduces to a constant vacuum density as <InlineMath math="\nu \to 0" />.
              It parameterises the background but does not prove that renormalised QFT vacuum
              contributions are absent or kinematically excluded from gravity.
            </p>
          </div>

          <h3 className="text-lg font-semibold mb-4 mt-8">The 10¹²¹ Discrepancy, Visualised</h3>
          <p className="text-sm text-muted leading-relaxed mb-5">
            The QFT prediction <InlineMath math="\rho_{\rm QFT} \sim M_P^4" /> is
            H-independent — a flat line astronomically above the observed value.
            The CVC value <InlineMath math="\rho_{\rm CVC} \propto M_P^2 H^2" /> starts
            at the observed density today and rises with H into the early universe,
            meeting the QFT prediction only near the Planck scale.
          </p>
          <VacuumRunning />

          <div className="mt-8 rounded-xl border border-surface-light/40 bg-surface/30 p-6">
            <p className="text-xs font-mono text-accent/60 uppercase tracking-wider mb-3">
              The geometric reading (unimodular gravity)
            </p>
            <p className="text-sm text-muted leading-relaxed">
              Unimodular gravity offers a useful analogy. In unimodular
              gravity (det <InlineMath math="g_{\mu\nu} = -1" />), the trace-free
              Einstein equations are blind to constant shifts in{" "}
              <InlineMath math="T_{\mu\nu}" /> — precisely the vacuum energy shift.
              The cosmological constant re-enters as an integration constant of the
              field equations rather than a Lagrangian parameter. This reformulates part
              of the problem but does not derive the CVC dynamics or establish that the
              resulting boundary-condition problem is solved.
            </p>
          </div>
        </section>

        {/* Coincidence Problem */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold mb-6">The Coincidence Problem</h2>

          <div className="space-y-5 text-muted leading-relaxed mb-8">
            <p>
              In <InlineMath math="\Lambda" />CDM, the ratio{" "}
              <InlineMath math="\rho_\Lambda / \rho_m \approx 2.2" /> today is a pure
              accident: matter dilutes as{" "}
              <InlineMath math="a^{-3}" /> while <InlineMath math="\Lambda" /> is
              fixed, so this ratio has been increasing for 13 billion years and happens
              to be order unity right now. No mechanism selects for this — it simply is.
            </p>
            <p>
              In this illustrative background, the running contribution tracks the matter-era
              scaling. During
              matter domination, the Friedmann equation gives{" "}
              <InlineMath math="H^2 \propto \rho_m" />. Since{" "}
              <InlineMath math="\rho_\Lambda(H) \propto H^2" />, the running
              vacuum tracks matter energy density throughout the matter era —
              because both scale with the same{" "}
              <InlineMath math="H^2" />:
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-6">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-3">
              Matter-era scaling in the illustrative background
            </p>
            <BlockMath math="\text{Matter era:}\quad H^2 \propto \rho_m \implies \rho_\Lambda(H) \propto H^2 \propto \rho_m" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              The running term inherits matter-era scaling in this construction. The
              present-day constant term and <InlineMath math="\Omega_{\Lambda0}" /> are
              observational inputs, however, so the calculation does not explain why the
              matter and dark-energy densities cross near today.
            </p>
          </div>

          <div className="space-y-5 text-muted leading-relaxed mb-6">
            <p>
              The plot therefore demonstrates a scaling property, not a solved coincidence
              problem. Establishing an attractor or predicting the crossing epoch would
              require additional dynamics and a derivation of the present-day normalisation.
            </p>
          </div>

          <DensityTracking />
        </section>

        {/* DESI Predictions */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold mb-6">Predictions vs DESI 2024</h2>

          <div className="space-y-5 text-muted leading-relaxed mb-8">
            <p>
              The equation of state <InlineMath math="w_\Lambda(z)" /> follows
              directly from the continuity equation applied to{" "}
              <InlineMath math="\rho_\Lambda(H)" />. After careful expansion around{" "}
              <InlineMath math="a = 1" />, the CPL parameters{" "}
              <InlineMath math="w_0" /> and <InlineMath math="w_a" /> emerge as
              explicit functions of <InlineMath math="\nu" /> and the density parameters:
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-6">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-3">
              CVC CPL parameters
            </p>
            <BlockMath math="w_0 = -1 + \nu\,\frac{\Omega_{m0}}{\Omega_{\Lambda 0}} + \mathcal O(\nu^2), \qquad w_a = +3\nu\,\frac{\Omega_{m0}}{\Omega_{\Lambda 0}} + \mathcal O(\nu^2)" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              Using Planck values <InlineMath math="\Omega_{m0} = 0.315" /> and{" "}
              <InlineMath math="\Omega_{\Lambda 0} = 0.685" />. The UI restricts
              this first-order teaching map to <InlineMath math="|\nu| \leq 0.1" />.
            </p>
          </div>

          <div className="rounded-xl bg-emerald-950/20 border border-emerald-700/40 p-7 mb-6">
            <p className="text-xs font-mono text-emerald-400 uppercase tracking-wider mb-3">
              First-order H² Consistency Relation
            </p>
            <BlockMath math="w_a = +3\left(1 + w_0\right) + \mathcal O(\nu^2)" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              To first order, <InlineMath math="w_0" /> and{" "}
              <InlineMath math="w_a" /> lie on a specific ray through{" "}
              <InlineMath math="(-1,\,0)" /> with slope <InlineMath math="+3" /> — is
              a one-parameter relation over the declared <InlineMath math="|\nu|\leq0.1" />
              teaching range. If DESI DR2 finds the best-fit{" "}
              <InlineMath math="(w_0, w_a)" /> significantly off this line, the H²
              background is disfavoured; a formal exclusion requires the full likelihood.
            </p>
          </div>

          <div className="space-y-4 text-muted leading-relaxed mb-8">
            <p>
              DESI DR1&apos;s central <InlineMath math="w_0 \approx -0.727" /> lies outside
              the credible teaching range of this first-order map, so the repository does
              not extrapolate the linear formula to infer a large <InlineMath math="\nu" />.
              Within <InlineMath math="|\nu|\leq0.1" />, the joint compressed-Gaussian
              minimum remains near ΛCDM at <InlineMath math="\nu \approx 0.045" /> and
              still predicts <InlineMath math="w_a>0" />, opposite to DESI&apos;s central
              <InlineMath math="w_a \approx -1.05" />.
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-8">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-4">
              H²-line relation — DR1-vintage illustration
            </p>
            <div className="grid grid-cols-2 gap-6">
              {[
                {
                  label: "first-order w₀ range",
                  value: `${(-1 - LINEARIZED_W0_DELTA).toFixed(3)} to ${(-1 + LINEARIZED_W0_DELTA).toFixed(3)}`,
                  note: `for |ν|≤${LINEARIZED_NU_MAX_ABS}; not a confidence interval`,
                },
                {
                  label: "first-order wₐ range",
                  value: `${(-LINEARIZED_WA_DELTA).toFixed(3)} to +${LINEARIZED_WA_DELTA.toFixed(3)}`,
                  note: "from wₐ = +3(1+w₀) + O(ν²)",
                },
              ].map((p) => (
                <div key={p.label} className="text-center">
                  <p className="text-xs font-mono text-muted/60 mb-1">{p.label}</p>
                  <p className="text-xl font-bold text-foreground">{p.value}</p>
                  <p className="text-xs text-muted/50 mt-1">{p.note}</p>
                </div>
              ))}
            </div>
            <p className="text-sm text-muted mt-6 leading-relaxed border-t border-surface-light pt-5">
              The first-order test is{" "}
              <InlineMath math="w_a / (1 + w_0) \approx +3" /> within the stated range.
              DESI DR1 already finds{" "}
              <InlineMath math="w_a < 0" /> (a negative ratio). In the illustrative
              Gaussian used here the ray&apos;s minimum has χ² ≈ {best.chi2_desi.toFixed(2)}
              (√χ² = {best.mahalanobis_desi.toFixed(2)} as a Mahalanobis radius), so the
              H²-line is disfavoured. DR2 has been released but remains to be evaluated here.
            </p>
          </div>

          <h3 className="text-lg font-semibold mb-4">The w₀–wₐ Parameter Space</h3>
          <p className="text-sm text-muted leading-relaxed mb-5">
            The first-order H² relation (positive slope) passes far from the illustrative
            reconstructed 2D Gaussian Δχ²=6.17 contour — the DESI summary point has <InlineMath math="w_a \approx -1.05 < 0" />,
            while the ray gives <InlineMath math="w_a > 0" /> for{" "}
            <InlineMath math="w_0 > -1" />. The green dashed line is the
            first-order relation <InlineMath math="w_a \approx +3(1+w_0)" />; the DESI point lies
            off it, disfavouring the H²-line.
          </p>
          <WoWaPlane />
        </section>

        {/* Hubble Tension */}
        <section className="mb-16">
          <h2 className="text-2xl font-bold mb-6">The Hubble Tension</h2>

          <div className="space-y-5 text-muted leading-relaxed mb-8">
            <p>
              The Hubble tension — <InlineMath math="H_0 = 67.4" /> (CMB) versus{" "}
              <InlineMath math="H_0 = 73.04" /> (distance ladder), a 5σ discrepancy
              that has grown with better data — is the hardest constraint to address.
              This repository does not compute a model-dependent H₀ shift.
            </p>

            <p>
              A quantitative claim would require a full early-universe perturbation,
              recombination, and sound-horizon calculation with CLASS or CAMB and a
              joint likelihood. The background-only code deliberately leaves{" "}
              <InlineMath math="\Delta H_0" /> at zero rather than inventing that result.
            </p>
          </div>

          <div className="rounded-xl bg-surface border border-surface-light p-7 mb-6">
            <p className="text-xs font-mono text-accent uppercase tracking-wider mb-3">
              H₀ scope of this implementation
            </p>
            <BlockMath math="\Delta H_0^{\rm model}\;\text{not computed by this background-only solver}" />
            <p className="text-sm text-muted mt-4 leading-relaxed">
              Planck and SH0ES values are shown below only as observational context.
              No percentage reduction of the tension follows from the present code.
            </p>
          </div>

          <div className="rounded-xl border border-surface-light/40 bg-surface/30 p-6 mb-8">
            <p className="text-xs font-mono text-accent/60 uppercase tracking-wider mb-3">
              Honest assessment
            </p>
            <p className="text-sm text-muted leading-relaxed">
              The current calculation neither reduces nor worsens the Hubble tension:
              it does not evaluate it. Any future claim must be established with the
              missing early-universe calculation and full datasets.
            </p>
          </div>

          <h3 className="text-lg font-semibold mb-4">H₀ Measurements — Observational Context</h3>
          <p className="text-sm text-muted leading-relaxed mb-5">
            CMB-derived values (violet) cluster near 67–68; distance-ladder measurements (amber)
            cluster near 73. No CVC prediction is plotted because this solver does not
            calculate a recombination-era H₀ inference.
          </p>
          <H0Tension />
        </section>

        {/* Current Result */}
        <section className="mb-16">
          <div className="rounded-2xl border border-amber-700/40 bg-amber-950/10 p-8">
            <p className="text-xs font-mono tracking-widest uppercase text-amber-400 mb-2">
              Result — DESI DR1 (2024)
            </p>
            <h2 className="text-2xl font-bold mb-6">CVC-1.0 vs DESI DR1 — Disfavoured</h2>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
              <div className="rounded-xl border border-red-700/30 bg-red-950/10 p-5 text-center">
                <p className="text-xs font-mono text-red-400/70 uppercase tracking-wider mb-2">ΛCDM</p>
                <p className="text-3xl font-bold font-mono text-foreground">{lcdmChi2.toFixed(1)}</p>
                <p className="text-xs text-muted mt-1">√χ² Mahalanobis radius = {Math.sqrt(lcdmChi2).toFixed(1)}</p>
              </div>
              <div className="rounded-xl border border-amber-700/40 bg-amber-950/20 p-5 text-center">
                <p className="text-xs font-mono text-amber-400/70 uppercase tracking-wider mb-2">
                  CVC-1.0  (ν = {best.nu.toFixed(3)})
                </p>
                <p className="text-3xl font-bold font-mono text-amber-300">{best.chi2_desi.toFixed(2)}</p>
                <p className="text-xs text-muted mt-1">√χ² Mahalanobis radius = {best.mahalanobis_desi.toFixed(2)}</p>
              </div>
              <div className="rounded-xl border border-surface-light bg-surface p-5 text-center">
                <p className="text-xs font-mono text-accent/70 uppercase tracking-wider mb-2">vs ΛCDM</p>
                <p className="text-3xl font-bold font-mono text-violet-300">
                  Δχ² = {(lcdmChi2 - best.chi2_desi).toFixed(1)}
                </p>
                <p className="text-xs text-muted mt-1">ΔAIC = {(lcdmChi2 - best.chi2_desi - 2).toFixed(1)} (negative ⇒ ΛCDM preferred)</p>
              </div>
            </div>

            <p className="text-sm text-muted leading-relaxed">
              At best-fit ν* = {best.nu.toFixed(3)} ± {best.nu_err.toFixed(3)}
              (conditional Δχ²=1 width in the reconstructed Gaussian), CVC-1.0&apos;s
              predicted (w₀, wₐ) = ({best.w0.toFixed(3)}, {best.wa.toFixed(3)}) has
              χ² ≈ {best.chi2_desi.toFixed(1)} and √χ² = {best.mahalanobis_desi.toFixed(2)}
              as a Mahalanobis radius in the illustrative compressed Gaussian: the H²-line
              model is disfavoured by DESI, not a fit. The first-order H² ray wₐ ≈ +3(1+w₀) has positive
              slope and passes far from DESI&apos;s ellipse — DESI prefers wₐ ≈ −1.05 &lt; 0,
              whereas the in-domain ray gives wₐ &gt; 0 for ν &gt; 0. The linearised map is
              not extrapolated to DESI&apos;s central w₀. This is not a standalone Gaussian Nσ
              statement; DESI DR2 remains to be incorporated.
            </p>
          </div>
        </section>

        {/* Summary */}
        <section className="mb-16 rounded-2xl border border-emerald-700/30 bg-emerald-950/10 p-8">
          <h2 className="text-2xl font-bold mb-6">The Hypothesis in Four Lines</h2>
          <div className="space-y-4">
            {[
              {
                n: "1",
                text: "Choosing the Hubble horizon as the CKN infrared scale motivates an M_P²H² upper-bound scaling; it does not derive the observed vacuum density.",
              },
              {
                n: "2",
                text: "The ansatz ρΛ(H) = ρΛ0 + 3νM_P²(H²−H₀²)/8π has a running term with matter-era scaling; the present-day normalisation is still an input, so the coincidence is not explained here.",
              },
              {
                n: "3",
                text: "To first order for |ν|≤0.1, the CPL map satisfies w_a ≈ +3(1 + w₀); the resulting H² line is disfavoured by the illustrative DR1 Gaussian and remains to be tested with the full DR2 likelihood.",
              },
              {
                n: "4",
                text: "The horizon-thermodynamic interpretation is the physical hypothesis. The running-vacuum equations specify the model used to explore it.",
              },
            ].map((item) => (
              <div key={item.n} className="flex gap-4 text-sm leading-relaxed">
                <span className="flex-shrink-0 w-6 h-6 rounded-full bg-emerald-900/40 flex items-center justify-center text-xs font-mono text-emerald-400">
                  {item.n}
                </span>
                <p className="text-muted">{item.text}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Solver CTA */}
        <section className="mb-10">
          <div className="rounded-2xl border border-emerald-700/30 bg-emerald-950/10 p-8 flex flex-col sm:flex-row items-start sm:items-center gap-6">
            <div className="flex-1">
              <p className="text-xs font-mono tracking-widest uppercase text-emerald-400 mb-2">
                Live Iteration
              </p>
              <h3 className="text-xl font-bold mb-2">Run the Closed-Loop Solver</h3>
              <p className="text-sm text-muted leading-relaxed">
                Watch damped Newton steps find the illustrative best-fit ν against DESI DR1.
                The solver reports teaching thresholds, not a publication-grade model verdict.
                If CVC-1.0 needs revision, the UI offers a conditional CVC-2.0 teaching control.
              </p>
            </div>
            <Link
              href="/solve"
              className="flex-shrink-0 inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-emerald-900/30 border border-emerald-700/40 text-emerald-300 font-mono text-sm hover:bg-emerald-900/50 transition-colors whitespace-nowrap"
            >
              ⟳ Run Solver →
            </Link>
          </div>
        </section>

        {/* Papers */}
        <section className="mb-16">
          <div className="rounded-2xl border border-surface-light bg-surface p-8">
            <h3 className="text-xl font-bold mb-3">Supporting Literature</h3>
            <p className="text-muted text-sm leading-relaxed mb-5">
              Cohen, Kaplan &amp; Nelson (1999) — the CKN bound.
              Solà Peracaula (2022, 2024) — Running Vacuum Model in light of DESI.
              Gibbons &amp; Hawking (1977) — cosmological horizon thermodynamics.
              Weinberg (1989) — why fine-tuning fails.
            </p>
            <div className="flex gap-4 flex-wrap">
              <Link
                href="/papers"
                className="inline-flex items-center gap-2 text-sm font-mono text-accent hover:text-violet-300 transition-colors"
              >
                Read the bibliography →
              </Link>
              <Link
                href="/models"
                className="inline-flex items-center gap-2 text-sm font-mono text-muted hover:text-foreground transition-colors"
              >
                Why other solutions fail →
              </Link>
            </div>
          </div>
        </section>
      </article>

      <ChapterFooterNav current="04" />

      <footer className="px-6 py-8 border-t border-surface-light text-center text-sm text-muted mt-auto">
        <p>
          Imagined Cosmos — an{" "}
          <a href="https://github.com/ImaginedCosmos/imagined-cosmos" className="text-accent hover:underline">
            open-source reproduction
          </a>{" "}
          project
        </p>
      </footer>
    </div>
  );
}
