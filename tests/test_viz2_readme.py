"""Parcel VIZ2: the README's section "At a glance", and the `links` stage's hold on its images.

- The section is there once, after the opening paragraphs and before "## v1.1: what it claims".
- It shows 3 to 6 images, each a relative link to a committed figure or diagram, each followed by a
  caption; every caption but the diagram's names its authority, and the diagram's says it shows
  structure, not a result.
- The brief's named control: an image link to a figure that does not exist is reported by the gate's
  own `links` check (`tools/check_tree.check_links`). Shown on a copy: a scratch repository holding the
  section alone and stand-ins for what it links to, first clean, then with one image's target renamed.

What this does not hold: the captions' words and figures. A caption that misstates a percentage, a
count or a reading passes here, and passes the `links` stage. Each caption is held by a verifier's
reading against the figure's section in docs/figures/README.md and its records, not by the gate.
"""
import importlib.util
import os
import re
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("viz2_check_tree", os.path.join(ROOT, "tools", "check_tree.py"))
check_tree = importlib.util.module_from_spec(_spec)       # the gate's own `links` check, loaded by its path
_spec.loader.exec_module(check_tree)

IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
HEAD = "## At a glance\n"
NEXT = "## v1.1: what it claims\n"


def readme():
    return open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()


def section(text):
    start = text.index(HEAD)
    return text[start:text.index(NEXT)]


def test_viz2_the_section_is_once_and_in_its_place():
    text = readme()
    assert text.count(HEAD) == 1
    start = text.index(HEAD)
    assert start < text.index(NEXT)
    assert text.index("\n## ") == start - 1           # the first heading after the title: after the opening
    assert text.index("The name is the thing it listens for") < start


def test_viz2_the_section_shows_three_to_six_images_each_captioned():
    body = section(readme())
    images = IMAGE.findall(body)
    assert 3 <= len(images) <= 6
    for target in images:
        assert not re.match(r"[a-z]+:", target) and not target.startswith("/")
        assert os.path.isfile(os.path.join(ROOT, *target.split("/"))), target
    paragraphs = [p for p in body.split("\n\n")[1:] if p.strip()]
    assert len(paragraphs) == 2 * len(images)
    for image, caption in zip(paragraphs[0::2], paragraphs[1::2]):
        assert IMAGE.fullmatch(image.strip()), image
        if "docs/diagrams/" in image:
            assert "structure, not a result" in caption
        else:
            assert re.search(r"Authority: the (model|statistics|definition)", caption), caption
    assert "the card shows" not in body.lower()


def scratch_copy(tmp, body):
    """A repository holding the section as its README, with a stand-in at each target it links to."""
    if subprocess.run(["git", "init", "-q", tmp]).returncode != 0:
        raise AssertionError("git init failed in %s" % tmp)
    with open(os.path.join(tmp, "README.md"), "w", encoding="utf-8", newline="") as f:
        f.write(body)
    for target in IMAGE.findall(body) + LINK.findall(body):
        dst = os.path.join(tmp, *target.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if target.endswith(".md"):
            open(dst, "w").close()               # a stand-in: the real page's own links are not this check's
        else:
            shutil.copy2(os.path.join(ROOT, *target.split("/")), dst)


def test_viz2_control_an_image_link_to_no_figure_is_caught_by_links(tmp_path):
    body = section(readme())
    clean = str(tmp_path / "clean")
    scratch_copy(clean, body)
    findings, count, _ok = check_tree.check_links(clean)
    assert findings == [] and count == len(IMAGE.findall(body)) + len(LINK.findall(body))
    planted = str(tmp_path / "planted")
    scratch_copy(planted, body)
    with open(os.path.join(planted, "README.md"), "w", encoding="utf-8", newline="") as f:
        f.write(body.replace("](docs/figures/e3w-stations.svg)", "](docs/figures/e3w-station.svg)"))
    findings, _count, _ok = check_tree.check_links(planted)
    print(findings)
    assert [(f[0], f[2]) for f in findings] == [
        ("README.md", "link target is not a committable file, in this spelling: docs/figures/e3w-station.svg")]
