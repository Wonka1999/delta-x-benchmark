#!/usr/bin/env python3
"""Typed readers and interval arithmetic for the deterministic scorer.

Every reader returns the value or `None`. None of them raises, and none of them coerces a
string into a number: v2.2 §3's **Typed fields** paragraph says a number written as a string
is read as absent, and this module is where that sentence is enforced. A rule that cannot
find the type it needs reports `undetermined` rather than scoring zero -- the difference
between "the submission answered wrongly" and "the submission did not answer in a shape this
scorer can read" is the whole measurement, and collapsing the two would hide it.
"""

UNDETERMINED = "undetermined"


def num(x):
    """A real number, or None. Booleans are not numbers and strings are not numbers."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    return float(x)


def integer(x):
    """An integer, or None. 378.0 is an integer; "378" is not."""
    if isinstance(x, bool):
        return None
    if isinstance(x, int):
        return x
    if isinstance(x, float) and x == int(x):
        return int(x)
    return None


def text(x):
    """A non-empty string, stripped, or None."""
    if not isinstance(x, str):
        return None
    s = x.strip()
    return s or None


def boolean(x):
    return x if isinstance(x, bool) else None


def one_of(x, allowed):
    """A string from a closed set, or None. The set is the brief's; membership is exact."""
    s = text(x)
    return s if s is not None and s in allowed else None


def records(obj):
    """Every artifact is a top-level array of id-bearing records; a lone object is one record."""
    if isinstance(obj, list):
        return [r for r in obj if isinstance(r, dict)]
    if isinstance(obj, dict):
        return [obj]
    return []


def get(rec, *path):
    """Walk a dotted path through nested dicts, returning None rather than raising."""
    cur = rec
    for k in path:
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def span_of(rec, *path):
    """(start, end) as integers, or None. A span written as one string is not a span."""
    s = get(rec, *path) if path else rec
    if not isinstance(s, dict):
        return None
    a, b = integer(s.get("start")), integer(s.get("end"))
    if a is None or b is None:
        return None
    return (a, b) if a <= b else (b, a)


def width(span):
    return span[1] - span[0] + 1


def overlap(a, b):
    """Residues shared by two inclusive 1-based spans."""
    if a is None or b is None:
        return 0
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return max(0, hi - lo + 1)


def overlap_fraction(a, b):
    """Overlap as a fraction of the shorter span -- the v2.2 definition of 'recovers'."""
    if a is None or b is None:
        return 0.0
    shorter = min(width(a), width(b))
    return overlap(a, b) / shorter if shorter else 0.0


def endpoints_within(claimed, answer, tol):
    """Both endpoints within tolerance, each scored separately, as DX03 section 4 states."""
    if claimed is None or answer is None:
        return False
    return abs(claimed[0] - answer[0]) <= tol and abs(claimed[1] - answer[1]) <= tol


def matches_any_span(claimed, answer_record, frame, tol):
    """True if the claimed span is within tolerance of either extent the key records.

    A frozen answer may carry two extents, and a submission reporting either is scored the
    same. Which two, and why both are accepted, is an adjudication question and lives in the
    grading documents; this function only compares endpoints.
    """
    f = answer_record.get(frame) or {}
    full = (integer(f.get("start")), integer(f.get("end")))
    core = (integer(f.get("core_start")), integer(f.get("core_end")))
    for cand in (full, core):
        if cand[0] is not None and cand[1] is not None and endpoints_within(claimed, cand, tol):
            return True
    return False


def floor_to(x, step):
    """Round down to the nearest step. 7.9 at 0.5 is 7.5, not 8.0."""
    return (int(x / step) * step) if x >= 0 else -(int((-x + step - 1e-9) / step) * step)


def has_content(x):
    """Non-empty evidence of any shape.

    `evidence` is evidence. Requiring it to be a *string* scored an object of measured
    numbers as nothing, which is the wrong way round: numbers are better evidence than prose.
    A rule asking "did they attach something" must not also decide what shape it comes in.
    """
    if x is None or isinstance(x, bool):
        return False
    if isinstance(x, str):
        return bool(x.strip())
    if isinstance(x, (list, dict)):
        return len(x) > 0
    return True


def executable_name(x):
    """A bare executable token, or None.

    The denominator of DX02.I1 is "one named executable program". A `tool` field reading
    `"none -- arithmetic over the S1 alignment"` is a sentence saying no program is used, and
    counting it inflated the denominator from 6 to 7 and cost a real program its share.
    """
    s = text(x)
    if s is None or len(s.split()) != 1:
        return None
    return None if s.lower().strip('-.') in ('none', 'na', 'n/a', '') else s
