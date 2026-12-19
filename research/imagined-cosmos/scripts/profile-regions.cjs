// Pure level-set arithmetic for scripts/exchange-joint-profile.cjs,
// extracted so the regression suite can exercise the disjoint-region
// path with synthetic profiles (the real profile is single-region).
"use strict";

/**
 * Every maximal dChi2 <= level region of the scan, edges linearly
 * interpolated between scan points. `dchi2` is [[nu, dChi2], ...]
 * in scan order. Caller must have bracketed the level set (both
 * scan endpoints above the level); a region still open at the
 * endpoint throws rather than emitting an unbracketed edge.
 */
function levelRegions(dchi2, level) {
  const regions = [];
  let start = null;
  for (let i = 0; i < dchi2.length; i++) {
    const below = dchi2[i][1] <= level;
    if (below && start === null) {
      if (i === 0) {
        throw new Error("levelRegions: region open at scan start (bracket check bypassed)");
      }
      const [x0, y0] = dchi2[i - 1];
      const [x1, y1] = dchi2[i];
      start = x0 + ((level - y0) * (x1 - x0)) / (y1 - y0);
    }
    if (!below && start !== null) {
      const [x0, y0] = dchi2[i - 1];
      const [x1, y1] = dchi2[i];
      regions.push([start, x0 + ((level - y0) * (x1 - x0)) / (y1 - y0)]);
      start = null;
    }
  }
  if (start !== null) {
    throw new Error("levelRegions: region still open at scan endpoint (bracket check bypassed)");
  }
  return regions;
}

/**
 * Outer |nu| edge of a SINGLE region. A disjoint (multi-region)
 * level set has no single-interval bound, so this returns null —
 * the caller prints every region and quotes no bound (a legitimate
 * profile shape, not a numerical failure).
 */
function singleRegionBound(regions) {
  if (regions.length !== 1) return null;
  return Math.max(...regions.flatMap(([a, b]) => [Math.abs(a), Math.abs(b)]));
}

module.exports = { levelRegions, singleRegionBound };
