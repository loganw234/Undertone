"""Parcel VIZ2: the drawn diagram, docs/diagrams/chain.svg, is held to its README's table of labels.

What `diagram_findings` holds, each a finding when it fails:
- the file is printable ASCII with LF line ends and no CR byte, and parses as XML;
- it carries `viz/svg.py`'s dark rule word for word, built here from `viz.svg.DARK`, and its light
  background from `viz.svg.LIGHT`;
- no text of it (the title and every <text>) holds a digit: the diagram states no number;
- every text is a label of the README's table, and every label of the table is a text;
- every row of the table names a page: "this page", a link whose target exists, or a file named in
  code that exists.

The controls, each on a copy of the text: a digit put in a label is caught, and so is a label not in
the table. What this cannot see: whether a label says what its page says; the geometry; which way an
arrow points; and which label sits in which box or on which arrow. Those are the reader's, and the
verifier's (docs/diagrams/README.md, "What its test holds, and what it does not").
"""
import os
import re
import xml.etree.ElementTree as ET

from viz import svg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAGRAM = "docs/diagrams/chain.svg"
DOC = "docs/diagrams/README.md"
NS = "{http://www.w3.org/2000/svg}"
ROW = re.compile(r"\| `([^`]+)` \| ([^|]+) \| ([^|]+) \|")
LINK = re.compile(r"\]\(([^)\s]+)\)")
CODE_FILE = re.compile(r"`([a-z_/]+\.[a-z]+)`")


def read(rel):
    with open(os.path.join(ROOT, *rel.split("/")), "rb") as f:
        return f.read()


def dark_rule():
    d = svg.DARK
    return ("<style>@media (prefers-color-scheme: dark){.bg{fill:%s}.ink{fill:%s}.muted{fill:%s}.grid{stroke:%s}"
            ".axis{stroke:%s}}</style>" % (d["bg"], d["ink"], d["muted"], d["grid"], d["ink"]))


def table(doc):
    """{label: the row's page cell} from the README's table of labels."""
    rows = {}
    for line in doc.split("\n"):
        m = ROW.fullmatch(line)
        if m:
            rows[m.group(1)] = m.group(3)
    return rows


def texts(root):
    return [root.find(NS + "title").text] + [t.text for t in root.iter(NS + "text")]


def diagram_findings(data, doc, doc_dir=os.path.join(ROOT, "docs", "diagrams")):
    out = []
    if b"\r" in data:
        out.append("a CR byte")
    if any(not (32 <= b <= 126 or b == 10) for b in data):
        out.append("a byte that is not printable ASCII or LF")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        return out + ["does not parse as XML: %s" % e]
    text = data.decode("ascii", "replace")
    if dark_rule() not in text:
        out.append("no dark rule, word for word viz/svg.py's")
    bg = [r for r in root.iter(NS + "rect") if r.get("class") == "bg"]
    if len(bg) != 1 or bg[0].get("fill") != svg.LIGHT["bg"]:
        out.append("no light background in viz/svg.py's colour")
    labels = texts(root)
    rows = table(doc)
    for s in labels:
        if s is None or re.search(r"[0-9]", s):
            out.append("a digit in a label: %r" % s)
        if s not in rows:
            out.append("a label not in the README's table: %r" % s)
    for s in rows:
        if s not in labels:
            out.append("a row of the table that is no label of the diagram: %r" % s)
    for s, cell in rows.items():
        targets = [t for t in LINK.findall(cell)]
        files = CODE_FILE.findall(cell)
        ok = cell.strip() == "this page" or any(
            os.path.isfile(os.path.normpath(os.path.join(doc_dir, t.split("#")[0]))) for t in targets) or any(
            os.path.isfile(os.path.join(ROOT, *f.split("/"))) for f in files)
        if not ok:
            out.append("the row %r names no page that exists" % s)
    return out


def test_viz2_diagram_holds_to_its_table():
    found = diagram_findings(read(DIAGRAM), read(DOC).decode("utf-8"))
    assert found == [], found


def test_viz2_diagram_has_the_boxes_and_arrows_of_the_design():
    root = ET.fromstring(read(DIAGRAM))
    boxes = [g.get("data-box") for g in root.iter(NS + "g") if g.get("data-box")]
    arrows = [g.get("data-arrow") for g in root.iter(NS + "g") if g.get("data-arrow")]
    assert boxes == ["host", "judge", "card", "register-port", "memory", "replay", "source", "injector", "core",
                     "weight-store", "learner"]
    assert arrows == ["host-to-registers", "host-to-memory", "memory-to-host", "host-to-judge", "memory-to-replay",
                      "frames-to-injector", "injector-to-core", "injector-to-learner", "core-to-learner",
                      "learner-to-weights", "core-to-memory"]
    assert not [t for t in texts(root) if "scorer" in t], "the card has no scorer (R4's plan, L16)"


def test_viz2_control_a_digit_in_a_label_is_caught():
    data = read(DIAGRAM).replace(b">noise source<", b">noise source 2<")
    found = diagram_findings(data, read(DOC).decode("utf-8"))
    print(found)
    assert "a digit in a label: 'noise source 2'" in found


def test_viz2_control_a_label_not_in_the_table_is_caught():
    data = read(DIAGRAM).replace(b">noise source<", b">noise generator<")
    found = diagram_findings(data, read(DOC).decode("utf-8"))
    print(found)
    assert found == ["a label not in the README's table: 'noise generator'",
                     "a row of the table that is no label of the diagram: 'noise source'"]


def test_viz2_control_a_row_with_no_page_is_caught():
    doc = read(DOC).decode("utf-8").replace("| `noise source` | the noise source | [krnl.md](../rtl/krnl.md), section 1, "
                                            "\"The chain\" |", "| `noise source` | the noise source | nowhere |")
    found = diagram_findings(read(DIAGRAM), doc)
    print(found)
    assert found == ["the row 'noise source' names no page that exists"]


def test_viz2_control_the_dark_rule_and_a_cr_byte_are_caught():
    data = read(DIAGRAM).replace(b".muted{fill:#9198a1}", b".muted{fill:#9198a2}").replace(b"</svg>\n", b"</svg>\r\n")
    found = diagram_findings(data, read(DOC).decode("utf-8"))
    print(found)
    assert "a CR byte" in found and "no dark rule, word for word viz/svg.py's" in found
