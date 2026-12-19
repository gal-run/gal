#let ink = rgb("#1d252d")
#let navy = rgb("#183950")
#let muted = rgb("#53606b")
#let rules = rgb("#a8b3bd")
#let short-title = "Finite six-point matching in group field theory"

#set document(
  title: "Finite six-point matching and the cosmological constant in group field theory",
  author: "Imagined Cosmos Research Project",
)
#set text(font: "Libertinus Serif", lang: "en", size: 10.3pt, fill: ink)
#set par(justify: true, leading: 0.56em, spacing: 0.86em)
#set columns(gutter: 18pt)
#set page(
  paper: "a4",
  margin: (left: 0.73in, right: 0.73in, top: 0.64in, bottom: 0.65in),
  columns: 2,
  numbering: "1",
  number-align: bottom + center,
  header: context {
    if counter(page).get().first() > 1 {
      set text(font: "DejaVu Sans", size: 7.7pt, fill: muted)
      short-title
      h(1fr)
      "Imagined Cosmos"
    }
  },
)

#show link: set text(fill: navy)
#show raw: set text(font: "DejaVu Sans Mono", size: 0.83em)
#set heading(numbering: "I.")
#show heading.where(level: 1): set block(above: 1.36em, below: 0.72em)
#show heading.where(level: 1): set text(size: 11.15pt, weight: "bold", fill: navy)
#show heading.where(level: 2): set text(size: 10.4pt, weight: "bold", fill: navy)
#set math.equation(numbering: "(1)")
#set figure(gap: 8pt)
#show figure.caption: set text(size: 9.4pt)
#set table(stroke: (x, y) => (bottom: if y == 0 { 0.55pt + rules } else { none }), inset: (x: 4pt, y: 5pt))
#show table.cell.where(y: 0): set text(weight: "bold")
#show figure.where(kind: table): set figure.caption(position: top)

#place(
  top + center,
  scope: "parent",
  float: true,
  clearance: 18pt,
)[
  #block(width: 100%)[
    #align(center)[
      #text(font: "DejaVu Sans", fill: muted, size: 8pt, tracking: 0.9pt)[IMAGINED COSMOS RESEARCH PROJECT]
      #v(10pt)
      #text(size: 24pt, weight: "bold", fill: navy, hyphenate: false)[
        Finite six-point matching and the#linebreak()
        cosmological constant in group field theory
      ]
      #v(7pt)
      #text(size: 13pt, style: "italic")[The Neutral Sextic Condensate Model]
      #v(6pt)
      #text(size: 9.3pt, fill: muted)[Research manuscript · 27 November 2026]
    ]
    #v(13pt)
    #line(length: 100%, stroke: 0.55pt + rules)
    #v(9pt)
    #block(inset: (left: 11pt, right: 11pt))[
      #set text(size: 10.5pt)
      #set par(leading: 0.53em)
      *Abstract.*
      #include "abstract.typ"
    ]
    #v(8pt)
    #line(length: 100%, stroke: 0.55pt + rules)
  ]
]

#include "article.typ"

#set page(
  columns: 1,
  header: context {
    set text(font: "DejaVu Sans", size: 7.7pt, fill: muted)
    "Imagined Cosmos"
    h(1fr)
    "Supporting studies"
  },
)
#set text(size: 10.7pt)
#set par(leading: 0.62em, spacing: 0.9em)
#set heading(numbering: none)
#set math.equation(numbering: none)
#show heading.where(level: 1): set text(size: 20pt, weight: "bold", fill: navy)
#show heading.where(level: 2): set text(size: 13.4pt, weight: "bold", fill: navy)
= Supporting studies <archived-studies>

The following chapters preserve the previously circulated drafts, reproduction notes, and preregistration.

#include "archive-index.typ"
#line(length: 100%, stroke: 0.55pt + rules)
#v(5pt)
#show <what-does-one-proton-fix>: it => { pagebreak(weak: true); it }
#show <can-cold-matter-reverse-the-sign>: it => { pagebreak(weak: true); it }
#show <how-many-universes-have-the-same-bounce>: it => { pagebreak(weak: true); it }
#show <two-exact-rivals-and-an-infinite-family>: it => { pagebreak(weak: true); it }
#show <what-can-a-freely-propagating-wave-tell-us>: it => { pagebreak(weak: true); it }
#show <which-clock-measures-the-expansion>: it => { pagebreak(weak: true); it }
#show <can-a-particle-clock-determine-whether-we-accelerate-today>: it => { pagebreak(weak: true); it }
#show <what-short-distance-changes-can-a-supernova-survey-resolve>: it => { pagebreak(weak: true); it }
#show <can-every-region-change-acceleration-at-the-same-time>: it => { pagebreak(weak: true); it }
#show <what-can-the-observer-receive>: it => { pagebreak(weak: true); it }
#show <what-can-the-octic-pressure-law-support>: it => { pagebreak(weak: true); it }
#show <where-can-the-two-sound-speeds-be-measured>: it => { pagebreak(weak: true); it }
#show <can-the-same-microscopic-motion-give-opposite-cosmic-tides>: it => { pagebreak(weak: true); it }
#show <which-wave-follows-the-physical-light-cone>: it => { pagebreak(weak: true); it }
#show <can-quantum-geometry-supply-the-missing-vacuum-scale>: it => { pagebreak(weak: true); it }
#show <what-do-the-supernovae-decide>: it => { pagebreak(weak: true); it }
#show <can-a-field-inside-spacetime-detect-its-global-shape>: it => { pagebreak(weak: true); it }
#show <which-part-of-gravity-grows-near-a-horizon>: it => { pagebreak(weak: true); it }
#show <does-a-quantum-vacuum-effect-grow-near-the-hole>: it => { pagebreak(weak: true); it }
#show <can-curvature-absorb-a-change-in-vacuum-energy>: it => { pagebreak(weak: true); it }
#show <what-does-a-clock-between-two-horizons-measure>: it => { pagebreak(weak: true); it }
#show <does-a-curvature-triggered-field-produce-stable-acceleration>: it => { pagebreak(weak: true); it }
#show <which-black-hole-measurements-could-change-the-argument>: it => { pagebreak(weak: true); it }
#show <can-a-laboratory-length-predict-cosmic-acceleration>: it => { pagebreak(weak: true); it }
#show <can-the-future-light-boundary-select-an-acceleration>: it => { pagebreak(weak: true); it }
#show <can-an-oscillation-measurement-set-the-radius-of-space>: it => { pagebreak(weak: true); it }
#show <what-survives-two-unknown-vacuum-energies>: it => { pagebreak(weak: true); it }
#show <what-does-a-falling-observer-see-after-the-vacuum-changes>: it => { pagebreak(weak: true); it }
#show <can-a-horizon-absorb-a-constant-vacuum-energy>: it => { pagebreak(weak: true); it }
#show <how-many-baryons-can-this-universe-hold>: it => { pagebreak(weak: true); it }
#show <what-the-future-boundary-requires>: it => { pagebreak(weak: true); it }
#show <could-primordial-waves-supply-the-missing-clock>: it => { pagebreak(weak: true); it }
#show <what-survives-a-change-in-vacuum-energy>: it => { pagebreak(weak: true); it }
#show <can-topology-choose-the-acceleration>: it => { pagebreak(weak: true); it }
#show <what-does-a-quantized-vacuum-remember>: it => { pagebreak(weak: true); it }
#show <how-the-sky-distinguishes-two-equal-scalar-curvatures>: it => { pagebreak(weak: true); it }
#show <how-many-different-universes-does-a-flux-count-describe>: it => { pagebreak(weak: true); it }
#show <how-finely-can-the-published-flux-boxes-resolve-energy>: it => { pagebreak(weak: true); it }
#show <a-width-that-particle-physics-can-supply>: it => { pagebreak(weak: true); it }
#show <when-does-a-membrane-transition-change-the-answer>: it => { pagebreak(weak: true); it }
#show <where-are-we-between-the-quantum-and-cosmic-scales>: it => { pagebreak(weak: true); it }
#show <how-many-branches-can-a-freely-falling-observer-distinguish>: it => { pagebreak(weak: true); it }
#show <can-particle-measurements-set-a-cosmic-energy-difference>: it => { pagebreak(weak: true); it }
#show <what-would-keep-the-field-at-the-top-today>: it => { pagebreak(weak: true); it }
#show <when-does-a-small-qcd-correction-become-cosmologically-large>: it => { pagebreak(weak: true); it }
#show <what-happens-when-the-strange-quark-can-move>: it => { pagebreak(weak: true); it }
#show <can-spacetime-remove-the-constant-and-still-accelerate>: it => { pagebreak(weak: true); it }
#show <how-far-back-can-an-exactly-repeating-universe-see>: it => { pagebreak(weak: true); it }
#show <how-hot-could-a-smooth-cosmic-bounce-have-been>: it => { pagebreak(weak: true); it }
#show <can-a-static-beginning-choose-the-vacuum-energy>: it => { pagebreak(weak: true); it }
#show <does-the-entropy-of-a-cosmic-horizon-set-an-absolute-scale>: it => { pagebreak(weak: true); it }
#show <what-does-the-exact-photon-spectrum-allow>: it => { pagebreak(weak: true); it }
#show <what-if-we-measure-the-entropy-inside-the-region-itself>: it => { pagebreak(weak: true); it }
#show <can-a-massive-quantum-field-select-the-cosmic-acceleration>: it => { pagebreak(weak: true); it }
#show <can-a-quantum-field-hold-the-curvature-nearly-fixed>: it => { pagebreak(weak: true); it }
#show <can-a-prepared-field-absorb-vacuum-energy-stably>: it => { pagebreak(weak: true); it }
#show <does-the-quantum-vacuum-survive-a-change-in-curvature>: it => { pagebreak(weak: true); it }
#show <how-quickly-can-the-vacuum-respond>: it => { pagebreak(weak: true); it }
#show <can-a-curvature-term-remove-the-instability>: it => { pagebreak(weak: true); it }
#show <can-the-flat-and-accelerating-vacua-both-be-stable>: it => { pagebreak(weak: true); it }
#show <can-the-accelerating-vacuum-itself-be-healthy>: it => { pagebreak(weak: true); it }
#show <what-does-a-gravitational-wave-measure-in-this-state>: it => { pagebreak(weak: true); it }
#show <where-must-a-curvature-disturbance-appear>: it => { pagebreak(weak: true); it }
#show <can-a-finite-gravity-experiment-measure-vacuum-screening>: it => { pagebreak(weak: true); it }
#show <which-curvature-should-the-experiment-measure>: it => { pagebreak(weak: true); it }
#show <how-far-can-a-light-signal-ever-travel>: it => { pagebreak(weak: true); it }
#show <can-a-finite-experiment-test-vacuum-screening>: it => { pagebreak(weak: true); it }
#show <which-galaxy-apertures-preserve-the-curvature-bound>: it => { pagebreak(weak: true); it }
#show <what-do-140-stellar-measurements-distinguish>: it => { pagebreak(weak: true); it }
#show <how-much-matter-can-hide-outside-the-measured-region>: it => { pagebreak(weak: true); it }
#show <does-diluting-matter-respond-like-a-vacuum>: it => { pagebreak(weak: true); it }
#show <can-relic-neutrinos-supply-the-energy-of-acceleration>: it => { pagebreak(weak: true); it }
#show <can-a-stable-neutrino-background-develop-negative-pressure>: it => { pagebreak(weak: true); it }
#show <which-mass-changes-preserve-collisionless-stability>: it => { pagebreak(weak: true); it }
#show <can-growing-structure-hide-from-a-positive-sound-speed>: it => { pagebreak(weak: true); it }
#show <what-scale-does-the-logarithmic-model-predict>: it => { pagebreak(weak: true); it }
#show <what-do-independent-supernova-distances-require>: it => { pagebreak(weak: true); it }
#show <could-hidden-low-momentum-neutrinos-evade-the-bound>: it => { pagebreak(weak: true); it }
#show <does-a-neutrino-phase-fix-the-energy-of-the-vacuum>: it => { pagebreak(weak: true); it }
#show <how-much-survives-the-oscillation-uncertainties>: it => { pagebreak(weak: true); it }
#show <which-mass-experiment-can-reject-the-match>: it => { pagebreak(weak: true); it }
#show <what-drift-must-two-oscillation-clocks-share>: it => { pagebreak(weak: true); it }
#show <can-three-epochs-reveal-the-quantum-contribution>: it => { pagebreak(weak: true); it }
#show <what-changes-when-a-neutrino-becomes-massless>: it => { pagebreak(weak: true); it }
#show <can-a-periodic-fermion-mass-realize-the-circle>: it => { pagebreak(weak: true); it }
#show <how-long-can-the-accelerating-state-last>: it => { pagebreak(weak: true); it }
#show <what-do-laboratory-masses-determine-about-vacuum-energy>: it => { pagebreak(weak: true); it }
#show <which-flavour-measurements-constrain-the-energy>: it => { pagebreak(weak: true); it }
#show <can-a-single-moving-mass-entry-remove-the-ambiguity>: it => { pagebreak(weak: true); it }
#show <which-new-measurement-would-determine-the-orientation>: it => { pagebreak(weak: true); it }
#show <does-xenon-already-disfavor-the-electron-mass-benchmark>: it => { pagebreak(weak: true); it }
#show <is-any-part-of-the-quantum-potential-protected>: it => { pagebreak(weak: true); it }
#show <can-the-topology-of-a-quantum-vacuum-select-its-energy>: it => { pagebreak(weak: true); it }
#show <what-physical-law-could-turn-the-bound-into-a-prediction>: it => { pagebreak(weak: true); it }
#show <does-the-negative-compact-vacuum-survive-a-moving-neutrino-phase>: it => { pagebreak(weak: true); it }
#show <can-the-compact-vacuum-decay>: it => { pagebreak(weak: true); it }
#show <what-changes-when-electrons-resolve-the-circle>: it => { pagebreak(weak: true); it }
#show <how-precisely-is-the-threshold-known>: it => { pagebreak(weak: true); it }
#show <does-a-regular-gravitational-trajectory-connect-the-basins>: it => { pagebreak(weak: true); it }
#show <what-happens-to-fluctuations-in-the-wall>: it => { pagebreak(weak: true); it }
#show <does-matching-the-solution-select-the-cosmic-acceleration>: it => { pagebreak(weak: true); it }
#show <can-a-pion-test-the-same-neutrino-spectrum>: it => { pagebreak(weak: true); it }
#show <does-a-second-light-cone-fix-the-vacuum-energy>: it => { pagebreak(weak: true); it }
#show <how-many-densities-pass-the-linear-test>: it => { pagebreak(weak: true); it }
#show <what-survives-at-finite-amplitude>: it => { pagebreak(weak: true); it }
#show <what-happens-if-the-neutrino-mass-is-allowed-to-move>: it => { pagebreak(weak: true); it }
#show <can-the-fifth-mode-follow-from-a-scaling-law>: it => { pagebreak(weak: true); it }
#show <can-a-gravitational-contour-choose-the-residual-density>: it => { pagebreak(weak: true); it }
#show <could-borexino-have-seen-these-neutrinos>: it => { pagebreak(weak: true); it }
#show <can-measured-particles-select-a-smooth-compact-universe>: it => { pagebreak(weak: true); it }
#show <why-every-odd-resonance-fails-in-the-free-spectrum>: it => { pagebreak(weak: true); it }
#show <which-particle-scales-are-independent-inputs>: it => { pagebreak(weak: true); it }
#show <can-an-unknown-absolute-neutrino-mass-rescue-the-frequency>: it => { pagebreak(weak: true); it }
#show <what-do-independent-late-universe-data-say>: it => { pagebreak(weak: true); it }
#show <can-measured-weak-interactions-supply-the-missing-scale>: it => { pagebreak(weak: true); it }
#show <what-can-smoothness-determine-by-itself>: it => { pagebreak(weak: true); it }
#show <can-a-stable-vacuum-hide-a-change-in-its-energy>: it => { pagebreak(weak: true); it }
#show <what-does-a-pair-of-falling-masses-measure>: it => { pagebreak(weak: true); it }
#show <how-much-does-the-answer-depend-on-the-law-of-gravity>: it => { pagebreak(weak: true); it }
#show <can-an-exactly-screened-universe-be-unstable>: it => { pagebreak(weak: true); it }
#show <do-physical-particles-leave-an-even-resonance>: it => { pagebreak(weak: true); it }
#show <what-changes-at-finite-amplitude>: it => { pagebreak(weak: true); it }
#show <what-can-an-independently-measured-radius-settle>: it => { pagebreak(weak: true); it }
#show <which-measurement-would-change-the-conclusion>: it => { pagebreak(weak: true); it }
#show <how-much-vacuum-energy-can-a-rolling-clock-hide>: it => { pagebreak(weak: true); it }
#show <what-happens-when-vacuum-energy-becomes-radiation>: it => { pagebreak(weak: true); it }
#show <is-there-a-sharp-limit-for-every-kinetic-function>: it => { pagebreak(weak: true); it }
#show <does-the-screened-branch-describe-the-measured-universe>: it => { pagebreak(weak: true); it }
#show <can-a-rolling-vacuum-impersonate-matter>: it => { pagebreak(weak: true); it }
#show <what-does-the-rolling-field-actually-absorb>: it => { pagebreak(weak: true); it }
#show <can-galaxy-velocities-separate-the-two-skies>: it => { pagebreak(weak: true); it }
#show <could-an-ordinary-quantum-medium-set-the-acceleration>: it => { pagebreak(weak: true); it }
#show <where-do-the-two-distance-histories-part-company>: it => { pagebreak(weak: true); it }
#show <what-happened-to-the-microwave-photons-on-their-way-here>: it => { pagebreak(weak: true); it }
#show <what-is-the-price-of-making-the-field-behave-like-cold-matter>: it => { pagebreak(weak: true); it }
#show <can-a-second-rolling-clock-supply-the-missing-scale>: it => { pagebreak(weak: true); it }
#show <which-clock-did-the-primordial-universe-start>: it => { pagebreak(weak: true); it }
#show <when-do-the-quasars-disagree>: it => { pagebreak(weak: true); it }
#show <how-much-of-the-signal-survives-a-change-of-state>: it => { pagebreak(weak: true); it }
#show <what-would-two-falling-observers-measure>: it => { pagebreak(weak: true); it }
#show <how-much-can-the-initial-sky-conceal>: it => { pagebreak(weak: true); it }
#show <what-survives-the-galaxy-windows>: it => { pagebreak(weak: true); it }
#show <which-sky-survives-an-independent-lensing-check>: it => { pagebreak(weak: true); it }
#show <can-the-known-quantum-trace-select-the-curvature>: it => { pagebreak(weak: true); it }
#show <can-the-rolling-field-follow-matter-into-a-galaxy>: it => { pagebreak(weak: true); it }
#show <where-does-the-linear-clock-fail>: it => { pagebreak(weak: true); it }
#show <what-must-leave-a-region-at-turnaround>: it => { pagebreak(weak: true); it }
#show <which-scale-does-the-field-predict>: it => { pagebreak(weak: true); it }
#show <can-a-self-tuning-clock-propagate-in-a-curved-universe>: it => { pagebreak(weak: true); it }
#show <a-gradient-test-that-survives-a-change-of-shape>: it => { pagebreak(weak: true); it }
#show <an-expanding-counterexample-on-the-original-branch>: it => { pagebreak(weak: true); it }
#show <what-grows-at-a-finite-wavelength>: it => { pagebreak(weak: true); it }
#show <matter-and-charge-through-a-spherical-turnaround>: it => { pagebreak(weak: true); it }
#show <can-a-rolling-clock-live-inside-a-bound-structure>: it => { pagebreak(weak: true); it }
#show <when-the-first-wave-stops-propagating>: it => { pagebreak(weak: true); it }
#show <how-unusual-is-the-prescribed-spatial-pattern>: it => { pagebreak(weak: true); it }
#show <what-a-material-turnaround-demands>: it => { pagebreak(weak: true); it }
#show <can-gravity-reveal-the-scalar-rest-frame>: it => { pagebreak(weak: true); it }
#show <a-photon-through-the-regular-sphere>: it => { pagebreak(weak: true); it }
#show <how-far-can-a-signal-sent-today-travel>: it => { pagebreak(weak: true); it }
#show <can-an-accelerating-universe-hide-its-future>: it => { pagebreak(weak: true); it }
#show <can-the-horizon-set-its-own-energy-scale>: it => { pagebreak(weak: true); it }
#show <a-galaxy-withheld-from-its-own-prediction>: it => { pagebreak(weak: true); it }
#show <how-much-does-the-environment-change-the-result>: it => { pagebreak(weak: true); it }
#show <which-free-fall-measurement-cancels-the-unknown-mass>: it => { pagebreak(weak: true); it }
#show <what-can-a-local-curvature-action-predict>: it => { pagebreak(weak: true); it }
#show <can-a-local-action-give-the-cosmic-horizon-its-scale>: it => { pagebreak(weak: true); it }
#show <two-skies-with-the-same-early-abundances>: it => { pagebreak(weak: true); it }
#show <what-the-supernovae-can-distinguish>: it => { pagebreak(weak: true); it }
#show <why-the-suppressed-branch-oscillates>: it => { pagebreak(weak: true); it }
#show <a-material-symmetry-that-removes-tensor-shear>: it => { pagebreak(weak: true); it }
#show <what-a-fourteen-centimetre-wavelength-would-measure>: it => { pagebreak(weak: true); it }
#show <can-a-rapidly-oscillating-horizon-hide-a-constant-vacuum-energy>: it => { pagebreak(weak: true); it }
#show <can-the-first-excursion-of-a-cosmic-horizon-evade-the-distance-test>: it => { pagebreak(weak: true); it }
#show <can-a-cosmic-horizon-hide-an-additive-vacuum-shift>: it => { pagebreak(weak: true); it }
#show <can-one-falling-clock-weigh-the-vacuum>: it => { pagebreak(weak: true); it }
#show <does-knowing-the-matter-let-one-clock-fix-the-vacuum>: it => { pagebreak(weak: true); it }
#show <does-a-fifth-clock-derivative-choose-between-the-two-vacua>: it => { pagebreak(weak: true); it }
#show <can-the-horizon-model-predict-the-acceleration-scale-at-all>: it => { pagebreak(weak: true); it }
#show <can-a-formula-in-electron-constants-name-the-vacuum-density>: it => { pagebreak(weak: true); it }
#show <what-leftover-does-sequestering-force>: it => { pagebreak(weak: true); it }
#show <does-the-complete-sequestering-universe-accelerate>: it => { pagebreak(weak: true); it }
#show <does-friction-on-granular-spacetime-give-the-observed-dark-energy>: it => { pagebreak(weak: true); it }
#show <does-a-variation-of-the-planck-mass-give-the-fraction-of-dark-energy>: it => { pagebreak(weak: true); it }
#show <does-a-causal-boundary-give-the-fraction-of-dark-energy>: it => { pagebreak(weak: true); it }
#show <does-a-boundary-condition-at-the-observer-give-the-fraction-of-dark-energy>: it => { pagebreak(weak: true); it }
#show <does-a-causal-variation-of-the-cosmological-constant-predict-the-measured-curvature>: it => { pagebreak(weak: true); it }
#show <does-nonlocal-gravity-with-the-expansion-history-built-in-fit-the-growth-of-structure>: it => { pagebreak(weak: true); it }
#show <does-nonlocal-gravity-bend-light-as-much-as-the-measurements-allow>: it => { pagebreak(weak: true); it }
#show <does-the-proposed-screening-of-nonlocal-gravity-work-in-the-solar-system>: it => { pagebreak(weak: true); it }
#show <is-the-observed-vacuum-energy-typical-under-the-causal-entropic-principle>: it => { pagebreak(weak: true); it }
#include "archive.typ"
