// Type Ia supernova distance likelihoods (Gaussian, per compilation) —
// pure functions.
//
// Data: Union3 binned distances, Rubin et al. (2023), arXiv:2311.12098
// (UNITY hierarchical analysis of 2087 SNe Ia). The collaboration's
// cosmology-grade product is 22 spline-node distance moduli with a full
// 22x22 covariance (statistical + systematic), distributed for likelihood
// use at https://github.com/CobayaSampler/sn_data/tree/master/Union3
// (retrieved 2026-11-08):
//   lcparam_full.txt sha256
//     a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7
//   mag_covmat.txt sha256
//     64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146
// Verification (scripts/verify-union3-data.cjs): the embedded values
// below were transcribed at source precision (mu: 6 decimals as
// published; covariance: full float64 round-trip values). The
// verifier's default mode reads the committed tests/fixtures
// offline with sha256 checks and compares all 22 + 484 entries
// (this is the mode the test suite runs); `--online` additionally
// re-downloads both files from the pinned upstream commit and
// byte-compares them against the fixtures.
// Cross-checked against the cross-implementation prototype in
// tests/prototypes/proto-union3.py (executed in the regression
// suite against proto-union3.expected.txt; the pinned outputs are
// chi2(0, 0.315) = 26.411, offset 43.083, the LCDM scan best, and
// all nine exchange slice minima nu=-0.10..+0.30). Parse mapping (the JS side lives in
// scripts/union3-parse.cjs, shared by verifier + tests; the Python
// prototype keeps its own parser as the cross-check): lcparam_full
// is whitespace-separated; its header names 19 columns ending in
// "biascor", but every data row carries 18 fields — the trailing
// biascor column is absent upstream (arity asserted in the shared
// parser). Field index 1 (zcmb) -> z, field index 4 (mb) -> mu
// (the binned distance modulus; dmb is 0, errors live in the
// covariance).
// mag_covmat.txt: first token is N (= 22), then N^2 covariance entries
// in row-major order.
//
// Stack note: this module consumes computePredictions/exchangeEz
// (theory.ts) and adaptiveSimpson/cholesky* (numerics.ts) from PR #2384,
// plus the BackgroundVariant type from #2388. It stacks on #2389;
// those dependencies are present at this level (build/lint/eval
// green in the PR's verification).
//
// Model side: mu_th(z) = 5 log10((1+z) chi(z)) + offset, where chi is the
// dimensionless comoving distance and offset absorbs M_B, 5 log10(c/H0)
// and 25. The offset is profiled analytically (flat prior; the marginal
// likelihood differs only by a cosmology-independent log-determinant), so
// SNe constrain the expansion *shape* only — never H0 or M_B separately.
//
// Structural facts (asserted in tests): SNe are background distances, so
// the conserved-matter variant is exactly degenerate in nu at fixed
// Om/(1-nu), identically to BAO (bao.ts). The exchange variant breaks that
// degeneracy, but at SNe redshifts its shape change is largely absorbable
// by Om: Union3 alone gives only ~1 chi2 unit of leverage between nu = 0
// and nu = +0.1. SNe earn their keep in joint fits, not as a standalone
// nu constraint.
//
// Other compilations: Pantheon+ (arXiv:2202.04077) and DES Y5
// (arXiv:2401.02929) likelihoods require their full 1701x1701 / 1829x1829
// covariances (33 MB / 53 MB as distributed), which the in-source data
// pattern used here and in bao.ts cannot host. The machinery below is
// compilation-generic; adding them is a data-loading decision, deferred
// explicitly rather than approximated with diagonal errors.

import { computePredictions, exchangeEz, type BackgroundVariant } from "./theory";
import { adaptiveSimpson, choleskyDecompose, choleskySolve } from "./numerics";

/**
 * Single source of truth for the Union3 provenance pins: the
 * regression tests and scripts/verify-union3-data.cjs read these
 * exported constants. (The test suite ALSO holds one independent
 * literal copy of the two file digests on purpose — that duplication
 * is the cross-check, not drift.) canonicalSha256 is a CHANGE
 * DETECTOR ONLY: the sha256 of the canonical serialization of the
 * embedded tables (JSON points + row-joined covariance). It proves
 * the tables have not changed since the pin was recorded; provenance
 * against upstream is established by the file digests above, not by
 * this self-hash.
 */
export const UNION3_UPSTREAM = {
  commit: "61d96434cafc2770928322c38e5a750e686368ae",
  lcparamFile: "lcparam_full.txt",
  lcparamSha256: "a840fe71c606bda11b869dbfcacc21c0199a5dc393f3790d10a7b58de97deae7",
  covmatFile: "mag_covmat.txt",
  covmatSha256: "64c79abd24bf5154bc1e38ad0c031e31dd6247cdcc5ca930829698169809a146",
  canonicalSha256: "64aefcc4d996c7ad257a25cebc522c4028229038ae4aba66298411abb8bab529",
} as const;

export type SnePoint = { z: number; mu: number };

/**
 * A supernova compilation. Snapshot semantics: the first call that uses a
 * compilation takes an internal deep-frozen copy (the caller's object is
 * never mutated or frozen), and all later calls use that snapshot — the
 * Cholesky cache keys on identity, so mutating the caller's arrays after
 * first use has no effect. Build a new compilation to change data.
 */
export type SneCompilation = {
  name: string;
  points: readonly SnePoint[];
  covariance: readonly (readonly number[])[];
};

export const UNION3_POINTS: readonly SnePoint[] = [
  { z: 0.050000, mu: 36.630361 },
  { z: 0.100000, mu: 38.235499 },
  { z: 0.150000, mu: 39.147691 },
  { z: 0.200000, mu: 39.834880 },
  { z: 0.250000, mu: 40.340319 },
  { z: 0.300000, mu: 40.813875 },
  { z: 0.350000, mu: 41.202487 },
  { z: 0.400000, mu: 41.568946 },
  { z: 0.450000, mu: 41.822650 },
  { z: 0.500000, mu: 42.136311 },
  { z: 0.550000, mu: 42.352181 },
  { z: 0.600000, mu: 42.599505 },
  { z: 0.650000, mu: 42.793121 },
  { z: 0.700000, mu: 42.945322 },
  { z: 0.750000, mu: 43.125351 },
  { z: 0.800000, mu: 43.319655 },
  { z: 0.898138, mu: 43.647594 },
  { z: 0.996276, mu: 44.011256 },
  { z: 1.094415, mu: 44.191092 },
  { z: 1.232244, mu: 44.577985 },
  { z: 1.390961, mu: 44.842358 },
  { z: 2.262260, mu: 45.997159 },
];

export const UNION3_COVARIANCE: readonly (readonly number[])[] = [
  [0.0086044441289678, 0.0078396482652654, 0.0082391048917593, 0.0080899883548485, 0.0081530709142373, 0.0081186645816988, 0.0081251748928354, 0.0081210315995143, 0.0081267808996168, 0.0081287036925164, 0.0081249178210204, 0.0081366273601119, 0.0081203058922323, 0.0081358080891656, 0.0081309493848833, 0.0081343046996535, 0.0081229330586994, 0.0081192861509993, 0.0080915574768864, 0.0081518786847472, 0.0081478172433169, 0.0081694602653604],
  [0.0078396482652654, 0.0078677171464061, 0.0079166027957572, 0.0078427608736767, 0.0078789468316173, 0.0078639699253279, 0.0078647765160952, 0.0078617405549727, 0.0078703571689558, 0.007877203604949, 0.007880100212182, 0.0078877373607, 0.0078783321634044, 0.007887078885131, 0.007887669110596, 0.0078925558042367, 0.0078870572369125, 0.0078763589282412, 0.0078564592585923, 0.0078962401331281, 0.0078977661355153, 0.0079259035837065],
  [0.0082391048917593, 0.0079166027957572, 0.0085238603050581, 0.0081874872907924, 0.0082909617018372, 0.0082450769675343, 0.0082660446061114, 0.0082552082755021, 0.0082741701979012, 0.0082756755521972, 0.008281621836405, 0.0082831192581314, 0.008272975685564, 0.0082806410249325, 0.0082847309564167, 0.0082941944349099, 0.0082817182134457, 0.0082742039228568, 0.0082445326322531, 0.0082955701006895, 0.0083049714082484, 0.0083187607600515],
  [0.0080899883548485, 0.0078427608736767, 0.0081874872907924, 0.0082393232531805, 0.0081446010440319, 0.0081539677273584, 0.0081416821009628, 0.0081491554644178, 0.0081536642480485, 0.0081607557916367, 0.0081609075706925, 0.0081813687010338, 0.0081695860653839, 0.0081810234060735, 0.0081849414602521, 0.0081891481886994, 0.0081794363095145, 0.0081629706991837, 0.0081495595848845, 0.0081846096888059, 0.0081839718190187, 0.0082465105025399],
  [0.0081530709142373, 0.0078789468316173, 0.0082909617018372, 0.0081446010440319, 0.0083979945492118, 0.0082108414958607, 0.0082558328062035, 0.0082275269289888, 0.0082552579117004, 0.0082529506734364, 0.0082622417977008, 0.0082841748998397, 0.0082768492300386, 0.0082909866205716, 0.0082934157759402, 0.0083026493687618, 0.0082866466666716, 0.0082633158226591, 0.0082489124831872, 0.0082892137411279, 0.0082913130463079, 0.0083674622527382],
  [0.0081186645816988, 0.0078639699253279, 0.0082450769675343, 0.0081539677273584, 0.0082108414958607, 0.0083795786169751, 0.0081950760682254, 0.008245923009516, 0.0082255248426906, 0.0082454910493346, 0.0082397913323137, 0.0082684900920544, 0.0082563047966862, 0.0082737807513206, 0.008276948437945, 0.0082873732108159, 0.008275702325892, 0.0082506110038093, 0.008234957832868, 0.0082724834268151, 0.0082745607401574, 0.0083572818793255],
  [0.0081251748928354, 0.0078647765160952, 0.0082660446061114, 0.0081416821009628, 0.0082558328062035, 0.0081950760682254, 0.0084498106332017, 0.0082242351967737, 0.0082821211680664, 0.0082630946497756, 0.008285562813733, 0.008300613553062, 0.0082923849357069, 0.0083043497939561, 0.0083127100266578, 0.0083186368839211, 0.0083048299768973, 0.0082737468770536, 0.0082590531194481, 0.0083020275641713, 0.0083140198075266, 0.0083816584399487],
  [0.0081210315995143, 0.0078617405549727, 0.0082552082755021, 0.0081491554644179, 0.0082275269289888, 0.008245923009516, 0.0082242351967737, 0.0085916494659646, 0.0081941995290199, 0.0083030666297377, 0.0082644366547105, 0.0083101283807719, 0.0082784454937998, 0.0083062957571403, 0.008306259658966, 0.0083166407609491, 0.0083113135702568, 0.0082829472700288, 0.0082574984024062, 0.0082929558622651, 0.0083015102399667, 0.0083882522078527],
  [0.0081267808996168, 0.0078703571689558, 0.0082741701979013, 0.0081536642480485, 0.0082552579117004, 0.0082255248426906, 0.0082821211680664, 0.0081941995290199, 0.0087093339849131, 0.0082740043138359, 0.0083580465368321, 0.0083196216429759, 0.0083427457958246, 0.0083344129144718, 0.0083506396330441, 0.0083551128815017, 0.0084031373644883, 0.0083578731328991, 0.0083369138105443, 0.0083745266810903, 0.0083767253833007, 0.008469255524443],
  [0.0081287036925164, 0.007877203604949, 0.0082756755521972, 0.0081607557916367, 0.0082529506734364, 0.0082454910493346, 0.0082630946497756, 0.0083030666297377, 0.0082740043138359, 0.0087612692982528, 0.0082714800110685, 0.0084111473888259, 0.0083371590844627, 0.0083711874611552, 0.0083761971537373, 0.0083898833644669, 0.0084655482034467, 0.0083821056274234, 0.0083473273134962, 0.0083923083063893, 0.0083941654890604, 0.0084994606094645],
  [0.0081249178210204, 0.007880100212182, 0.008281621836405, 0.0081609075706925, 0.0082622417977008, 0.0082397913323137, 0.008285562813733, 0.0082644366547105, 0.0083580465368321, 0.0082714800110685, 0.0088999734741513, 0.0083006445963153, 0.0084636451930197, 0.0083745985693856, 0.0084201964394371, 0.0084163794523823, 0.0084611537436159, 0.0083859803822859, 0.0083477265648226, 0.0084052423904691, 0.0084154640040475, 0.0084781207359103],
  [0.0081366273601119, 0.0078877373607, 0.0082831192581314, 0.0081813687010338, 0.0082841748998397, 0.0082684900920544, 0.008300613553062, 0.0083101283807719, 0.0083196216429759, 0.0084111473888259, 0.0083006445963153, 0.0090432458150839, 0.0083057716920715, 0.0085239185032925, 0.0084732982716168, 0.0084863161506627, 0.0085272665353372, 0.0084168284228158, 0.0083887480794724, 0.0084455034716603, 0.0084399438407949, 0.0085515623389238],
  [0.0081203058922323, 0.0078783321634044, 0.008272975685564, 0.0081695860653839, 0.0082768492300386, 0.0082563047966862, 0.0082923849357069, 0.0082784454937998, 0.0083427457958246, 0.0083371590844627, 0.0084636451930197, 0.0083057716920715, 0.009315025233511, 0.0085033441653393, 0.0085978674758496, 0.0085360200009473, 0.0085939589824476, 0.0084454854251993, 0.0084416390664268, 0.0084663042136423, 0.0084685330731933, 0.0086148025377743],
  [0.0081358080891656, 0.007887078885131, 0.0082806410249325, 0.0081810234060735, 0.0082909866205716, 0.0082737807513206, 0.0083043497939561, 0.0083062957571403, 0.0083344129144718, 0.0083711874611552, 0.0083745985693856, 0.0085239185032925, 0.0085033441653393, 0.0095680800503793, 0.008558984938233, 0.008637116308815, 0.0085800673639901, 0.0085026647567597, 0.0084286400038471, 0.0084819958446567, 0.0084873397750943, 0.0086624771943134],
  [0.0081309493848833, 0.007887669110596, 0.0082847309564167, 0.0081849414602521, 0.0082934157759403, 0.008276948437945, 0.0083127100266578, 0.008306259658966, 0.0083506396330441, 0.0083761971537374, 0.0084201964394371, 0.0084732982716168, 0.0085978674758496, 0.008558984938233, 0.0095078666143702, 0.0087131882772911, 0.0088150532825891, 0.0084586905636428, 0.0085109427995852, 0.0085009022611273, 0.0084932715728026, 0.0086642943231345],
  [0.0081343046996535, 0.0078925558042367, 0.0082941944349099, 0.0081891481886994, 0.0083026493687618, 0.0082873732108159, 0.0083186368839211, 0.0083166407609491, 0.0083551128815017, 0.0083898833644669, 0.0084163794523823, 0.0084863161506627, 0.0085360200009473, 0.008637116308815, 0.0087131882772911, 0.0096321138228851, 0.00822689001049, 0.0087821207798223, 0.0083376252588384, 0.0085759595778971, 0.0086215266776259, 0.0087858581582676],
  [0.0081229330586994, 0.0078870572369125, 0.0082817182134457, 0.0081794363095145, 0.0082866466666716, 0.008275702325892, 0.0083048299768973, 0.0083113135702568, 0.0084031373644883, 0.0084655482034467, 0.0084611537436159, 0.0085272665353372, 0.0085939589824476, 0.0085800673639901, 0.0088150532825891, 0.00822689001049, 0.0109719061842404, 0.0085486872660833, 0.0090286756270157, 0.0086958172416014, 0.0086154764671395, 0.0086780722198163],
  [0.0081192861509993, 0.0078763589282412, 0.0082742039228568, 0.0081629706991837, 0.0082633158226591, 0.0082506110038093, 0.0082737468770536, 0.0082829472700288, 0.0083578731328991, 0.0083821056274234, 0.0083859803822859, 0.0084168284228158, 0.0084454854251993, 0.0085026647567597, 0.0084586905636428, 0.0087821207798223, 0.0085486872660833, 0.0110379772007476, 0.0087702878564054, 0.0089566543425134, 0.0089112484479994, 0.0091401684734902],
  [0.0080915574768864, 0.0078564592585923, 0.0082445326322531, 0.0081495595848845, 0.0082489124831872, 0.008234957832868, 0.0082590531194481, 0.0082574984024062, 0.0083369138105443, 0.0083473273134962, 0.0083477265648226, 0.0083887480794724, 0.0084416390664268, 0.0084286400038471, 0.0085109427995852, 0.0083376252588384, 0.0090286756270157, 0.0087702878564054, 0.0150684502658138, 0.0096566676427876, 0.0085832653723957, 0.0086805798881523],
  [0.0081518786847472, 0.0078962401331281, 0.0082955701006895, 0.0081846096888059, 0.0082892137411279, 0.0082724834268151, 0.0083020275641713, 0.0082929558622651, 0.0083745266810903, 0.0083923083063893, 0.0084052423904691, 0.0084455034716603, 0.0084663042136423, 0.0084819958446567, 0.0085009022611273, 0.0085759595778971, 0.0086958172416014, 0.0089566543425135, 0.0096566676427876, 0.0138741826905157, 0.0113913357003865, 0.013122396176816],
  [0.0081478172433169, 0.0078977661355153, 0.0083049714082484, 0.0081839718190187, 0.0082913130463079, 0.0082745607401574, 0.0083140198075266, 0.0083015102399667, 0.0083767253833007, 0.0083941654890604, 0.0084154640040475, 0.0084399438407949, 0.0084685330731933, 0.0084873397750943, 0.0084932715728026, 0.0086215266776259, 0.0086154764671395, 0.0089112484479994, 0.0085832653723957, 0.0113913357003865, 0.0125266723289066, 0.0047193323690196],
  [0.0081694602653604, 0.0079259035837065, 0.0083187607600515, 0.0082465105025399, 0.0083674622527383, 0.0083572818793255, 0.0083816584399487, 0.0083882522078527, 0.008469255524443, 0.0084994606094645, 0.0084781207359103, 0.0085515623389238, 0.0086148025377743, 0.0086624771943134, 0.0086642943231345, 0.0087858581582676, 0.0086780722198163, 0.0091401684734902, 0.0086805798881524, 0.0131223961768161, 0.0047193323690196, 0.1155183083764143],
];

export const UNION3: SneCompilation = {
  name: "Union3 binned (Rubin et al. 2023)",
  points: UNION3_POINTS,
  covariance: UNION3_COVARIANCE,
};

// The embedded tables are part of the likelihood's identity (and key the
// Cholesky cache below): freeze them deeply so an in-place edit by a caller
// cannot silently poison cached results.
for (const p of UNION3_POINTS) Object.freeze(p);
Object.freeze(UNION3_POINTS);
for (const row of UNION3_COVARIANCE) Object.freeze(row);
Object.freeze(UNION3_COVARIANCE);
Object.freeze(UNION3);

function validatePoints(compilation: SneCompilation): void {
  if (compilation.points.length === 0) {
    throw new RangeError(`SneCompilation "${compilation.name}": at least one point is required`);
  }
  const bad = compilation.points.findIndex(
    (p) => !Number.isFinite(p.z) || !Number.isFinite(p.mu) || p.z <= 0 || p.z > 1e3,
  );
  if (bad >= 0) {
    const p = compilation.points[bad];
    throw new RangeError(
      `SneCompilation "${compilation.name}": all points need finite z/mu with 0 < z <= 1e3 ` +
        `(point ${bad} has z=${p.z}, mu=${p.mu})`,
    );
  }
}

const validatedCovariances = new WeakSet<SneCompilation>();
function validateCovariance(compilation: SneCompilation): void {
  if (validatedCovariances.has(compilation)) return;
  // Fail closed in this order: shape, finiteness, then symmetry. Direct
  // prediction callers take the same path as the chi2 entry points.
  const n = compilation.points.length;
  const cov = compilation.covariance;
  if (cov.length !== n || cov.some((row) => row.length !== n)) {
    throw new RangeError(
      `SneCompilation "${compilation.name}": covariance must be ${n}x${n} ` +
        `(got ${cov.length} rows, row lengths ${[...new Set(cov.map((r) => r.length))].join("/")})`,
    );
  }
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      if (!Number.isFinite(cov[i][j])) {
        throw new RangeError(
          `SneCompilation "${compilation.name}": covariance entry [${i}][${j}] is not finite (${cov[i][j]})`,
        );
      }
    }
  }
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      if (Math.abs(cov[i][j] - cov[j][i]) > 1e-12 * (1 + Math.abs(cov[i][j]))) {
        throw new RangeError(
          `SneCompilation "${compilation.name}": covariance not symmetric at [${i}][${j}] (${cov[i][j]} vs ${cov[j][i]})`,
        );
      }
    }
  }
  validatedCovariances.add(compilation);
}

// First-use snapshot (see SneCompilation): a deep-frozen internal copy, so
// caller state is never mutated and the identity-keyed caches below can
// never pair mutated data with a stale factor. UNION3 itself is already
// module-owned and deep-frozen, so it short-circuits (no copy at all).
const snapshotCache = new WeakMap<SneCompilation, SneCompilation>();
let union3PointsValidated = false;
function internalCompilation(compilation: SneCompilation): SneCompilation {
  if (compilation === UNION3) {
    // Same contract as caller compilations: points AND covariance
    // (points are O(22); validated once, then memoized).
    if (!union3PointsValidated) {
      validatePoints(UNION3);
      union3PointsValidated = true;
    }
    validateCovariance(UNION3);
    return UNION3;
  }
  let snap = snapshotCache.get(compilation);
  if (snap === undefined) {
    validatePoints(compilation);
    snap = {
      name: compilation.name,
      points: compilation.points.map((p) => ({ ...p })),
      covariance: compilation.covariance.map((row) => [...row]),
    };
    validateCovariance(snap);
    for (const p of snap.points) Object.freeze(p);
    Object.freeze(snap.points);
    for (const row of snap.covariance) Object.freeze(row);
    Object.freeze(snap.covariance);
    Object.freeze(snap);
    snapshotCache.set(compilation, snap);
  }
  return snap;
}

type CompilationFactor = {
  snap: SneCompilation;
  L: number[][];
  den: number; // 1^T C^-1 1
};
// Keyed on the frozen snapshot (itself identity-keyed on the caller's
// compilation object). Perf contract: reuse the SAME compilation object
// across calls — a fresh-but-equivalent object re-snapshots and
// re-factorizes (O(n^3)) by design, since equality of caller data cannot
// be assumed from identity alone.
const factorCache = new WeakMap<SneCompilation, CompilationFactor>();
function compilationFactor(compilation: SneCompilation): CompilationFactor {
  const snap0 = internalCompilation(compilation);
  let f = factorCache.get(snap0);
  if (f === undefined) {
    const snap = snap0;
    // internalCompilation has already validated covariance shape,
    // finiteness, and symmetry; factorization completes the SPD check.
    const n = snap.points.length;
    const cov = snap.covariance;
    const L = choleskyDecompose(cov); // throws on non-SPD; nothing is cached then
    const cinv1 = choleskySolve(L, new Array<number>(n).fill(1));
    const den = cinv1.reduce((s, v) => s + v, 0);
    f = { snap, L, den };
    factorCache.set(snap, f);
  }
  return f;
}

function validateSneParams(nu: number, omega_m0: number, variant: BackgroundVariant): void {
  // Fail closed before any integration: the variant string must be exact
  // (a typo must not silently select the conserved background).
  // Exchange additionally requires |nu| <= 0.5 (outside it the
  // exchange E(z) overflows and chi underflows); conserved is
  // bounded only algebraically by nu < 1.
  if (variant !== "conserved" && variant !== "exchange") {
    throw new RangeError(`sne: variant must be "conserved" or "exchange" (got ${JSON.stringify(variant)})`);
  }
  if (
    !Number.isFinite(nu) || !(nu < 1) ||
    (variant === "exchange" && Math.abs(nu) > 0.5) ||
    !(omega_m0 > 0 && omega_m0 < 1)
  ) {
    throw new RangeError(
      `sne: requires finite nu < 1 (exchange also |nu| <= 0.5) and 0 < omega_m0 < 1 (got nu=${nu}, omega_m0=${omega_m0}, variant=${variant})`,
    );
  }
}

function assertFiniteChi2(chi2: number, where: string): number {
  if (!Number.isFinite(chi2)) {
    throw new RangeError(`sne: non-finite chi2 from ${where} (parameters out of domain?)`);
  }
  return chi2;
}

/**
 * q_i = 5 log10((1+z_i) chi(z_i)) (offset-free distance moduli).
 * Fails closed on non-physical parameters (validateSneParams: exact
 * variant string, finite nu < 1 with exchange |nu| <= 0.5, and
 * 0 < omega_m0 < 1) and on any non-finite prediction. Points and
 * covariance are validated through internalCompilation too, so
 * direct callers get the same fail-closed behaviour as the chi2 entry
 * points.
 */
export function sneUnitPredictions(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
  compilation: SneCompilation = UNION3,
): number[] {
  validateSneParams(nu, omega_m0, variant);
  const snap = internalCompilation(compilation);
  const omega_lambda0 = 1 - omega_m0;
  const Ez =
    variant === "exchange"
      ? (z: number) => exchangeEz(z, nu, omega_m0, omega_lambda0)
      : computePredictions({ nu, omega_m0, omega_lambda0 }).Ez;
  const chiCache = new Map<number, number>();
  const q = snap.points.map((p) => {
    let chi = chiCache.get(p.z);
    if (chi === undefined) {
      chi = adaptiveSimpson((zp) => 1 / Ez(zp), 0, p.z, 1e-12);
      chiCache.set(p.z, chi);
    }
    return 5 * Math.log10((1 + p.z) * chi);
  });
  if (q.some((v) => !Number.isFinite(v))) {
    throw new RangeError(
      `sneUnitPredictions: non-finite prediction (nu=${nu}, omega_m0=${omega_m0}, variant=${variant})`,
    );
  }
  return q;
}

export type SneProfiledResult = { chi2: number; offset: number };

/**
 * chi2 at (nu, omega_m0) profiled analytically over the additive offset:
 * offset_hat = (1^T C^-1 r0)/(1^T C^-1 1), r0 = mu_obs - q.
 */
export function sneChi2Profiled(
  nu: number,
  omega_m0: number,
  variant: BackgroundVariant = "conserved",
  compilation: SneCompilation = UNION3,
): SneProfiledResult {
  // Fail-fast order: the compilation is validated and factorized
  // FIRST (cached per compilation, so after first use this is a
  // snapshot lookup) — a malformed compilation is rejected before
  // any of the per-redshift integrals run. Model parameters are
  // validated at the top of sneUnitPredictions, likewise before
  // its integral loop.
  const { snap, L, den } = compilationFactor(compilation);
  const q = sneUnitPredictions(nu, omega_m0, variant, compilation);
  const r0 = snap.points.map((p, i) => p.mu - q[i]);
  const cinvR = choleskySolve(L, r0);
  let num = 0;
  for (let i = 0; i < r0.length; i++) num += cinvR[i];
  const offset = num / den;
  // Check the offset BEFORE building residuals from it, so a
  // degenerate profile surfaces as this named error, not as a
  // generic non-finite chi2 downstream.
  if (!Number.isFinite(offset)) {
    throw new RangeError("sne: non-finite profiled offset from sneChi2Profiled (degenerate covariance?)");
  }
  // Evaluate chi2 from the offset-subtracted residual rather than the
  // algebraically equal rCr - num^2/den: with mu - q ~ 43 the subtractive
  // form cancels ~6 digits and needlessly costs ~1e-10 absolute in chi2.
  const residual = r0.map((r) => r - offset);
  const cinvRes = choleskySolve(L, residual);
  let chi2 = 0;
  for (let i = 0; i < residual.length; i++) chi2 += residual[i] * cinvRes[i];
  return { chi2: assertFiniteChi2(chi2, "sneChi2Profiled"), offset };
}

/** chi2 at a fixed offset (e.g. when H0 and M_B are pinned externally). */
export function sneChi2AtOffset(
  nu: number,
  omega_m0: number,
  offset: number,
  variant: BackgroundVariant = "conserved",
  compilation: SneCompilation = UNION3,
): number {
  if (!Number.isFinite(offset)) {
    throw new RangeError(`sneChi2AtOffset requires a finite offset (got ${offset})`);
  }
  const { snap, L } = compilationFactor(compilation);
  const q = sneUnitPredictions(nu, omega_m0, variant, compilation);
  const residual = snap.points.map((p, i) => p.mu - q[i] - offset);
  const cinvR = choleskySolve(L, residual);
  let chi2 = 0;
  for (let i = 0; i < residual.length; i++) chi2 += residual[i] * cinvR[i];
  return assertFiniteChi2(chi2, "sneChi2AtOffset");
}

export type SneScanBest = SneProfiledResult & { nu: number; omega_m0: number };

export type SneScanOpts = {
  nuMin: number;
  nuMax: number;
  nuSteps: number;
  omMin: number;
  omMax: number;
  omSteps: number;
  variant?: BackgroundVariant;
  compilation?: SneCompilation;
  /** Opt into scans above the default 5000-cell bound (up to the
   *  20000-cell hard cap; timing basis in validateSneScanOpts).
   *  Default false: event-loop callers should chunk via sneScanRows
   *  instead. */
  allowLargeScan?: boolean;
};

function validateSneScanOpts(opts: SneScanOpts): {
  variant: BackgroundVariant;
  compilation: SneCompilation;
  nuCount: number;
  omCount: number;
} {
  for (const [name, bounds] of [["nu", [opts.nuMin, opts.nuMax]], ["om", [opts.omMin, opts.omMax]]] as const) {
    if (!bounds.every(Number.isFinite) || bounds[0] > bounds[1]) {
      throw new RangeError(`sneScanBest: ${name} bounds must be finite with min <= max (got ${bounds})`);
    }
  }
  for (const [name, steps, degenerate] of [
    ["nuSteps", opts.nuSteps, opts.nuMax === opts.nuMin],
    ["omSteps", opts.omSteps, opts.omMax === opts.omMin],
  ] as const) {
    if (!degenerate && (!Number.isInteger(steps) || steps < 1 || steps > 1000)) {
      throw new RangeError(`sneScanBest: ${name} must be an integer in [1, 1000] (got ${steps})`);
    }
  }
  const variant = opts.variant ?? "conserved";
  const compilation = opts.compilation ?? UNION3;
  // Validate endpoints (not just the midpoint): an out-of-range om
  // endpoint must fail fast here, not mid-scan from sneChi2Profiled.
  validateSneParams(opts.nuMin, opts.omMin, variant);
  validateSneParams(opts.nuMin, opts.omMax, variant);
  validateSneParams(opts.nuMax, opts.omMin, variant);
  validateSneParams(opts.nuMax, opts.omMax, variant);
  // A degenerate range (min === max, the slice idiom) evaluates once.
  const nuCount = opts.nuMax === opts.nuMin ? 0 : opts.nuSteps;
  const omCount = opts.omMax === opts.omMin ? 0 : opts.omSteps;
  const cells = (nuCount + 1) * (omCount + 1);
  // Two-tier work bound (the single timing statement for this module):
  // ONE bench invocation — scripts/bench-sne-scan.cjs, 251 exchange
  // cells in 97.6 ms = 0.389 ms/cell (a GAL Runtime workstation, 2026-11-11;
  // host-dependent) — so the 5000-cell default
  // cap is ~2.0 s and the opt-in 20000-cell hard cap is ~7.8 s.
  // Event-loop callers should prefer sneScanRows.
  const DEFAULT_CELL_CAP = 5000;
  const HARD_CELL_CAP = 20000;
  if (cells > HARD_CELL_CAP) {
    throw new RangeError(
      `sneScanBest: grid of ${cells} cells exceeds the ${HARD_CELL_CAP}-cell hard cap (nuSteps=${opts.nuSteps}, omSteps=${opts.omSteps})`,
    );
  }
  if (cells > DEFAULT_CELL_CAP && opts.allowLargeScan !== true) {
    throw new RangeError(
      `sneScanBest: grid of ${cells} cells exceeds the ${DEFAULT_CELL_CAP}-cell default cap; pass allowLargeScan: true to opt into up to ${HARD_CELL_CAP} cells of synchronous work, or consume sneScanRows and chunk between rows`,
    );
  }
  return { variant, compilation, nuCount, omCount };
}

/**
 * Row-wise scan: yields the best cell of each nu slice, one slice at
 * a time, so a caller on a UI/event-loop thread can chunk a scan
 * (await between rows) instead of blocking for the whole grid.
 * Options are validated EAGERLY (this function throws before
 * returning the generator); only cell evaluation is lazy. Grid
 * semantics (nodes, caps, endpoint-exact last node) are exactly
 * sneScanBest's — the minimum over all yielded rows IS sneScanBest.
 */
export function sneScanRows(opts: SneScanOpts): Generator<SneScanBest> {
  const { variant, compilation, nuCount, omCount } = validateSneScanOpts(opts);
  // Final node is EXACTLY the validated endpoint (i === count), not a
  // rounding-adjacent interior value.
  const at = (min: number, max: number, i: number, count: number) =>
    count === 0 ? min : i === count ? max : min + ((max - min) * i) / count;
  return (function* () {
    for (let i = 0; i <= nuCount; i++) {
      const nu = at(opts.nuMin, opts.nuMax, i, nuCount);
      let rowBest: SneScanBest = { chi2: Infinity, offset: 0, nu, omega_m0: opts.omMin };
      for (let j = 0; j <= omCount; j++) {
        const omega_m0 = at(opts.omMin, opts.omMax, j, omCount);
        const r = sneChi2Profiled(nu, omega_m0, variant, compilation);
        if (r.chi2 < rowBest.chi2) rowBest = { ...r, nu, omega_m0 };
      }
      yield rowBest;
    }
  })();
}

/**
 * Coarse deterministic grid argmin of the profiled chi2.
 * `*Steps` are interval counts: each axis has steps+1 nodes with both
 * bounds inclusive (e.g. omMin 0.20, omMax 0.45, omSteps 50 gives 51
 * nodes at 0.005 spacing). A degenerate range (min === max) ignores its
 * step count entirely (not even validated) and evaluates once — same
 * semantics as baoScanBest. The returned (nu, omega_m0) is a grid
 * node: quote it at grid resolution, or refine locally (the tests refine
 * the Union3 LCDM point parabolically). Cost: one adaptive-Simpson
 * integral per distinct redshift per grid cell (22 for Union3;
 * see validateSneScanOpts for the benchmarked rate and the
 * synchronous-time implication of its 5000/20000-cell caps —
 * event-loop callers should consume sneScanRows instead and chunk
 * between rows). Step counts
 * are capped per axis (<= 1000) AND in node product (see
 * validateSneScanOpts) so a mistyped option cannot start an
 * unbounded scan.
 */
export function sneScanBest(opts: SneScanOpts): SneScanBest {
  let best: SneScanBest = { chi2: Infinity, offset: 0, nu: opts.nuMin, omega_m0: opts.omMin };
  for (const row of sneScanRows(opts)) {
    if (row.chi2 < best.chi2) best = row;
  }
  // best.chi2 is finite by construction: sneChi2Profiled throws on
  // non-finite chi2, and the grid always evaluates >= 1 cell.
  // Note: on an exactly flat profile (the conserved variant in nu, §6.1
  // degeneracy) every cell ties and the returned nu is simply the first
  // cell scanned. Quote such scans as chi2 values, not as nu measurements.
  return best;
}
