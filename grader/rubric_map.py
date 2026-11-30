#!/usr/bin/env python3
"""rubric/items.json, and where the two pointers it carries point, for check_scorecard.py.

The rubric is read in three registers, and all three live here so there is one reading of
each:

* **Rows** — what the rubric scores, sub-items expanded, each with its task, its max and
  the question it asks. The checker reads them to hold a task's maxima fixed against a card
  that merged or split rows; `--skeleton` reads the same rows to write the empty card.
* **Pointers** — the passage of KEY.md the rubric says governs a row, and the artifact of
  the collected submission the row's answer is read out of. `--skeleton` seeds both and the
  checker refuses an award resting on a seed left uncompleted, so the two halves of one map
  are written once here rather than once on each side.
* **Resolution** — where a `<file>.md:<anchor>` cite lands in this checkout, and which
  headings are there to land on. Headings only: which passage governs a row is a judgement,
  and nothing here claims to check it.

Where this checkout is (`HERE`, `REPO`), which briefs a run serves (`BRIEFS`) and the digest
of a file in it (`file_sha256`) live here too, so there is one definition of each: the
checker reads them to verify a card's `brief_digests` and `--skeleton` reads them to write
that block.

Imported by grader/check_scorecard.py and grader/emit_card.py. The checker runs by path
under `python3 -I` from any working directory and therefore puts this file's directory on
`sys.path` itself. Stdlib only, Python 3.9+. Designer-side: reads the rubric. Never render
into an evaluated agent's context.
"""
import json, io, os, re, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RUBRIC = os.path.join(HERE, 'rubric', 'items.json')
# The six briefs PROVENANCE.txt's "briefs served" block names, plus the manifest served.
BRIEFS = ('DX01', 'DX02', 'DX02B', 'DX03', 'DX04', 'DX05')

# The prose fallback for campaign.tasks_not_measured. It is a fallback: the structured list
# is the declaration, and a card that relies on this wording gets a warning saying so.
NOT_MEASURED = re.compile(r'not measured|unmeasured|not measure|no measurement'
                          r'|not graded|ungraded|not scored|not run|not attempted|not reached'
                          r'|did not|does not|was not|were not|is not|are not|could not'
                          r'|never|excluded|exclude|omitted|out of scope|skipped|skip'
                          r'|\bno\b|n/a|未测|未评|未运行|未打分', re.I)


def file_sha256(path):
    """The sha256 of a file in this checkout, or None when it is not in this checkout."""
    try:
        with io.open(path, 'rb') as fh:
            h = hashlib.sha256()
            for chunk in iter(lambda: fh.read(65536), b''):
                h.update(chunk)
            return h.hexdigest()
    except Exception:
        return None


def load_rubric():
    try:
        rub = json.load(io.open(RUBRIC, encoding='utf-8'))
    except Exception:
        return None
    return rub if isinstance(rub, dict) else None


def task_of(it):
    return it.get('task') or str(it.get('item_id') or '').split('.')[0]


def declared_unmeasured(task, camp, r=None):
    """Is this task declared unmeasured? `campaign.tasks_not_measured` is the declaration.

    A card without that list falls back to `measured_scope` prose — the task name in the same
    clause as a negation — and the fallback is reported, because prose is not a schema.
    """
    tnm = camp.get('tasks_not_measured')
    if isinstance(tnm, list):
        return task in [str(t) for t in tnm]
    for clause in re.split(r'[.;\n]', str(camp.get('measured_scope') or '')):
        if task in clause and NOT_MEASURED.search(clause):
            if r is not None:
                r.soft('measured_scope', '%s is read as unmeasured from the wording of '
                       'measured_scope; tasks_not_measured is the declaration. Add it' % task)
            return True
    return False


def rubric_ids(rub):
    """Every item_id rubric/items.json names: the scored rows and the parents of sub-items,
    the parent because the rubric licenses merging its sub-items back into one row."""
    ids = set()
    for ri in rub.get('items') or []:
        if ri.get('item_id'):
            ids.add(ri['item_id'])
        for sub in ri.get('sub_items') or []:
            ids.add(sub['item_id'])
    return ids


def rubric_rows(rub):
    """The rubric's scored rows, sub-items expanded, as
    (item_id, task, max, asks, key_cite, submission_artifacts).

    key_cite is the passage in KEY.md the rubric says governs that row. It is carried here so
    --skeleton can seed it: the checker refuses an empty one, and until 2026-11-11 nothing in
    the repository mapped a row to a place in the key, so every grader invented the cite and
    three said so unprompted.

    submission_artifacts is the other half of the same defect, closed the same way: the file or
    files in the collected submission the row's answer is read out of, as the task brief's
    section 3 demands them. --skeleton seeds submission.cite from it. Until 2026-11-11 only 3
    of the 14 scored rows named an artifact anywhere, so the grader invented the item-to-file
    map too, and two graders invented different ones.
    """
    out = []
    for ri in rub.get('items') or []:
        for sub in ri.get('sub_items') or [ri]:
            out.append((sub['item_id'], ri['task'], sub['max'], sub.get('asks') or ri['asks'],
                        sub.get('key_cite') or ri.get('key_cite') or '',
                        sub.get('submission_artifacts') or ri.get('submission_artifacts') or []))
    return out


# What --skeleton writes where the record id belongs. A cite still carrying it names no record,
# so an award resting on one is refused; the grader completes it or deletes the alternative it
# did not use.
CITE_PLACEHOLDER = '#<id>'


def seed_cite(artifacts):
    """The pointer --skeleton seeds into submission.cite: every artifact the rubric gives the
    row, each with the record id still to be filled in. Empty when the rubric names none."""
    return ' | '.join('%s%s' % (a, CITE_PLACEHOLDER) for a in artifacts or [])


def rubric_artifacts(rub):
    """{item_id or gate_id: [artifact, ...]} over every row, sub-item, parent and gate."""
    out = {}
    for g in rub.get('gates') or []:
        out[g.get('gate_id')] = g.get('submission_artifacts') or []
    for ri in rub.get('items') or []:
        out[ri.get('item_id')] = ri.get('submission_artifacts') or []
        for sub in ri.get('sub_items') or []:
            out[sub['item_id']] = (sub.get('submission_artifacts')
                                   or ri.get('submission_artifacts') or [])
    return out


def cite_names_artifact(cite, artifacts):
    """Does this cite name one of the files the rubric gives the row? Basename, anywhere in the
    string: a cite carries a record id, a line number and often a parenthesis of commentary."""
    low = str(cite or '').lower()
    return any(os.path.basename(a).lower() in low for a in artifacts)


def anchors_of(path, _cache={}):
    """The GitHub-style heading anchors of a markdown file in this checkout, or None when the
    file is not here. Headings only: which passage governs a row is a judgement, and nothing
    here claims to check it."""
    if path not in _cache:
        try:
            text = io.open(path, encoding='utf-8').read()
        except Exception:
            _cache[path] = None
        else:
            _cache[path] = set(
                re.sub(r'[^\w\s-]', '', m.strip().lower(), flags=re.UNICODE).replace(' ', '-')
                for m in re.findall(r'^#{1,6}\s+(.*)$', text, re.M))
    return _cache[path]


def cite_path(cite):
    """Where a <file>.md:<anchor> cite points in this checkout. A bare filename is a file in
    grader/, as every cite in the published cards is; any other path is from the repo root."""
    f = cite.partition(':')[0]
    return os.path.join(REPO, f) if '/' in f else os.path.join(HERE, f)


_HISTORY = None


def historical_stimulus(brief_name, digest):
    """Which rubric version served this brief at this digest, or None.

    A published card records the digests of the briefs its run was actually served. When the
    repository edits a brief the card stops matching the checkout -- and the card is still a
    correct record of an older question. This is the lookup that lets the checker say which
    version it is instead of refusing the card. `grader/rubric/stimulus-history.json` is the
    table; a version missing from it is a version nobody wrote down, which is its own defect.
    """
    global _HISTORY
    if _HISTORY is None:
        p = os.path.join(HERE, 'rubric', 'stimulus-history.json')
        try:
            _HISTORY = json.load(io.open(p, encoding='utf-8')).get('versions', [])
        except Exception:                                          # noqa: BLE001
            _HISTORY = []
    for v in _HISTORY:
        if (v.get('briefs') or {}).get(brief_name) == digest:
            return v.get('rubric_version') or 'an unnamed version'
    return None
