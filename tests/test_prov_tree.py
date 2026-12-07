"""D0's gate "provenance", part B: a recorded manifest's commit is the tree its build hashed.

A manifest's `commit` is the build script's word (hw/build.sh copies BUILD_COMMIT, which the box's script writes
beside the export) and its `tree_sha256` is hw/manifest.py's hash of the tree the build ran in. Nothing on the box
holds one against the other (hw/build.sh: "whether the exported tree is the commit it names"). Here each manifest the
box wrote, copied whole into vectors/prov/, is judged by this file's own code: the rule of tree_hash, recomputed over
the files of `git archive <commit> rtl hw spec` (the box's export is that command's tar), must give the manifest's
tree_sha256. One that does not is refused TREE-NOT-COMMIT, this file's name for it, as MANIFEST-HASH is the build
tool's.

  manifest-l-r1.txt          9bd2915, round 7's card image                           agrees
  manifest-e67967d.txt       e67967d, the learner's image on round 5's and 6's days  agrees
  manifest-9bf71d7.txt       9bf71d7, round 5's link with the learner in SLR1        agrees
  manifest-d-split-full.txt  f437835, round 6's full link of the split               TREE-NOT-COMMIT: its build's Python
                             wrote hw/__pycache__/judge_place.cpython-312.pyc into the tree it hashed (docs/rtl/build.md,
                             B26: the clean tree 1c2e183a..., the manifest 7f90d5e9...), mended in round 6

The gate's functions, g7 and the_rule_is_the_writers, are called by the gate's test with the records and the rule as
they are, and by the control with each broken one way.

Its dependency: git, and each commit in this clone's history. A commit that is not there (a shallow clone) skips the
test by name, PROV-NO-HISTORY: the gate's verdict line counts it, and --require-all fails on it (the lead's ruling,
2026-12-02 08:13). A git that cannot export a commit it has is refused by name, GIT-ARCHIVE-FAILED.

WHAT IT CANNOT SEE. The image: the commit is held against the tree the build hashed, never against the bitstream,
which carries no commit (l-r1's "User Added Key Value Pairs" are empty). A build that ran on the right tree and then
wrote into it shows as not its commit, as f437835's did: the record's fault, not the commit's. A manifest written by
hand whose commit and tree hash agree with each other is not seen. Profiles: a manifest of round 8 or earlier, as each
recorded here is, names none; from round 9 hw/build.sh has the writer name one (docs/rtl/s24b.md), which this file
does not read.
"""
import functools
import hashlib
import io
import os
import subprocess
import sys
import tarfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
import manifest  # noqa: E402   only to show that the rule recomputed here is its tree_hash's; never to judge

PROV = os.path.join(ROOT, "vectors", "prov")
TOPS = ("rtl", "hw", "spec")
AGREE = ("manifest-l-r1.txt", "manifest-e67967d.txt", "manifest-9bf71d7.txt")
BYTECODE = "manifest-d-split-full.txt"
CLEAN_F437835 = "1c2e183a"          # docs/rtl/build.md, B26: tree_hash of a clean extract of f437835 (BLD, MEASURED)
RECORDED_F437835 = "7f90d5e9"       # hw/manifest.py's tree_hash docstring: what the box's manifests of f437835 say
NOT_COMMIT = "TREE-NOT-COMMIT: the tree of %s is %s; the manifest's tree_sha256 is %s"


def recorded(name):
    """The first value of each key of a manifest in vectors/prov/."""
    out = {}
    with open(os.path.join(PROV, name), encoding="utf-8") as f:
        for line in f.read().splitlines():
            if ": " in line:
                k, v = line.split(": ", 1)
                out.setdefault(k, v)
    return out


def records():
    return {name: recorded(name) for name in AGREE + (BYTECODE,)}


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, timeout=120)


@functools.lru_cache(maxsize=None)
def exported(commit, tops=TOPS):
    """((path, bytes), ...) of every file of `git archive <commit> <tops>`; skips by name when the commit is not in
    this clone's history."""
    if git("cat-file", "-e", commit + "^{commit}").returncode != 0:
        pytest.skip("PROV-NO-HISTORY: the commit %s is not in this clone's history" % commit)
    r = git("archive", "--format=tar", commit, *tops)
    if r.returncode != 0:
        raise RuntimeError("GIT-ARCHIVE-FAILED: %s %s: %s" % (commit, tops, r.stderr.decode(errors="replace")))
    files = []
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as t:
        for member in t.getmembers():
            if member.isfile():
                files.append((member.name, t.extractfile(member).read()))
            elif not member.isdir():
                raise RuntimeError("GIT-ARCHIVE-FAILED: %s holds %s, neither a file nor a folder" % (commit, member.name))
    if not files:
        raise RuntimeError("GIT-ARCHIVE-FAILED: no file under %s at %s" % (tops, commit))
    return tuple(files)


def rule(files):
    """tree_hash's rule, by this file's own code: SHA-256 over each file, its path, a zero byte, its bytes, a zero
    byte, sorted by path; any path in a __pycache__ folder or ending .pyc left out."""
    h = hashlib.sha256()
    for path, data in sorted(f for f in files if "__pycache__" not in f[0].split("/") and not f[0].endswith(".pyc")):
        h.update(path.encode() + b"\0" + data + b"\0")
    return h.hexdigest()


def tree_of(commit, tops=TOPS, rule=rule):
    return rule(exported(commit, tops))


def judged(fields, recompute=tree_of):
    """None when the manifest's tree_sha256 is the tree of the commit it names, else TREE-NOT-COMMIT with both."""
    commit, said = fields.get("commit"), fields.get("tree_sha256")
    if not commit or not said:
        return "TREE-NOT-COMMIT: the manifest names the commit %s and the tree %s" % (commit, said)
    got = recompute(commit)
    return None if got == said else NOT_COMMIT % (commit, got, said)


# ---------------------------------------------------------------- the gate's functions

def g7(recs, judge=judged, recompute=tree_of):
    """Each record of AGREE is the tree of its commit; d-split-full's is not, and is refused naming its commit's
    tree, which is B26's clean one, and its own, which is the one with bytecode in it."""
    assert [judge(recs[n], recompute) for n in AGREE] == [None] * len(AGREE)
    f = recs[BYTECODE]
    clean = recompute(f["commit"])
    assert judge(f, recompute) == NOT_COMMIT % (f["commit"], clean, f["tree_sha256"])
    assert (clean[:8], f["tree_sha256"][:8]) == (CLEAN_F437835, RECORDED_F437835)


def the_rule_is_the_writers(where, rule=rule):
    """On a tree with bytecode in it and a file outside rtl/, hw/ and spec/, this file's rule and hw/manifest.py's
    tree_hash give one hash; one byte of a source moves both, alike."""
    for top in TOPS:
        os.makedirs(os.path.join(where, top, "sub"))
        with open(os.path.join(where, top, "sub", "a.txt"), "wb") as f:
            f.write(("%s\n" % top).encode())
    os.makedirs(os.path.join(where, "hw", "__pycache__"))
    for p in (("hw", "__pycache__", "judge_place.cpython-312.pyc"), ("spec", "constants.cpython-312.pyc")):
        with open(os.path.join(where, *p), "wb") as f:
            f.write(b"\x00bytecode")
    os.makedirs(os.path.join(where, "docs"))
    with open(os.path.join(where, "docs", "b.txt"), "wb") as f:
        f.write(b"not hashed\n")

    def on_disk():
        out = []
        for top in TOPS:
            for base, _dirs, names in os.walk(os.path.join(where, top)):
                for n in names:
                    with open(os.path.join(base, n), "rb") as f:
                        out.append((os.path.relpath(os.path.join(base, n), where).replace(os.sep, "/"), f.read()))
        return out

    before = (rule(on_disk()), manifest.tree_hash(where))
    with open(os.path.join(where, "rtl", "sub", "a.txt"), "wb") as f:
        f.write(b"rtl!\n")
    after = (rule(on_disk()), manifest.tree_hash(where))
    assert before[0] == before[1] and after[0] == after[1] != before[1], (before, after)


# ---------------------------------------------------------------- the gate

def test_gate_provenance__a_recorded_manifests_commit_is_the_tree_its_build_hashed(tmp_path):
    the_rule_is_the_writers(str(tmp_path))
    g7(records())


# ---------------------------------------------------------------- its control

def caught(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except AssertionError:
        return True
    return False


def test_control_provenance__a_recorded_manifest_with_its_commit_written_by_hand_is_caught(tmp_path):
    """Each record broken one way, and the judge or its rule broken one way: g7 or the_rule_is_the_writers catches
    each, and the records and rule as they are pass both."""
    recs = records()
    assert not caught(g7, recs) and not caught(the_rule_is_the_writers, str(tmp_path / "as-is"))
    planted = []
    for name in AGREE:
        other = AGREE[(AGREE.index(name) + 1) % len(AGREE)]
        planted.append(("%s with %s's commit" % (name, other), dict(recs, **{name: dict(recs[name],
                                                                                      commit=recs[other]["commit"])})))
        for gone in ("commit", "tree_sha256"):
            planted.append(("%s with no %s" % (name, gone),
                            dict(recs, **{name: {k: v for k, v in recs[name].items() if k != gone}})))
    f = recs[BYTECODE]
    planted.append(("d-split-full mended by hand", dict(recs, **{BYTECODE: dict(f, tree_sha256=tree_of(f["commit"]))})))
    planted.append(("d-split-full with another tree", dict(recs, **{BYTECODE: dict(f, tree_sha256="0" * 64)})))
    missed = [what for what, recs_planted in planted if not caught(g7, recs_planted)]
    judges = [("a judge that accepts everything", dict(judge=lambda fields, recompute: None))]
    judges += [("a rule without %s/" % top, dict(recompute=lambda c, top=top: tree_of(c, tuple(t for t in TOPS
                                                                                                if t != top))))
               for top in TOPS]
    missed += [what for what, kw in judges if not caught(g7, recs, **kw)]
    rules = [("a rule that keeps bytecode", lambda files: hashlib.sha256(b"".join(
                 p.encode() + b"\0" + d + b"\0" for p, d in sorted(files))).hexdigest()),
             ("a rule without the zero bytes", lambda files: hashlib.sha256(b"".join(
                 p.encode() + d for p, d in sorted(files) if "__pycache__" not in p and not p.endswith(".pyc")
             )).hexdigest())]
    missed += [what for i, (what, r) in enumerate(rules)
               if not caught(the_rule_is_the_writers, str(tmp_path / ("rule-%d" % i)), rule=r)]
    print("planted %d, missed: %s" % (len(planted) + len(judges) + len(rules), missed or "none"))
    assert missed == [], missed
