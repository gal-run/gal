# READMEs and logos in this repository

Every project README here follows one layout, adapted from
[standard-readme](https://github.com/RichardLitt/standard-readme), so a reader learns it once.

1. **A centred header:** the project's logo (one file for light pages, one for dark), its name, one bold sentence of at
   most 120 characters that says what the project does, a line of at most five links to its sections and, where it
   helps, one figure drawn to scale from the project's own data.
2. **"What is ‹name›?"**, then only the sections a reader needs, always in this order: Contents (files over 100 lines),
   Status, Reproduce (research) or Quickstart, Usage, Layout, Development, Security, Related, Maintainers,
   Contributing, and License, always last.

Claims in a README are scoped to what was measured, and every command in one has been run.

## Logos

The repository's own logo, in [`logo/`](../../logo/), is the GAL mark, GAL Runtime's brand mark: a cyan cube (the
harness) holding a purple cube (the model), under a green layer (the configuration that governs both). It is not a
glyph: the builder draws it from its geometry, on a dark tile for light pages and without one for dark pages.

Each project has `logo/logo.svg` (for light pages) and `logo/logo-dark.svg` (for dark pages), built from one hand-drawn
glyph in [`logo-src/`](logo-src/) by [`scripts/build_logos.py`](../../scripts/build_logos.py):

```sh
python3 scripts/build_logos.py          # write every logo
python3 scripts/build_logos.py --check  # fail when a committed logo differs from its source
```

A glyph is an SVG drawn in a 100 × 100 box centred on the origin, in the folder of its area. The builder frames it in
a dark disc crossed by an accretion ring and paints it with the area's palette: research in greens (`#fffaeb`,
`#cdffcd`, `#28ff5a`, `#0aaf46`, `#052d1e`). The glyph's `data-out` attribute names the folder its logo goes to, and its
`data-alt` attribute is the alt text, which describes the picture, not the project. Logos are plain SVG: no raster
image, text, script or external reference.
