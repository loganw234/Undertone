# The source for D0 row D8's third limit: the filter that whitens first

[The design](../studies/D0-rough-design.md), section 6, sets three limits on row D8. The third is about coloured noise: there the optimal filter whitens first, and d^2 becomes the quadratic form of s in the inverse of the noise covariance. D0 calls that "believed, textbook and uncommitted", as D8 itself was. This file records what was read for it, by whom, where and on what date. Written by parcel STW in round 9, 2026-12-07. The white case's source is [D8.md](D8.md); this file is its companion and changes nothing in it.

Labels are D0's. No passage of the source is quoted here: each row says in this file's words what the page states, with its equation number and printed page. Formulae are written out.

## What this file does and does not establish

- **The approach, its optimality, a worked example and the measure of performance are READ from a primary source** (rows R1 to R6). The source is section 14.3.4 of the same chapter that D8.md's rows P1 to P5 rest on. STW read it on the typeset pages, Greek letters and all, not through text extraction.
- **The finite window is not in the chapter.** The chapter's filters act on the whole stationary stream. The window's form, d^2 = s^T C_T^-1 s with C_T the window's own covariance, is COMPUTED (row C1), worked below from R4 and D8.md's C1.
- **The order-2 law's covariance, the window's inverse in closed form, the window against the stream, a filter that is not the optimum, and several channels** are each COMPUTED here (rows C2 to C6), and are this package's own derivations.
- **The closed form for Pd is D8.md's C1** applied to the whitened window (row C7).
- **No secondary source was read.** The lead ruled on 2026-12-07 at 07:35 that none is needed: every COMPUTED row is worked below from READ rows and held by code that does not share the module's route (rows M1 to M3).
- **No frozen vector** (the same ruling): every known answer is small enough to work in a test from the definition's integers.

Whether this moves D0's third limit on D8 off BELIEVED is the lead's to say, in D0.

**A by-product for D8.md.** On the typeset pages, pages 247 to 250 agree with D8.md's P1 to P4. The variance under P2 prints as sigma squared times E, where the lead's text extraction read "variance 2". So the falsifier of those rows, "the typeset page", has now been read, and it agrees. P5's "no page was given" is page 259. D8.md is the lead's to restate; this file does not edit it.

## What could not be read

Kay's *Detection Theory*, which D0 names, is a book and was not opened. Its matrix form for a general noise covariance is BELIEVED here and is in no row. No web request was made: the chapter was already on the desktop.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| R1 | The problem in coloured noise: under H1 the received r[n] is s[n] + v[n], under H0 it is v[n] alone; v is zero-mean Gaussian with autocorrelation Rvv[m] and spectral density Svv, not white in general | READ | read by STW on the typeset page, 2026-12-07 07:23: Oppenheim and Verghese, class notes "Signals, Systems, and Inference" for MIT course 6.011, chapter 14 "Signal Detection", section 14.3.4 "Pulse Detection in Colored Noise", equation 14.34, printed page 259. The file is the one D8.md's P1 names: `MIT6_011S10_chap14.pdf`, 390,590 bytes, sha256 `0de1fa6ffa57de4441b7bb7b1f0bcf3c92be26c36bd150e0c5cc23c17f2c3f00`, the lead's copy saved in round 1, its hash read again 2026-12-07 | the page |
| R2 | The approach is to pass r through a whitening filter hw first. This is possible when Svv is strictly positive at every frequency. The noise at its output is white Gaussian, and the pulse there becomes p, the convolution of s with hw | READ | the same section, printed page 259, and its Figure 14.10 | the page |
| R3 | On the whitened signal, the detector is the matched filter for p, with impulse response proportional to p[-n] in the convolution form | READ | the same section, printed page 259, Figure 14.11 | the page |
| R4 | Since hw is invertible, nothing is lost by whitening first. The optimal filter for the coloured problem is hw followed by the matched filter for p, the two in cascade | READ | the same section, equations 14.35 to 14.37, printed pages 259 and 260 | the page |
| R5 | Example 14.2: s is a unit impulse, and Rvv[m] = (1/2)^abs(m), of unit variance. Svv(z) = (3/4) / ((1 - z^-1 / 2)(1 - z / 2)). The whitening filter Hw(z) = 1 - z^-1 / 2 leaves white noise of variance 3/4, and p[n] = s[n] - s[n-1] / 2. This is an autoregression of one pole at 1/2, worked whole | READ | the same section, equations 14.38 to 14.42, printed pages 260 and 261 | the page |
| R6 | Performance is set by the whitened pulse's energy against the whitened noise, as in white noise it is set by E over sigma^2 (D8.md, P3). The chapter writes that ratio in the frequency domain as (1/2 pi) times the integral over the band of the squared magnitude of S divided by Svv | READ | the same section, equations 14.43 to 14.45b, printed page 261 | the page |
| C1 | The window's form. Over a window of T samples with covariance C_T, positive definite, the optimal filter is C_T^-1 s, up to scale, and d^2 = s^T C_T^-1 s | COMPUTED | worked in "The window's form, from R4" below | an error in those lines; rows M1 and M2 |
| C2 | The law v[n] = a1 v[n-1] + a2 v[n-2] + w[n], with w white Gaussian of standard deviation sigma_w, is stationary when abs(a2) < 1, a1 + a2 < 1 and a2 - a1 < 1. Its variance is gamma0 = sigma_w^2 (1 - a2) / ((1 + a2) ((1 - a2)^2 - a1^2)), and its correlations are rho1 = a1 / (1 - a2) and rho_k = a1 rho_(k-1) + a2 rho_(k-2). One pole is a2 = 0, which is R5's law with a for 1/2 | COMPUTED | the Yule-Walker equations, worked in `docs/model/stw.md`; `stats.coloured.marginal_variance` and `correlations` | `tests/test_stw_coloured.py`, which solves the Yule-Walker equations in Fractions by elimination |
| C3 | The window's inverse in closed form. sigma_w^2 C_T^-1 is a band of half-width 2, for T of at least 4: diagonal 1 + a1^2 + a2^2, first off-diagonal a1 a2 - a1, second off-diagonal -a2. At each end the corners differ: (0,0) = 1, (1,1) = 1 + a1^2, (0,1) = (1,0) = -a1, and the same mirrored at the far end. With a2 = 0 it is the one-pole tridiagonal | COMPUTED | worked in `docs/model/stw.md`, from the window's likelihood; `stats.coloured.precision` | C_T times it not the identity, multiplied out exactly in Fractions: `test_gate_statistics_coloured__the_closed_form_inverse_is_exact`, five laws at T = 4, 5, 6 and 64 |
| C4 | The window against the stream. For any pulse in the window, s^T C_T^-1 s is the stream's figure (R6), the energy of s[n] - a1 s[n-1] - a2 s[n-2] over sigma_w^2, less two end terms over sigma_w^2. At the start the term is (a1 s[0] + a2 s[1])^2 + a2^2 s[0]^2, and at the end the same of s[T-1] and s[T-2]. The two figures agree when a pulse's first two and last two samples are zero | COMPUTED | worked in `docs/model/stw.md` | `test_gate_statistics_coloured__the_window_is_the_stream_less_two_end_terms`, exact, on pulses drawn at random; R6's integral on 2^16 points in `..._the_window_and_the_stream_differ_by_the_ends_term` |
| C5 | Any filter h, not only the optimum. In noise of covariance C_T its output is Gaussian, with standard deviation sqrt(h^T C_T h), and shifted by h . s when the pulse is present. So d_h = (h . s) / sqrt(h^T C_T h), and by Cauchy-Schwarz in the C_T inner product it is largest at h proportional to C_T^-1 s | COMPUTED | `docs/model/stat.md`'s derivation for a wrong filter in white noise, with C_T for sigma^2 I; `stats.coloured.deflection` | the gate's controls, each inside its own prediction (`tests/test_stw_gate_coloured.py`) |
| C6 | Several channels, the noise of each independent of the others: d^2 sums over channels, and the optimal set is row c = C_c^-1 s_c, every row under ONE common scale | COMPUTED | C1 with a block-diagonal covariance | `test_stw_one_scale_for_the_whole_set`: a scale per row gives a lower d |
| C7 | From C1 or C5: Pd = Q(Q^-1(Pfa) - d) | COMPUTED | D8.md's C1, on the whitened window; `stats.theory.pd_matched` | an error in D8.md's two lines; rows M2 and M3 |
| M1 | Example 14.2 (R5) through C1 and C3: in a window with the impulse inside it, d^2 = (5/4) / (3/4) = 5/3, where the unwhitened filter has d^2 = 1 | COMPUTED | `test_gate_statistics_coloured__example_14_2` | the test |
| M2 | The named law's figure (`docs/model/stw.md`) by four routes agrees exactly or to ten digits: the closed form; the integer sums written out; C_T times the set giving e0 back exactly; and numpy's dense solve. R6's integral gives the stream's figure, and C4's end terms are the difference | COMPUTED | `test_gate_statistics_coloured__the_named_figure_four_ways` and `..._the_window_and_the_stream_differ_by_the_ends_term` | the tests |
| M3 | On numpy streams of the named law, 100,000 injections, the whitened filter found 37,294 at a known threshold, where C7 gives 0.374836: 1.2 standard errors below. The frozen model found 15,053, where C5 and C7 give 0.153507: 2.6 standard errors below | MEASURED | `python -m pytest -s tests/test_stw_gate_coloured.py`, 2026-12-07 08:20, seeds 2026120710 and 2026120711 | a rerun; the gate runs it |

## The window's form, from R4

Write C for the window's covariance, T by T, positive definite.

1. Take W = L^-1, where C = L L^T is C's Cholesky factor. Then W r is a whitened window: under H0 its covariance is W C W^T = I. W is invertible, so, as in R4, nothing is lost by working on W r.
2. On the whitened window the pulse is W s, and the noise is white of unit variance. D8.md's P1 to P4 and C1 then give the matched filter W s, applied to W r, and d^2 = (W s) . (W s) = s^T W^T W s = s^T C^-1 s.
3. Applied to the raw window, that filter is the vector C^-1 s, since (W s) . (W r) = (W^T W s) . r. Any positive scale of it is the same test.

With C = sigma^2 I this is D8: d = norm(s) / sigma. For the stream rather than a window, C^-1 is the whitening filter followed by its reversal. For a finite pulse d^2 is then the energy of the whitened pulse over sigma_w^2, which is R6's integral (C4).

## The convention, so that two forms do not meet unannounced

The chapter writes hw and the matched filter in the **convolution form**: the matched filter's impulse response is the whitened pulse reversed in time (R3). This project writes every filter in the **correlation form**, oldest sample first, as D8.md's last section says. `stats.coloured.whitened_coefficients` returns C_T^-1 s in that form: tap k multiplies the window's k-th oldest sample.

## How the pages were read

The chapter is the file of D8.md's P1, which the lead fetched in round 1. No request of STW's was made, and the lead's request log of that round has the address. STW read the lead's saved copy on 2026-12-07 at 07:23, after checking its SHA-256 against D8.md's. It was read through the session's file reader, which presents a PDF's pages as typeset, so the Greek letters were seen. The file is not committed, as D8.md's was not.
