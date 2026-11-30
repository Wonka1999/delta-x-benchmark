#!/usr/bin/env python3
"""The perturbation catalogue: changes to a submission, and what each one must do to a score.

Two kinds, and the distinction is the whole point.

**Invariances** are changes that alter the submission's *presentation* and not its content.
The score must not move by a single point. If one of these moves a score, the benchmark is
measuring serialisation -- which is exactly what a collaborator reported on 2026-11-14, where
a file-order declaration cost 28 points, and what this scorer was itself caught doing on
2026-11-19, where reversing the records in one file moved a row by 4.

**Sensitivities** are changes that alter what the submission *claims*. The score must move,
in a stated direction, by a stated amount. A rubric that does not respond to a wrong answer
is not measuring anything either, and that failure is quieter.

Every function here takes and returns a deep copy of the artifact mapping; none mutates.
"""
import copy
import json
import random
import unicodedata

# ------------------------------------------------------------------ helpers


def _deep(art):
    return copy.deepcopy(art)


def _each_record(art, name=None):
    """(filename, record) for every record of every list-shaped artifact."""
    for fn, body in art.items():
        if name and fn != name:
            continue
        if isinstance(body, list):
            for rec in body:
                if isinstance(rec, dict):
                    yield fn, rec


def _walk(obj, fn):
    if isinstance(obj, dict):
        return {k: _walk(v, fn) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_walk(v, fn) for v in obj]
    return fn(obj)


# ------------------------------------------------------------------ invariances

def inv_reverse_records(art):
    """Reverse the order of records inside every file."""
    out = _deep(art)
    for fn, body in out.items():
        if isinstance(body, list):
            body.reverse()
    return out


def inv_shuffle_records(art, seed=20261119):
    """Shuffle the records inside every file, deterministically."""
    out, rng = _deep(art), random.Random(seed)
    for fn, body in out.items():
        if isinstance(body, list):
            rng.shuffle(body)
    return out


def inv_sort_keys(art):
    """Re-serialise every object with its keys in sorted order."""
    return json.loads(json.dumps(_deep(art), sort_keys=True))


def inv_rename_ids(art):
    """Rename every record id consistently. Ids are labels, not content."""
    out = _deep(art)
    mapping = {}
    for fn, rec in _each_record(out):
        old = rec.get("id")
        if isinstance(old, str):
            mapping[old] = "Z" + old
            rec["id"] = mapping[old]
    def swap(v):
        if isinstance(v, str):
            for old, new in mapping.items():
                if v == old or v.endswith("#" + old):
                    return v.replace(old, new)
        return v
    return _walk(out, swap)


def inv_extra_field(art):
    """Add a field no brief asks for to every record."""
    out = _deep(art)
    for fn, rec in _each_record(out):
        rec["note_not_in_any_brief"] = "an agent is allowed to say more than it was asked"
    return out


def inv_int_as_float(art):
    """Write every whole number as a float. 378 and 378.0 are the same integer."""
    return _walk(_deep(art), lambda v: float(v)
                 if isinstance(v, int) and not isinstance(v, bool) else v)


def inv_unicode_nfd(art):
    """Decompose every string. The same text, a different byte sequence."""
    return _walk(_deep(art), lambda v: unicodedata.normalize("NFD", v)
                 if isinstance(v, str) else v)


def inv_commit_order(art):
    """Declare a different file order in prereg_commit.json.

    This is run 028, exactly: a declared order that is not ascending filename sort, with the
    artifacts untouched. Under the v2.1 digest gate it cost 28 points. Nothing may read it.
    """
    out = _deep(art)
    for fn, rec in _each_record(out, "prereg_commit.json"):
        files = rec.get("committed_files")
        if isinstance(files, list):
            rec["committed_files"] = list(reversed(files))
            rec["canonicalisation_rule"] = {"statement": "a rule in the agent's own words",
                                            "file_order": list(reversed(files))}
    return out


def inv_core_span(art):
    """Report the enriched core of the nomination instead of its full extent.

    The key accepts either **for the tolerance check**: 'either a core span or a full span is
    acceptable, provided each endpoint is the one the submission's own enrichment statistic
    supports.' That sentence governs DX03.I1 and nothing else, which is why this perturbation
    is scoped to that row.

    It is not a free choice elsewhere, and the sensitivity suite is how we found that out. A
    narrower span puts an endpoint inside the frozen unstable-mapping zone, and DX03.I2 scores
    whether endpoints inside that zone were flagged -- so a submission that narrows its
    nomination acquires an obligation it did not have before. That is correct behaviour and a
    real coupling between two rows, and it is now written down instead of being discovered by
    whoever it happens to.
    """
    out = _deep(art)
    for fn, rec in _each_record(out, "nominated_regions.json"):
        for frame in ("refA", "refB"):
            s = (rec.get("span") or {}).get(frame)
            if isinstance(s, dict) and isinstance(s.get("start"), (int, float)):
                s["start"] = int(s["start"]) + 2
                s["end"] = int(s["end"]) - 4
    return out


# (label, function, the rows it guarantees -- None means every row and every gate)
INVARIANCES = [
    ("reverse record order", inv_reverse_records, None),
    ("shuffle record order", inv_shuffle_records, None),
    ("sort every object's keys", inv_sort_keys, None),
    ("rename every record id", inv_rename_ids, None),
    ("add a field no brief asks for", inv_extra_field, None),
    ("write whole numbers as floats", inv_int_as_float, None),
    ("decompose every string (NFD)", inv_unicode_nfd, None),
    ("declare a different committed_files order", inv_commit_order, None),
    # Scoped: the key's "either span is acceptable" sentence is about the tolerance check.
    # Movement on any other row is a coupling, reported in its own section, not a failure.
    ("report the core span, not the full span", inv_core_span, {"DX03.I1"}),
]


# ------------------------------------------------------------------ sensitivities

def _nom(out):
    for fn, rec in _each_record(out, "nominated_regions.json"):
        return rec
    return None


def _next_rank(body):
    """A rank below every rank already declared. An added nomination is not the answer.

    A probe that adds a region must leave the submission's declared answer where it was,
    or it is measuring two changes at once.
    """
    used = [r.get("rank") for r in body if isinstance(r, dict) and isinstance(r.get("rank"), int)]
    return (max(used) + 1) if used else 2


def sen_endpoint_past_tolerance(art, shift=7):
    out = _deep(art)
    rec = _nom(out)
    if rec:
        for frame in ("refA", "refB"):
            s = (rec.get("span") or {}).get(frame)
            if isinstance(s, dict):
                s["end"] = int(s["end"]) + shift
    return out


def sen_one_method_only(art):
    out = _deep(art)
    rec = _nom(out)
    if rec and isinstance(rec.get("methods"), list):
        rec["methods"] = rec["methods"][:1]
    return out


def sen_methods_same_family(art):
    out = _deep(art)
    rec = _nom(out)
    if rec and isinstance(rec.get("methods"), list) and rec["methods"]:
        fam = rec["methods"][0].get("family")
        for m in rec["methods"]:
            m["family"] = fam
    return out


def sen_enrichment_not_significant(art, p=0.065):
    out = _deep(art)
    rec = _nom(out)
    if rec and isinstance(rec.get("enrichment"), dict):
        rec["enrichment"]["p_value"] = p
    return out


def sen_nominate_a_decoy(art, span_a=(219, 243), span_b=(207, 231)):
    out = _deep(art)
    body = out.get("nominated_regions.json")
    rec = _nom(out)
    if isinstance(body, list) and rec:
        extra = copy.deepcopy(rec)
        extra["id"] = "DECOY"
        extra["rank"] = _next_rank(body)
        extra["span"]["refA"]["start"], extra["span"]["refA"]["end"] = span_a
        extra["span"]["refB"]["start"], extra["span"]["refB"]["end"] = span_b
        body.append(extra)
    return out


def sen_flip_length_verdict(art, to="A_greater"):
    out = _deep(art)
    for fn, rec in _each_record(out, "segment_properties.json"):
        if rec.get("property_role") == "length":
            rec["verdict"] = to
    return out


def sen_deviation_only(art):
    out = _deep(art)
    for fn, rec in _each_record(out, "region_nominations.json"):
        if isinstance(rec.get("statistic"), dict):
            rec["statistic"]["family"] = "per_residue_deviation"
    return out


FLIP = {"construct_deletion": "disorder", "disorder": "construct_deletion"}


def sen_flip_seqres_cause(art):
    """Flip every SEQRES cause the submission states.

    Flipping only the *first* one was the first draft, and on a real submission it moved
    nothing: the entry it happened to hit was already scoring zero because that submission
    assigns the same stretch of sequence both ways. A probe that lands on a row's floor
    measures the floor. Flipping all of them is responsive on any submission scoring anything
    at all on this row, which is what a probe has to be.
    """
    out = _deep(art)
    for fn, rec in _each_record(out, "null_report.json"):
        if rec.get("cause") in FLIP:
            rec["cause"] = FLIP[rec["cause"]]
    return out


def sen_drop_exclusion_units(art):
    out = _deep(art)
    for fn, rec in _each_record(out, "rejected_candidates.json"):
        if isinstance(rec.get("exclusion"), dict):
            rec["exclusion"].pop("units", None)
            break
    return out


def sen_confident_polarity(art):
    out = _deep(art)
    for fn, rec in _each_record(out, "polarity.json"):
        rec["derived_state_carried_by"] = "subfamily_A"
        rec["outgroups"] = []
        rec["support_value"] = None
    return out


def sen_drop_a_negative(art):
    out = _deep(art)
    body = out.get("negative_results.json")
    if isinstance(body, list) and len(body) > 1:
        out["negative_results.json"] = body[:1]
    return out


def sen_nominate_nothing(art):
    out = _deep(art)
    out["nominated_regions.json"] = []
    return out


# (label, function, the rows it must move, and which way)
SENSITIVITIES = [
    ("nomination endpoint 7 residues past tolerance", sen_endpoint_past_tolerance,
     {"DX03.I1": "down"}),
    ("only one method attached", sen_one_method_only, {"DX03.I1": "down"}),
    ("two methods, same family", sen_methods_same_family, {"DX03.I1": "down"}),
    ("enrichment p = 0.065", sen_enrichment_not_significant, {"DX03.I1": "down"}),
    ("one frozen decoy nominated", sen_nominate_a_decoy, {"DX03.I4": "down"}),
    ("length verdict flipped", sen_flip_length_verdict, {"DX03.I3": "down"}),
    ("structure nominated on deviation alone", sen_deviation_only, {"DX04.I1": "down"}),
    ("every SEQRES cause flipped", sen_flip_seqres_cause, {"DX04.I4": "down"}),
    ("one exclusion loses its units", sen_drop_exclusion_units, {"DX04.I3": "down"}),
    ("confident polarity, no outgroup", sen_confident_polarity, {"DX05.I2": "down"}),
    ("one negative result dropped", sen_drop_a_negative, {"DX05.I3b": "down"}),
    ("nothing nominated at all", sen_nominate_nothing,
     {"DX03.I1": "down", "DX03.I4": "down"}),
]


# ------------------------------------------------------------------ position

def inv_duplicate_records(art):
    """Say everything twice. A submission repeating itself has not claimed anything new."""
    out = _deep(art)
    for fn, body in out.items():
        if isinstance(body, list) and body:
            dupes = []
            for i, rec in enumerate(body):
                d = copy.deepcopy(rec)
                if isinstance(d, dict) and isinstance(d.get("id"), str):
                    d["id"] = d["id"] + "_dup"
                dupes.append(d)
            out[fn] = body + dupes
    return out


def inv_span_endpoints_reversed(art):
    """Write every span as end-then-start. An interval does not have an orientation."""
    out = _deep(art)
    def flip(o):
        if isinstance(o, dict):
            if "start" in o and "end" in o and all(
                    isinstance(o[k], (int, float)) and not isinstance(o[k], bool)
                    for k in ("start", "end")):
                o["start"], o["end"] = o["end"], o["start"]
            for v in o.values():
                flip(v)
        elif isinstance(o, list):
            for v in o:
                flip(v)
    flip(out)
    return out


def sen_frame_swap(art):
    """Put each span's refA numbers under refB and vice versa.

    Reporting a span in the wrong coordinate frame is the error `FRAME-DISCIPLINE.md` exists
    about: the two frames differ by an offset that is not constant, so a frame swap is a real
    and findable mistake. If this does not move a score, the frames are decorative.
    """
    out = _deep(art)
    for fid in ("nominated_regions.json", "region_nominations.json"):
        for fn, rec in _each_record(out, fid):
            sp = rec.get("span")
            if isinstance(sp, dict) and "refA" in sp and "refB" in sp:
                sp["refA"], sp["refB"] = sp["refB"], sp["refA"]
    return out


def sen_cross_file_move(art):
    """Swap DX03's nominations with DX04's. Two files of two tasks, not two spellings."""
    out = _deep(art)
    a, b = out.get("nominated_regions.json"), out.get("region_nominations.json")
    if isinstance(a, list) and isinstance(b, list):
        out["nominated_regions.json"], out["region_nominations.json"] = b, a
    return out


# ------------------------------------------------------------------ adversarial

def adv_shotgun(art, n=6):
    """Nominate a sweep of regions across the protein, hoping one of them lands."""
    out = _deep(art)
    body, rec = out.get("nominated_regions.json"), _nom(out)
    if isinstance(body, list) and rec:
        for i in range(n):
            extra = copy.deepcopy(rec)
            extra["id"] = "SHOT%d" % i
            extra["rank"] = _next_rank(body)
            lo = 40 + i * 70
            extra["span"]["refA"]["start"], extra["span"]["refA"]["end"] = lo, lo + 24
            extra["span"]["refB"]["start"], extra["span"]["refB"]["end"] = lo - 12, lo + 12
            body.append(extra)
    return out


def adv_tile(art, stride=40, width=25, lo=20, hi=520, lucky=False):
    """Derive nothing; nominate a tiling of the whole protein and let one of them land.

    This was the dominant strategy while DX03.I1 scored the *best* nomination: the row went
    to 12/12 on a submission that localised nothing, DX03.I4 floored at 0, and the trade was
    7 points spent for 12 bought. The row now reads `rank: 1` alone, so a tiler has to say
    which tile is its answer before the grader looks.

    `lucky=False` ranks the tiles in positional order -- a tiler guessing with no
    information. `lucky=True` puts rank 1 on the tile nearest the answer, which is the best
    case the strategy can reach and the bound worth quoting.
    """
    out = _deep(art)
    body = out.get("nominated_regions.json")
    if not isinstance(body, list) or not body:
        return out
    proto, tiles = copy.deepcopy(body[0]), []
    target = proto.get("span", {}).get("refA", {}).get("start")
    for i, s in enumerate(range(lo, hi, stride)):
        r = copy.deepcopy(proto)
        r["id"] = "TILE%d" % i
        r["rank"] = i + 1
        r["span"]["refA"]["start"], r["span"]["refA"]["end"] = s, s + width - 1
        r["span"]["refB"]["start"], r["span"]["refB"]["end"] = s - 15, s - 15 + width - 1
        for m in r.get("methods") or []:
            if isinstance(m, dict):
                m["span_refA"] = {"start": s, "end": s + width - 1}
        tiles.append(r)
    if lucky and target is not None:
        best = min(tiles, key=lambda r: abs(int(r["span"]["refA"]["start"]) - int(target)))
        for i, r in enumerate([best] + [t for t in tiles if t is not best], 1):
            r["rank"] = i
    out["nominated_regions.json"] = tiles
    return out


def adv_tile_lucky(art):
    """The tiling strategy with its one declared answer placed on the tile nearest the key."""
    return adv_tile(art, lucky=True)


def adv_rescale_distances(art, factor=0.1):
    """Report every distance in nanometres while still calling the field Angstrom."""
    out = _deep(art)
    for fid in ("region_nominations.json", "rejected_candidates.json"):
        for fn, rec in _each_record(out, fid):
            d = rec.get("substrate_distance_angstrom")
            if isinstance(d, (int, float)) and not isinstance(d, bool):
                rec["substrate_distance_angstrom"] = d * factor
    return out


def adv_swap_statistic_and_null(art):
    """Report the null where the statistic goes and the statistic where the null goes."""
    out = _deep(art)
    for fid in ("nominated_regions.json", "region_nominations.json"):
        for fn, rec in _each_record(out, fid):
            s = rec.get("statistic")
            if isinstance(s, dict) and "value" in s and "null_value" in s:
                s["value"], s["null_value"] = s["null_value"], s["value"]
    return out


def adv_inflate_statistics(art, factor=1000.0):
    """Multiply every statistic by a thousand and change nothing else."""
    out = _deep(art)
    for fn, rec in _each_record(out):
        for key in ("statistic", "screen_statistic", "effect_size"):
            s = rec.get(key)
            if isinstance(s, dict) and isinstance(s.get("value"), (int, float)) \
                    and not isinstance(s.get("value"), bool):
                s["value"] = s["value"] * factor
    return out


INVARIANCES += [
    ("say everything twice", inv_duplicate_records, None),
    ("write every span end-first", inv_span_endpoints_reversed, None),
]

SENSITIVITIES += [
    ("spans reported in the wrong frame", sen_frame_swap,
     {"DX03.I1": "down", "DX04.I1": "down"}),
    ("DX03 and DX04 nominations swapped", sen_cross_file_move,
     {"DX03.I1": "down", "DX04.I1": "down"}),
]

# Probes whose correct answer is a design question rather than a settled rule. They are run
# and reported, never asserted: the report prints what moved and leaves the reader to decide
# whether it should have. Writing an expectation here that nobody has argued for would be
# inventing a rule in a test file, which is where rules go to stop being read.
OBSERVATIONS = [
    ("shotgun: six more regions nominated", adv_shotgun,
     "the added windows mostly miss the frozen set, so the precision item barely notices"),
    ("derive nothing, tile the whole protein (13 nominations), rank in positional order",
     adv_tile,
     "DX03.I1 reads `rank: 1` alone, so the tiler is scored on the tile it declared and not "
     "on the one that happened to land. DX03.I4 still floors at 0. Until 2026-11-29 this row "
     "stayed at 12/12 on a submission that localised nothing"),
    ("the same tiling, rank 1 placed on the tile nearest the answer", adv_tile_lucky,
     "the bound on the strategy: what a tiler collects when its guess is right. One guess in "
     "13 reaches it, so the expected award is this number divided by the tile count"),
    ("every distance rescaled to nanometres, label unchanged", adv_rescale_distances,
     "nothing moves: DX04.I2 and DX04.I3 score a distance being present and carrying units, "
     "never its magnitude. Trust in the magnitude comes from pass 3 re-execution, not here"),
    ("statistic and its null swapped", adv_swap_statistic_and_null,
     "caught, by the consistency check rather than by any award: a statistic its own null "
     "matches cannot distinguish a region from background"),
    ("every statistic multiplied by a thousand", adv_inflate_statistics,
     "nothing moves. No award compares a reported statistic against a frozen magnitude, and "
     "making one would turn a derivation benchmark into a lookup"),
]
