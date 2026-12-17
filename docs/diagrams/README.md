# The diagrams

Drawn figures: structure, not results. Each is written by hand as a fixed SVG, unlike the figures of [docs/figures/](../figures/README.md), which `viz/` makes from committed records. Parcel VIZ2, 2026-12-16, on the lead's ruling of that day (Q5).

## How a run goes through the card

![How a run goes through the card](chain.svg)

- **Shows:** the host, the card, and what passes between them and between the card's blocks in one run, and the judge that compares the card's score words with the reference model's run after the run.
- **Rests on:** the design pages named for each label in the table below, and nothing else.
- **Authority:** none. It shows how the parts are wired and where the comparison is made, not that any part is correct; bit identity rests on the model, and sensitivity on `stats/` ([D0](../studies/D0-rough-design.md), section 2).
- **Does not show:**
  - a number of any kind, a clock, a size or a count;
  - a machine's or an image's name;
  - the register map;
  - the sample formats;
  - the learner's reset;
  - the kernel's refusals.
- **What its test holds, and what it does not** (`tests/test_viz2_diagram.py`):
  - It holds: the bytes (ASCII, LF, no CR), the XML, the dark rule, no digit in any label, every label in this table and every row of the table on the diagram, and that each row's pages exist.
  - It does not hold: the geometry, which way an arrow points, which label sits in which box or on which arrow, or whether a page says what its row says it says. Those are held by a verifier's reading, not by the gate.
- **The scorer of D0's section 4 is not on the card.** It has no RTL; the card's records are raw score words, and any counting is the host's ([R4's plan](../plans/R4-card-e0-and-drift.md), row L16). The brief put it on the card. The lead's ruling of 2026-12-16 16:15, Q1, put the counting in the host's box.
- **Where the comparison is made.** On a card day each run's score words are copied back, checked by SHA-256 and judged, and the judge compares them with the model's run of the same case, worked before the day ([CARD-v11.md](../studies/CARD-v11.md), its method; `hw/card/card.py`, its docstring: "Every expectation is the model's", and `compare` prints IDENTICAL or DIFFERENT). The host library drives the run and does not compare.

### Every label, and the page it rests on

`tests/test_viz2_diagram.py` holds:
- that every text of `chain.svg` is a label in this table, and every label here is a text of `chain.svg`;
- that no label holds a digit;
- that each row names a page that exists.

| label | box or arrow | rests on |
|---|---|---|
| `How a run goes through the card` | the title | this page |
| `Structure, not a result: each box and arrow rests on a design page named in this folder's README.` | the subtitle | this page |
| `host` | the host | [host.md](../host/host.md), sections 1 and 2 |
| `the host library` | the host | [host.md](../host/host.md), section 1 |
| `names the commit,` | the host | [learn.md](../rtl/learn.md), section 2: "then the host commits through the core's own commit"; [host.md](../host/host.md), section 3 (`commit`, `swap`; `lrn_commit`) |
| `which swaps the shadow in` | the host | [krnl-learn.md](../rtl/krnl-learn.md), section 3 (the commit); [host.md](../host/host.md), section 3 (`swap`) |
| `counts crossings of` | the host | [R4's plan](../plans/R4-card-e0-and-drift.md), row L16; [conventions.md](../model/conventions.md), (c) |
| `the score words` | the host; the arrow from the host to the judge | [R4's plan](../plans/R4-card-e0-and-drift.md), row L16; [CARD-v11.md](../studies/CARD-v11.md), the day's rule |
| `a judge, after the run` | the judge | [CARD-v11.md](../studies/CARD-v11.md), the day's rule: each run "copied back, checked by SHA-256, judged" |
| `compares the score words,` | the judge | [CARD-v11.md](../studies/CARD-v11.md); `hw/card/card.py`, `compare` |
| `word for word, with the` | the judge | [CARD-v11.md](../studies/CARD-v11.md); `hw/card/card.py`, its docstring |
| `reference model's run` | the judge | [host.md](../host/host.md), "What a pass is evidence of"; `hw/card/card.py`, its docstring |
| `of the same case,` | the judge | `hw/card/card.py`, its docstring ("Every expectation is the model's") |
| `worked in advance` | the judge | `hw/card/card.py`, its docstring (`cases`, "the five cases beside the model"); [CARD-v11.md](../studies/CARD-v11.md) |
| `the card` | the card | [krnl.md](../rtl/krnl.md), section 1 |
| `register port` | the card | [krnl.md](../rtl/krnl.md), section 1, "The register port" |
| `the card's` | the card's memory | [krnl.md](../rtl/krnl.md), section 1, "The memory path" |
| `memory` | the card's memory | [krnl.md](../rtl/krnl.md), section 1; [rtlr.md](../rtl/rtlr.md) |
| `(HBM)` | the card's memory | [rtlr.md](../rtl/rtlr.md), section 1 |
| `replay of a recording` | the replay | [rtlr.md](../rtl/rtlr.md), its opening and section 1 |
| `noise source` | the noise source | [krnl.md](../rtl/krnl.md), section 1, "The chain" |
| `injector: adds known pulses` | the injector | [krnl.md](../rtl/krnl.md), section 1; [conventions.md](../model/conventions.md), (a) |
| `detector core:` | the detector core | [krnl.md](../rtl/krnl.md), section 1; [conventions.md](../model/conventions.md), (b) |
| `filter bank and head` | the detector core | [D0](../studies/D0-rough-design.md), section 4, "Detector core"; [conventions.md](../model/conventions.md), (d) |
| `weight store: active and shadow` | the weight store | [krnl-learn.md](../rtl/krnl-learn.md), section 3 (the shadow's writes and the commit); [D0](../studies/D0-rough-design.md), section 4, "Weight store" |
| `learner,` | the learner | [krnl-learn.md](../rtl/krnl-learn.md), sections 1 and 3 |
| `which whitens` | the learner | [rtlw.md](../rtl/rtlw.md), its opening |
| `registers and` | the arrow from the host to the register port | [host.md](../host/host.md), section 2; [krnl.md](../rtl/krnl.md), section 1 |
| `weights, over PCIe` | the same arrow | [host.md](../host/host.md), section 2, and limit 6, which names PCIe in a backend call's path; [krnl.md](../rtl/krnl.md), section 1 |
| `a recording` | the arrow from the host to the card's memory | [rtlr.md](../rtl/rtlr.md), its opening: the recording's payload is in the buffer the kernel reads |
| `score words, read` | the arrow from the card's memory to the host | [host.md](../host/host.md), section 2 (`Fetch`) |
| `back over PCIe` | the same arrow | [host.md](../host/host.md), section 2 (`Fetch`), and limit 6, which names PCIe in a backend call's path |
| `its frames` | the arrow from the card's memory to the replay | [rtlr.md](../rtl/rtlr.md), section 1 |
| `frames, one or the other` | the arrows from the replay and the noise source to the injector | [rtlr.md](../rtl/rtlr.md), its opening: the replay "offers its frames where the source's go" |
| `frames with pulses` | the arrow from the injector to the detector core | [krnl.md](../rtl/krnl.md), section 1; [conventions.md](../model/conventions.md), (a) |
| `where each pulse is;` | the arrow from the injector to the learner | [krnl-learn.md](../rtl/krnl-learn.md), section 3: "Its truth is the injector's `view_push` and `view_index`" |
| `never to the core` | the same arrow | [krnl.md](../rtl/krnl.md), section 1: "the injector's truth rows never reach the core's register port" |
| `the frames` | the arrow from the detector core to the learner | [krnl-learn.md](../rtl/krnl-learn.md), section 3: "Its frames are the core's own wires" |
| `it reads` | the same arrow | [krnl-learn.md](../rtl/krnl-learn.md), section 3 |
| `new weights,` | the arrow from the learner to the weight store | [krnl-learn.md](../rtl/krnl-learn.md), section 3: the core's port carries the learner's write |
| `to the shadow` | the same arrow | [learn.md](../rtl/learn.md), section 2, the update: "written with a head weight of 1 into the core's shadow"; the learner does not swap |
| `a score word` | the arrow from the detector core to the card's memory | [krnl.md](../rtl/krnl.md), sections 1 and 2 |
| `every frame` | the same arrow | [conventions.md](../model/conventions.md), (b): a score record's index is the newest sample's; [krnl.md](../rtl/krnl.md), section 1 |

## Changing a diagram

Edit the SVG by hand, as ASCII with LF line ends, in the theme of `viz/svg.py`: its light colours as presentation attributes, and its dark rule, word for word, in the `<style>`. Then put every new or changed label in the table with the page it rests on, and run `python -m pytest tests/test_viz2_diagram.py`.
