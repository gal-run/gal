# Halo mesh sensitivity at fixed full-box particle coefficients

The realized full-box aperture fit passed the band-limited control and showed a 0.5755% bound when the halo mesh changed. Isolate that numerical contribution without changing the archive, particle reconstruction, tracer mass cuts, velocity data, or calibration target. First keep original cloud-in-cell Fourier deposition and replace trilinear evaluation of the matter templates at halo locations with fifth-order periodic interpolation on a fixed 192³ mesh. Then use interlaced fourth-order B-spline assignment with its analytic Fourier window divided out, following Sefusatti et al. Compare both versions on the original 96³ and 128³ halo meshes. Also compare the finer and merged halo catalogues at the corrected mesh.

Check the interpolant against direct trigonometric evaluation at sampled halo positions. Treat measured-mesh differences as numerical sensitivity, with the same paired angular deletion calculation and frozen 0.03659396% budget. The physical split result and contaminated hidden-response test already measured on the original pipeline remain part of the scientific record.

Repeat the unchanged known response and the disjoint particle fields through the corrected halo pipeline. Compare signed error with the same angular block projection and retain all prior fits.
