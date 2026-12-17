# Figures made from the project's records

The figures here are **generated copies of committed records**, as `spec/`'s three copies are of the definition. `python -m viz` makes every one of them from the records in the tree and writes this folder; no figure here is drawn by hand. Every number a figure shows is read from a committed record when it is made, or worked from such numbers by a rule each section states (a count over a count, a difference, a sum), or is the statistics package's formula (`stats/`, the second authority) evaluated at parameters read from a record. The generator types no number that a record holds.

**What holds that:** `tests/test_viz_figures.py` makes every figure again and requires the committed file byte for byte, so a record changed without its figure, or a figure edited by hand, fails the gate's first size. The same file reads each figure back and compares every value it carries with the record, read there independently. `tests/test_viz_writer.py` holds the writer, the refusals, the command, the imports and the colours.

    python -m viz            # write every figure into docs/figures/
    python -m viz --check    # write nothing; name each stale figure, exit 1 if any

The generator is `viz/`: the standard library, and `stats/` for a theory curve. It imports nothing of `model/`, `learn/`, `host/` or `rtl/`, and installs nothing. Each figure names on its last lines every file it read, with the SHA-256 of that file's bytes; for `PULSES`, of its value (see the pulses' section).

**A rerun of a record a figure reads needs `python -m viz` in the same commit.** That is the point of a generated copy (the lead's ruling, 2026-11-25).

## The figures

### Stage E0: efficiency against amplitude, software and card

![Stage E0: efficiency against amplitude](e0-efficiency.svg)

- **Shows,** in three panels on one amplitude axis:
  - the efficiency, found over injections, at each amplitude, for round 1's software parts and the card's, with D8's curve;
  - each efficiency less D8's figure for that part (its own `expected`), with D8's tolerance about zero, four standard errors at a threshold known from sigma (`stats.tolerance.tolerance(pfa, d, n)`);
  - the card's count less the software's at each amplitude. **The card and software counts are equal, and this panel draws that as a row of zeros** rather than one marker hidden under another.
- **Reads:** `vectors/e0c/round1/part*.json`; `docs/studies/e0-card/card-e0.json`; `spec/constants.py`, `PULSES`, for `e0`.
- **The theory's parameters are the records':** each part's `d`, `pfa` and `expected`. A test holds `stats.theory.pd_matched(pfa, d)` equal to each part's own `expected`, exactly, for round 1's five and the card's five. The curve between the amplitudes is `pd_matched(pfa, d(a))`, with `d(a) = stats.theory.deflection(e0, a e0, sigma)`, the parts' own sigma and `e0` from the definition, every hundredth of an amplitude.
- **Authority:** `stats/` (D8 and its tolerance) for the top two panels. The reference model for the lowest: the card's records are the model's, so its counts are round 1's.
- **Does not show:** the words of the records (`compare-output.txt` holds that every record of every piece is the model's); the noise counts, the flags, the late reads or the flip control; anything about sensitivity that round 1 did not already show.

### Stage E1: the learner's efficiency against labelled windows

![Stage E1: the learning curve](e1-learning.svg)

- **Shows:** each part's learned filter, found over injections, against the labelled windows it was given, on a log axis; that part's own D8 figure for the coefficients it learned; the matched filter on the same part's held-out stream; and E0's figure, D8 at the matched filter's `d`, with its tolerance as a band.
- **Reads:** `docs/studies/e1/c*.json`.
- **The theory's parameters are the records':** `d_learned`, `d_matched`, `n`, `m` and `k`. **The false-alarm rate is the measured threshold's, `(k + 1) / (m + 1)`**, as E1's judge hands it to D8 and the tolerance (`stats.recovery.threshold_from_scores`, its `pfa_effective`), not the record's target `pfa`. A test holds the figure's D8 figures, rounded, to the judge's printed ones; at the target rate E0's figure would be 0.5002, not the judge's 0.5003 (the lead's ruling, 2026-11-25 17:54).
- **Authority:** `stats/`. Software only.
- **Does not show:** the paired cost, the reported model's verdict, or where the curve enters the tolerance (`docs/studies/E1-software.md`, limit 3). One seed a part.

### Stage E2: recovery after the drift from `e0` to `e1`

![Stage E2: recovery after the drift](e2-recovery.svg)

- **Shows:** the adaptive and the reset models' efficiency at each snapshot g; the frozen model and the `e1` filter as lines; and each learner's first-order prediction, dashed, placed at the frozen model's efficiency plus the predicted gain.
- **Reads:** `docs/studies/e2/e2-part.json`, and `docs/studies/e2/judge-output.txt` for the predictions and the windows a step of g, which the part does not hold. A line of the judge's output not in the shape read is refused, `VIZ-PARSE`, and a snapshot whose printed count is not the part's, `VIZ-RECORD-PAIR`.
- **Authority:** `stats/` (D8) for the efficiencies. **The dashed predictions are E2L's first-order derivation, which is not `stats/`'**, printed by the judge to five decimals.
- **Does not show:** the gains' standard errors, or the paired comparisons. The nine points of a curve share one held-out stretch, so their errors are correlated (`docs/studies/E2-software.md`, limit 6).

### The card's timed generations

![The card's timed generations](card-timed.svg)

- **Shows:** one stacked bar a generation, each part of `parts_ns` as the host timed it, in the record's order from the bottom; a bar's top is the generation's `sum_ns`, which the generator requires its parts to add to.
- **Reads:** `docs/studies/e0-card/timed.json`.
- **Authority:** neither. A wall clock of one session of this host code (`docs/studies/CARD-e0.md`, limit 5).
- **Does not show:** the generations' counts or their identity with the model (`timed-judge-output.txt`), or `kept_ns` and `trace_ns`. A part shorter than about a pixel's worth of the axis is drawn but cannot be seen; the legend still names it.

### The definition's pulses

![The definition's pulses](pulses.svg)

- **Shows:** each pulse of `PULSES`, its integers against the tap, oldest sample first (`docs/model/conventions.md`, CV2).
- **Reads:** `spec/constants.py`, the value of its `PULSES` assignment. **Its source line hashes that value as canonical JSON** (sorted keys, no spaces), not the file's bytes, so a change to the definition elsewhere does not make this figure stale and a change to a pulse does (the lead's ruling, 2026-11-25 17:44).
- **Authority:** the definition.

### Studies D2 and D3: launch windows against control windows

![Studies D2 and D3: launch windows against control windows](launch-windows.svg)

- **Shows:** for each study, at each of its four stations, nearest the pad first, the share of each kind of window in which the study's frozen rule found a hit: the launch windows, the two controls on the same records (the wrong window, which closes just before T0, and the window an hour early), and the control windows a whole number of weeks away. Each bar carries its hits and its windows with a record.
- **Reads:** `docs/studies/d2/scored-output.txt` and `docs/studies/d3/scored-output.txt`: the counts from each output's table of every window, a window with no record left out; and each station's two summary rows, whose counts must equal the windows' (`VIZ-RECORD-PAIR`). A row of either kind not in the shape read is refused, `VIZ-PARSE`.
- **Authority:** neither. Each study's own rule and Fisher's exact test, on recorded seismic data; no detector was run (`docs/studies/D2-launch-experiment.md`, `docs/studies/D3-faint-launches.md`).
- **Does not show:** the p values, the readings, the constants M, the values of S, or the windows without a record. It counts each window's hit as the output prints it, and does not work a hit again from S and M. A share of zero draws no bar. Nothing here is evidence about the detector, the model or the fabric.

### Stage E2W: when the noise changes colour, the learner that whitens

*Added by parcel VIZ2, 2026-12-16.*

![Stage E2W: when the noise changes colour](e2w-whitening.svg)

- **Shows:**
  - each learner's set at each snapshot, at the snapshot's own training frame `u`: the learner that whitens (order 2) and v1.0's learner that resets (order 0);
  - the frozen model and the filter whitened for the colour as lines;
  - the whitened filter's own figure, dashed, with its tolerance as a band;
  - the set named before the run, ringed;
  - two vertical lines, in words: where the colour changes (the part's `change`) and where the learners' sums are reset after it (the part's one `resets` frame after `change`).
- **Reads:** `docs/studies/e2w/ew-e2w-part.json`; `docs/studies/e2w/judge-output.txt` for the pulse and its amplitude, and to hold each count it prints to the part's (`VIZ-RECORD-PAIR`); and `PULSES`, for the pulse the judge names.
- **The whitened filter's figure** is worked by `stats.coloured`, the judge's way (its V4):
  - d in the colour of the whitened entry's own coefficients, against the pulse as added;
  - the colour named by the part's `law`;
  - `check_whitened` at the named entry's `(k + 1) / (m + 1)`, the frozen model its rival.
  - Each is rounded to 9 digits, and is held by a test to the judge's printed d 2.007275 and figure 0.3749, and to the page's tolerance 0.01699 (row V21).
- **Authority:** `stats/` (D8 in the colour). Software only ([E2W-software.md](../studies/E2W-software.md)); the card's records give the same counts again and add nothing.
- **Does not show:** the paired gains and their standard errors, each set's own figure, the laws the learner estimated, or the thresholds.

### Stage E3W: real seismic noise at four stations

*Added by parcel VIZ2, 2026-12-16.*

![Stage E3W: real seismic noise at four stations](e3w-stations.svg)

- **Shows:** at each station, in the judge's order, the share of the held-out injections that three detectors found: the matched filter of `e0`, v1.0's learner, and the learner that whitens (its named set). It also shows:
  - each station's label, with the judge's reading of the learner that whitens against the matched filter;
  - a dashed line at the parts' `pfa`, the false-alarm rate: what a detector that sees nothing finds.
- **The axis is linear, from 0 to 1** (the lead's ruling, 2026-12-16): at MPP the three bars sit near the dashed line, a little above it, at the floor, which is the reading. MPP's REACHES is a reading of three blind detectors ([E3W-software.md](../studies/E3W-software.md)), and the subtitle says so.
- **Reads:** `docs/studies/e3w/judge-output.txt`, its station lines and its readings line, and each station's `e3w-<station>-part.json`. The figure is refused `VIZ-RECORD-PAIR` when the judge's order, n or counts differ from a part's, or when its reading differs from the part's `comparisons.named_vs_matched.judge.reading`. It is refused `VIZ-PARSE` when a line begins as a station's or the readings' and is not in that shape.
- **Authority:** `stats/` (E3W's judge). Software only; the card adds nothing.
- **Does not show:** the costs and their standard errors, the carry and density checks, the curve of training blocks, or orders 3 to 8.

### The card under v1.1: every run compared with the model's

*Added by parcel VIZ2, 2026-12-16.*

![The card under v1.1: every run compared with the model's](card-v11.svg)

- **Shows:** for each card day of v1.1's record ([CARD-v11.md](../studies/CARD-v11.md), its day table, in its order), the runs whose score words a judge compared word for word, after the run, with the model's run of the same case; and beneath, how many of them differed, a row of zeros.
- **The rule:** a run is one line, in any judge's printed output under `docs/studies/r10-records/`, of one of four shapes. The outputs are each `compare-output.txt`, `judge-output.txt`, `timed-judge-output.txt` and `timed-kept-judge-output.txt`. Each shape names IDENTICAL or DIFFERENT:
  - a form's `== <FORM> RUN <name>: <verdict>`;
  - E0's and E1's piece lines `  <name> <verdict>: ...`, E1's swaps among them;
  - the timed generations' `  gen N <blob> <verdict>; ...`;
  - the flip control's line against the flipped blob's or set's own model run.

  Not counted:
  - `== E1C SWAP` lines, which repeat a piece's line;
  - lines that name no verdict.

  Refused `VIZ-PARSE`:
  - a line that names IDENTICAL or DIFFERENT in no shape;
  - a run's line whose verdict is neither.

  Refused `VIZ-RECORD-PAIR`: a record folder in no day of the table.

  A control's run counts as one run, against its own model run.
- **Why runs:** runs are the one unit the judges print for every form. A count of records is printed for some forms only: not for E2K's, E2W's and E3W's runs, the timed generations or the flips.
- **Reads:** CARD-v11.md for the days and their folders, and every judge's output under `docs/studies/r10-records/`, each named on the figure's source lines.
- **Authority:** the model. Bit identity on one card, not a measurement: nothing about sensitivity. D8 ran in s24x3, every other day in s16x1 (CARD-v11.md).
- **Does not show:** the records' hashes, the timings, the controls seen, the clock, or the records first made under earlier definitions.

## How the figures are written

*Added by parcel VIZ2, 2026-12-16:* the writer also draws vertical reference lines, each with an optional label near its foot (`Panel.vline`), and short notes at a value (`Panel.note`); `Reader.walk` lists a folder's files of given names at any depth. None of the six earlier figures uses them, and each is the same bytes as before.

- **The writer** is `viz/svg.py`: panels, linear, log and category axes with ticks from a nice-number rule in `decimal`, polylines, markers, error bars, a band, reference lines, bars, a legend, title and source lines. It does not smooth, fit or clip: a value outside its axis is refused, `VIZ-AXIS-RANGE`.
- **Determinism.** No time, no random, no environment and no absolute path reaches a figure. Coordinates are written to the hundredth of a pixel by `"%.2f"`, never as `-0.00`; attributes are sorted; text is printable ASCII or refused, `VIZ-NOT-ASCII`; LF line ends and one final newline. Each value drawn from a record also sits on its element exactly: an int as written, a count ratio as the record's own two integers, a record's float as Python's `repr`. A float worked by `stats/` (the D8 curve and figures, the tolerances) is first rounded to 9 significant digits by `viz.svg.worked` (limit 3).
- **Order.** What a figure draws is in the generator's order, not the file's: parts by their number, E0's card parts paired with round 1's by amplitude, E2's snapshots by g, the timed generations by number, the pulses by name, a launch study's stations in its test table's order. The same records in another order make the same figure: a test reverses the timed generations, E2's entries, the card's parts and the pulses, and the reader's test holds part files by their number, not their name. The stations' order is the table's by design, and is not so held.
- **Light and dark.** An opaque background, the theme's colours as attributes in the light set, and a `prefers-color-scheme: dark` rule that overrides them. Each series colour is one for both themes, and a test holds it at a contrast of at least 3:1 against both backgrounds by WCAG's ratio, and the text at 4.5:1.
- **Refusals,** each a `viz.errors.VizRefusal` with one of seven declared names: `VIZ-RECORD-MISSING`, `VIZ-RECORD-FIELD`, `VIZ-RECORD-PAIR`, `VIZ-PARSE`, `VIZ-AXIS-RANGE`, `VIZ-NOT-ASCII`, `VIZ-UNKNOWN-FIGURE`. `python -m viz` prints `REFUSED <name>: <detail>` and exits 2, and writes nothing when this folder holds an .svg the registry does not make.

## Adding a figure

1. Write a function in `viz/figures.py` that takes a `viz.records.Reader` and returns `Figure(...).render(...)`. Read every number through the reader (`r.json`, `r.text`, `r.glob`, `r.pulses`) and every field through `viz.records.field`, so a missing or mistyped field is refused by name and the file is named on the figure. Pass the reader's log to `fig.source`.
2. Add a line to `FIGURES` in the same file, and run `python -m viz`.
3. In `tests/test_viz_figures.py`, add the file name to `NAMES`, and a `*_findings` function that reads the record with `json` and checks each value and position, as the others do.
4. Add a section here: what it shows, what it reads, its authority, what it does not show. Commit the figure with the record it reads.

## Limits

1. **A figure that types the record's present value passes every test today.** The numbers test reads the record independently and compares values, so it sees a typed number only once the record and the typed number differ. That is why the third control changes the record in a copy first. The byte test cannot see it at all: it compares the figure with the same generator's output. *Restated after the verifier (VVIZ, 2026-11-25):* this is now held for every figure, not E0's alone, by `test_viz_control_a_record_changed_makes_another_figure_for_each_figure` in `tests/test_viz_figures.py`. For each of the other five figures it changes, in a copy, one value that figure's record holds. It then requires that the figure differs in what it draws; that it alone is stale (for a pulse, E0's too, in its source line alone, since E0's curve reads `e0` from `PULSES`); that the committed figure fails its numbers check against the changed record; and that the figure made from it passes. So a typed value is caught once the record value it stands for changes; until then it passes, as this limit says.
2. **The numbers test checks what the figure carries, not all it draws.** It checks every marker's, reference line's, band's, bar's and curve's value and position, and the source lines. It does not check the tick labels, the axis and legend words, which colour a legend gives a series, the error bars' drawn ends (their values are checked), or the subtitles' figures (profile, sigma, Pfa, counts). The byte test holds all of these to the generator, not to the record.
3. **Byte identity is held on this desktop's Python.** The theory curves are floating point. On another platform a last-bit difference in `math.erfc` could move a rounded coordinate by a hundredth of a pixel and fail the byte test there (BELIEVED, not tried). *Restated on 2026-12-01:* it was tried, and failed. On a fresh Linux clone (Ubuntu 24.04, Python 3.12.3) E1's figure differed in one value: D8 at 32 labelled windows was `0.1906595447001524` where the committed figure, made here, carried `0.19065954470015242`, one ulp apart. No coordinate moved. Every float `stats/` works is now rounded to 9 significant digits (`viz.svg.worked`, and the test's own `nine`) before a figure draws or carries it, so a last-bit difference gives the same bytes. It still does not when such a value lies within those bits of a rounding boundary at the ninth digit. The six figures were made again. Only the carried values of E0's tolerance bars and of E1's D8 points, E0 line and tolerance band changed; no coordinate moved. Every other float `stats/` works for a figure had the same `repr` on both platforms (the lead's script, in the round's folder). On that clone `pd_matched(pfa, d)` still equals each E0 part's `expected` exactly (V3).
4. **`stats/`' code is not hashed.** A change to `stats/` that changes a curve's values fails the byte test; one that does not, does not.
5. **E0's curve is D8 for the unrounded pulse `a e0`;** each part's own point uses its record's `d`, of the samples injected after rounding. At amplitude 1/2 the two `d` share their first six significant digits and differ in the seventh, which no figure can show.
6. **A figure reads the records its function names,** by fixed paths and by file-name patterns (`part*.json`, `c*.json`). A record elsewhere appears only when the generator is taught it.
7. **Colour.** The contrast test computes WCAG's ratio for the declared colours. It does not test a viewer's rendering, nor whether every reader can tell two colours apart: in E0, E1 and E2 the series differ by marker shape or dash as well, but the ten parts of the timed bars and the pulses differ by colour and legend order alone, and the four kinds of launch window by colour and place in their group.
8. **Text widths are estimated,** 0.6 of the font size a character, and the font is the viewer's sans-serif. A wider font can make a label overlap its neighbour.
9. **Dark mode rests on the viewer** honouring `prefers-color-scheme` inside an SVG shown as an image. One that does not shows the light set on its own white background (BELIEVED for GitHub's viewer; not tried).
10. **The figures are no new evidence.** Each shows what its record already says. A bit-identity pass is not evidence about sensitivity, nor a sensitivity curve about the fabric (D0, section 2): each figure names the authority it rests on.
11. **The captions of the main README's "At a glance" are not held by the gate** (*added by parcel VIZ2, 2026-12-16*). Its test, `tests/test_viz2_readme.py`, holds:
    - the section's placement;
    - its count of images, each followed by a caption;
    - each image's link, through the `links` stage.

    It does not hold a caption's words or figures. A caption that misstates a percentage, a count or a reading passes the gate; each caption is held by a verifier's reading against the figure's section here. The same is so of the diagram's geometry and arrows (`docs/diagrams/README.md`).

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| V1 | The six figures in this folder are what `python -m viz` makes from the committed records, byte for byte, and the folder holds no other .svg | MEASURED | `python -m pytest tests/test_viz_figures.py -k "committed_figure or folder_holds or registry"` | a figure or a record changed alone |
| V2 | Every value a figure carries from a record equals the record's, read independently; every marker, reference line, band, bar and curve point is drawn within 0.006 px of the test's own map of it (a bar's or the band's lower edge, the sum of two rounded figures, within 0.012 px); every source line names the file read and its SHA-256 | MEASURED | `python -m pytest tests/test_viz_figures.py -k shows_the_records_numbers` | that test |
| V3 | `stats.theory.pd_matched(pfa, d)` equals `expected` exactly in all ten E0 parts, round 1's five and the card's five | MEASURED | `test_viz_e0_d8_is_each_parts_own_expected` | that test |
| V4 | E0's tolerance bars are the card judge's: 0.00293, 0.00402, 0.00447, 0.00402, 0.00293 | MEASURED | `test_viz_e0_tolerances_are_the_card_judges`, against `docs/studies/e0-card/compare-output.txt` | that test |
| V5 | At `(k + 1) / (m + 1)` E1's D8 figures round to the judge's: own 0.1907, 0.3840, 0.4458, 0.4923, 0.4976, 0.4997; E0's 0.5003; the tolerance 0.01258. At the target `pfa` E0's figure rounds to 0.5002 | MEASURED | `test_viz_e1_theory_figures_are_the_judges`; `test_viz_e1_record_pfa_alone_would_not_give_the_judges_figure` | those tests |
| V6 | Each snapshot line E2's judge printed carries the part's count, and the gain it printed is (found less the frozen model's found) over n, to five decimals | MEASURED | `test_viz_e2_judge_output_is_this_parts` | that test |
| V7 | Each timed generation's parts add to its `sum_ns` | MEASURED | `test_viz_timed_bars_add_to_each_generations_sum` | that test |
| V8 | At amplitude 1/2 the part's `d` and `deflection(e0, a e0, sigma)` share their first six significant digits and differ in the seventh | MEASURED | `test_viz_e0_curve_d_and_the_parts_d_differ_in_the_seventh_figure` | that test |
| V9 | The brief's four named controls each fail as named: a figure edited by hand (a value, and a coordinate); a record changed by one count; a generator typing a count, on a record changed in a copy; a CR byte and a personal path refused by `eol` and `paths` on a copy. *Restated after the verifier:* and the record-changed control for each of the other five figures, one case a figure: E1's `k` in all six parts; E2's frozen count; a timed part with its sum; an `e1` sample; a D2 launch window with its summary row | MEASURED | `python -m pytest tests/test_viz_figures.py -k control`; *restated after the verifier:* the five new cases are `test_viz_control_a_record_changed_makes_another_figure_for_each_figure`, run alone by `-k for_each_figure` | those tests |
| V10 | An import of `model`, `learn`, `host`, `rtl` or another package planted in a copy of `viz/` is caught, and a build loads none of the four | MEASURED | `python -m pytest tests/test_viz_writer.py -k import` | those tests |
| V11 | Every series colour has a contrast of at least 3:1 against both backgrounds, and the text at least 4.5:1; no figure uses another colour | MEASURED | `python -m pytest tests/test_viz_writer.py -k colour` | those tests |
| V12 | Seven refusal names, each raised by a case with that fault alone | MEASURED | `python -m pytest tests/test_viz_writer.py -k refus` | those tests |
| V13 | Coordinates to the hundredth of a pixel; the D8 curve every hundredth of an amplitude; a character's width estimated at 0.6 of its font size | DECISION | `viz/svg.py`, `fmt` and `CHAR_WIDTH`; `viz/figures.py`, `CURVE_STEP` | those lines |
| V14 | The pulses' source line hashes `PULSES`' value as canonical JSON; E2's predictions are read from the judge's output; no registry row | DECISION | the lead's ruling, 2026-11-25 17:44, in the round's ledger | the ledger |
| V15 | Byte identity holds on another platform | BELIEVED | limit 3 | a build on another platform |
| V19 | *Added 2026-12-01:* the six figures made on a fresh Linux clone (Ubuntu 24.04 container, Python 3.12.3, numpy 2.2.6) are the committed bytes, once `stats/`' floats are rounded to 9 significant digits; before that rounding E1's figure differed by one ulp in one value | MEASURED | the gate's first size in that container, Data/runs/2026-11-30-r7/linux/ (the round's folder, not in the tree) | a figure stale on another platform |
| V16 | The card's count equals round 1's at all five amplitudes, so E0's lowest panel is a row of zeros | MEASURED | `test_viz_e0_card_counts_equal_softwares` | that test |
| V17 | The same records in another order make the same figure: the timed generations, E2's entries, the card's parts and the pulses, each reversed | MEASURED | `python -m pytest tests/test_viz_writer.py -k does_not_depend_on_the_records_order` | that test |
| V18 | In each of D2's and D3's outputs, each station's hits of each kind counted from the window rows are what its two summary rows print, at four stations | MEASURED | `test_viz_launch_window_counts_are_the_summary_tables` | that test |
| V20 | *Added by VIZ2, 2026-12-16:* the nine figures in this folder, VIZ2's three among them, are what `python -m viz` makes from the committed records, byte for byte; the six earlier figures are the same bytes as before VIZ2 | MEASURED | `python -m pytest tests/test_viz_figures.py -k "committed_figure or folder_holds or registry"`; `git diff` of the six, empty | a figure or a record changed alone |
| V21 | E2W's whitened filter in the colour, worked by `stats.coloured` from the whitened entry's coefficients and `e0` at amplitude 1/1: d 2.007275, its own figure 0.3749, the tolerance 0.01699; each the judge's printed value, the tolerance the page's | MEASURED | `test_viz2_e2w_figure_is_held_to_the_judges_print` | that test |
| V22 | E2W's vertical lines are at the part's `change`, frame 131,072, and at its one reset after the change, frame 196,608; the set named before the run is the whitening learner's at t = 43 | READ | `docs/studies/e2w/ew-e2w-part.json`: `change`, `resets`, `named` | the part |
| V23 | E3W's dashed line is the parts' `pfa`, 0.01; at MPP the three detectors found 1,334, 1,334 and 1,342 of 102,400 | READ | the four parts' `pfa` and `models.<model>.found`; the judge's station lines | the parts |
| V24 | Under v1.1's card records, 298 runs were compared with the model's run of the same case and 0 differed; day by day, D1 to D11: 4, 24, 40, 41, 51, 46, 10, 12, 11, 11, 48 | COMPUTED | `viz/figures.py`, `card_v11`'s rule; counted again by a simpler rule in `test_viz2_card_counts_agree_with_the_day_table_where_it_prints_one` | an output with a run's line in no shape, which the figure refuses |
| V25 | Where CARD-v11.md's day table prints a day's run count, it is the figure's: D5 51, D8 12, D11 48 | MEASURED | `test_viz2_card_counts_agree_with_the_day_table_where_it_prints_one` | that test |
| V26 | VIZ2's named controls each fail as named, on copies: a record changed by one count, and a figure edited by hand, for each of its three figures; a station's reading changed in E3W's judge's output; a line in no run's shape; a digit, and a label not in the table, in the diagram; an image link to no figure, reported by `links` | MEASURED | `python -m pytest tests/test_viz2_figures.py tests/test_viz2_diagram.py tests/test_viz2_readme.py -k control` | those tests |
| V27 | Runs are the card figure's unit: the judges print a count of records for some forms only, not for E2K's, E2W's and E3W's runs, the timed generations or the flips | READ | the 25 judges' outputs under `docs/studies/r10-records/` | an output that prints records for every run |
| V28 | E3W's y axis linear from 0 to 1; E2W's two lines labelled in words; the diagram written by hand, outside this folder | DECISION | the lead's ruling, 2026-12-16 16:15, VIZ2's `lead.md` | that ledger |
