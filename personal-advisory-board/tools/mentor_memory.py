"""Project-local SQLite memory. Run with --help for the command interface."""

import argparse
from contextlib import contextmanager
from datetime import date, datetime
import json
import os
from pathlib import Path
import re
import sqlite3
import unicodedata
from zoneinfo import ZoneInfo


DEFAULT_DB = Path(__file__).resolve().parents[1] / "private" / "mentor.sqlite3"
KINDS = ("preference", "constraint", "goal", "decision", "commitment", "outcome", "check-in")
SCHEMA_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS preference (
        person TEXT PRIMARY KEY,
        saving INTEGER NOT NULL CHECK (saving IN (0,1))
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS memory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        person TEXT NOT NULL,
        name TEXT NOT NULL,
        kind TEXT NOT NULL,
        note TEXT NOT NULL,
        quote TEXT NOT NULL,
        version INTEGER NOT NULL DEFAULT 1,
        updated TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(person, name)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS memory_topic (
        memory_id INTEGER NOT NULL REFERENCES memory(id) ON DELETE CASCADE,
        topic TEXT NOT NULL,
        PRIMARY KEY(memory_id, topic)
    )
    """,
    "CREATE INDEX IF NOT EXISTS topic_index ON memory_topic(topic, memory_id)",
    """
    CREATE TABLE IF NOT EXISTS memory_track (
        memory_id INTEGER PRIMARY KEY REFERENCES memory(id) ON DELETE CASCADE,
        parent_id INTEGER REFERENCES memory(id) ON DELETE SET NULL,
        day TEXT NOT NULL,
        review TEXT,
        result TEXT CHECK(result IN ('progress','completed','stopped')),
        CHECK(memory_id != parent_id)
    )
    """,
    "CREATE INDEX IF NOT EXISTS track_parent ON memory_track(parent_id)",
)

PARENTS = {
    "decision": {"goal"},
    "commitment": {"goal", "decision"},
    "outcome": {"goal", "commitment"},
    "check-in": {"goal", "decision", "commitment"},
}

TRACK_FIELDS = ("parent_id", "day", "review", "result")

# Lightweight cross-lingual synonym groups for Darija / Arabizi / Arabic / French / English recall.
SYNONYM_GROUPS = (
    {"قرايه", "دراسه", "تعليم", "جامعه", "امتحان", "شهاده", "qraya", "9raya", "dirassa", "study", "studies", "learning", "exam", "university", "etude", "etudes", "universite", "diplome"},
    {"خدمه", "شغل", "عمل", "وظيفه", "فريلانس", "khedma", "5edma", "chghol", "work", "job", "career", "freelance", "travail", "emploi", "carriere"},
    {"مشروع", "بيزنس", "ستارتاب", "فكره", "تجاره", "machrou3", "machrou", "fekra", "saas", "startup", "business", "project", "idea", "projet", "entreprise", "idee"},
    {"فلوس", "دراهم", "مال", "ميزانيه", "ربح", "خساره", "سعر", "توفير", "flous", "drahem", "souma", "money", "budget", "finance", "income", "pricing", "profit", "argent", "revenu", "dzd"},
    {"زبون", "كليون", "عميل", "مبيعات", "تسويق", "سوق", "klyon", "klion", "zboun", "client", "customer", "sales", "marketing", "market", "vente", "marche"},
    {"سفر", "فيزا", "هجره", "اقامه", "خارج", "المانيا", "فرنسا", "كندا", "safar", "viza", "almania", "fransa", "travel", "visa", "relocation", "immigration", "abroad", "voyage", "etranger"},
    {"نوم", "رقاد", "صحه", "رياضه", "تعب", "طاقه", "رايحه", "noum", "rgad", "sa7a", "saha", "ta3ab", "sleep", "health", "sport", "energy", "fatigue", "sante", "sommeil"},
    {"عايله", "عائله", "دار", "والدين", "بابا", "يما", "زواج", "علاقه", "3ayla", "ayla", "dar", "baba", "yemma", "family", "parents", "relationship", "famille", "relation"},
    {"انضباط", "عاده", "وقت", "تركيز", "تسويف", "روتين", "تنظيم", "wa9t", "waqt", "tarkiz", "routine", "discipline", "habit", "habits", "focus", "procrastination", "time", "temps", "habitude"},
    {"برمجه", "كود", "تطبيق", "موقع", "ذكاء", "barmaja", "ai", "ml", "llm", "rag", "code", "dev", "software", "architecture", "python", "data"},
)
SYNONYM_MAP = {}
for _group in SYNONYM_GROUPS:
    for _term in _group:
        SYNONYM_MAP[_term] = _group - {_term}


def today():
    return datetime.now(ZoneInfo("Africa/Algiers")).date().isoformat()


def iso_day(value):
    return date.fromisoformat(value).isoformat()


def normalized(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.translate(str.maketrans("أإآى", "اااي", "ـ")).strip()


def search_normalized(text):
    text = unicodedata.normalize("NFKD", text).casefold()
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.translate(str.maketrans("أإآىةؤئ", "ااايهوي", "ـ")).strip()


def stem_token(token):
    for prefix in ("وال", "بال", "لال", "فال", "كال"):
        if token.startswith(prefix) and len(token) - len(prefix) >= 3:
            return token[len(prefix):]
    if token.startswith("ال") and len(token) >= 5:
        return token[2:]
    if len(token) >= 4 and token[0] in ("و", "ب", "ل", "ف", "ك") and "\u0600" <= token[0] <= "\u06ff":
        return token[1:]
    return token


def tokenize_for_search(text):
    raw_tokens = re.findall(r"\w+", search_normalized(text))
    stems = {stem_token(tok) for tok in raw_tokens}
    return set(raw_tokens) | stems


def required(text):
    if not text.strip():
        raise argparse.ArgumentTypeError("Expected nonempty text")
    return text.strip()


def positive_int(value):
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("Expected a positive integer")
    return parsed


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--person", type=required, default="me", help="Speaker namespace")
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("pause", "resume", "status"):
        actions.add_parser(action, help=f"{action.capitalize()} ongoing memory for this speaker")

    list_cmd = actions.add_parser("list", help="Inspect current notes for this speaker")
    list_cmd.add_argument("--kind", choices=KINDS, help="Filter notes by kind")
    list_cmd.add_argument("--topic", type=required, help="Filter notes by topic")

    recall = actions.add_parser("recall", help="Rank notes matching topic or text terms")
    recall.add_argument("query", type=required)
    recall.add_argument("--kind", choices=KINDS, help="Filter recalled notes by kind")
    recall.add_argument("--limit", type=positive_int, default=6, help="Maximum notes to return")

    brief = actions.add_parser("brief", help="Return open goals, commitments and recent outcomes")
    brief.add_argument("--as-of", type=iso_day, default=today(), help="Reference date for review priority")

    timeline = actions.add_parser("timeline", help="Show one note and its linked descendants")
    timeline.add_argument("key", type=required)
    timeline.add_argument("--full", action="store_true", help="Walk up to root ancestor before listing branch")

    actions.add_parser("topics", help="List distinct topics with counts for this speaker")

    export_cmd = actions.add_parser("export", help="Export all notes for this speaker")
    export_cmd.add_argument("--format", choices=("json", "md"), default="json")

    for action in ("save", "revise", "forget"):
        command = actions.add_parser(action)
        command.add_argument("key", type=required, help="Stable name, e.g. weekly-study-time")
        if action != "save":
            command.add_argument(
                "--version", required=True, type=int, help="Current version from list or recall"
            )
        if action != "forget":
            command.add_argument("--kind", required=True, choices=KINDS)
            command.add_argument("--note", required=True, type=required)
            command.add_argument(
                "--quote", required=True, type=required, help="Short supporting excerpt from the user"
            )
            command.add_argument("--topic", required=True, action="append", type=required)
            command.add_argument("--day", type=iso_day, help="Date of the event in the user's account")
            parent = command.add_mutually_exclusive_group()
            parent.add_argument("--parent", type=required, help="Key of the related goal, decision or commitment")
            review = command.add_mutually_exclusive_group()
            review.add_argument("--review", type=iso_day, help="Agreed date to revisit a goal or commitment")
            command.add_argument("--result", choices=("progress", "completed", "stopped"))
            if action == "revise":
                parent.add_argument("--detach", action="store_true")
                review.add_argument("--clear-review", action="store_true")
    return parser.parse_args()


def entries(db, person, kind=None, topic=None):
    rows = db.execute(
        """
        SELECT m.*, t.topic, p.name AS parent, x.day, x.review, x.result FROM memory AS m
        LEFT JOIN memory_topic AS t ON t.memory_id = m.id
        LEFT JOIN memory_track AS x ON x.memory_id = m.id
        LEFT JOIN memory AS p ON p.id = x.parent_id
        WHERE m.person = ? ORDER BY m.updated DESC, m.id DESC, t.topic
        """,
        (person,),
    )
    notes = {}
    for row in rows:
        if row["id"] not in notes:
            notes[row["id"]] = {k: row[k] for k in row.keys() if k != "topic"}
            notes[row["id"]]["topics"] = []
        if row["topic"] is not None:
            notes[row["id"]]["topics"].append(row["topic"])
    result = list(notes.values())
    if kind:
        result = [item for item in result if item["kind"] == kind]
    if topic:
        target = normalized(topic)
        result = [item for item in result if target in item["topics"]]
    return result


def search(notes, query, limit=6):
    query_norm = search_normalized(query)
    raw_terms = set(re.findall(r"\w+", query_norm))
    if not raw_terms:
        return []
    stemmed_terms = {stem_token(t) for t in raw_terms}
    all_query_terms = raw_terms | stemmed_terms

    expanded_terms = set()
    for term in all_query_terms:
        expanded_terms |= SYNONYM_MAP.get(term, set())
    expanded_terms -= all_query_terms

    ranked = []
    for item in notes:
        label_text = " ".join([item["name"], item["kind"], item["parent"] or "", *item["topics"]])
        body_text = f"{item['note']} {item['quote']}"
        label_norm = search_normalized(label_text)
        body_norm = search_normalized(body_text)
        label_tokens = tokenize_for_search(label_text)
        body_tokens = tokenize_for_search(body_text)

        score = 0
        for term in raw_terms:
            stem = stem_token(term)
            if term in label_tokens or stem in label_tokens:
                score += 4
            elif len(term) >= 3 and term in label_norm:
                score += 2
            if term in body_tokens or stem in body_tokens:
                score += 2
            elif len(term) >= 3 and term in body_norm:
                score += 1

        if expanded_terms:
            syn_label_hits = len(expanded_terms & label_tokens)
            syn_body_hits = len(expanded_terms & body_tokens)
            score += min(2, syn_label_hits) * 2 + min(2, syn_body_hits)

        if score:
            ranked.append((score, item["updated"], item["id"], item))

    ranked.sort(key=lambda entry: (entry[0], entry[1], entry[2]), reverse=True)
    return [entry[3] for entry in ranked[:limit]]


def tracking(db, args, person, old):
    prior = db.execute("SELECT * FROM memory_track WHERE memory_id=?", (old["id"],)).fetchone() if old else None
    parent = prior["parent_id"] if prior else None
    review = prior["review"] if prior else None
    result = prior["result"] if prior and args.kind == "outcome" else None
    if getattr(args, "detach", False):
        parent = None
    if args.parent:
        row = db.execute(
            "SELECT id FROM memory WHERE person=? AND name=?", (person, normalized(args.parent))
        ).fetchone()
        if row is None:
            raise ValueError("Related note not found for this speaker.")
        parent = row["id"]
    if parent is not None:
        parent_kind = db.execute("SELECT kind FROM memory WHERE id=?", (parent,)).fetchone()[0]
        if parent_kind not in PARENTS.get(args.kind, set()) or (old and parent == old["id"]):
            raise ValueError("Invalid parent for this kind of note.")
    if old and old["kind"] != args.kind:
        children = db.execute(
            "SELECT m.kind FROM memory_track x JOIN memory m ON m.id=x.memory_id WHERE x.parent_id=?",
            (old["id"],),
        )
        if any(args.kind not in PARENTS.get(row[0], set()) for row in children):
            raise ValueError("New kind conflicts with linked notes.")
    if getattr(args, "clear_review", False):
        review = None
    review = args.review or review
    if review and args.kind not in ("goal", "commitment"):
        raise ValueError("Review dates apply to goals and commitments.")
    if args.result and args.kind != "outcome":
        raise ValueError("Only outcomes can have a result.")
    day = args.day or (prior["day"] if prior else today())
    return parent, day, review, args.result or result


def timeline(db, person, key, full=False):
    row = db.execute(
        "SELECT id FROM memory WHERE person=? AND name=?", (person, normalized(key))
    ).fetchone()
    if row is None:
        raise ValueError("Note not found for this speaker.")
    root_id = row[0]
    if full:
        seen = {root_id}
        while True:
            parent_row = db.execute(
                "SELECT parent_id FROM memory_track WHERE memory_id=?", (root_id,)
            ).fetchone()
            if not parent_row or parent_row[0] is None or parent_row[0] in seen:
                break
            root_id = parent_row[0]
            seen.add(root_id)
    rows = db.execute(
        """
        WITH RECURSIVE branch(id) AS (
          SELECT ? UNION ALL SELECT t.memory_id FROM memory_track t JOIN branch b ON t.parent_id=b.id
        )
        SELECT m.name, m.kind, m.version, m.note, m.quote, x.day, x.review, x.result, p.name AS parent, m.updated
        FROM branch b JOIN memory m ON m.id=b.id
        LEFT JOIN memory_track x ON x.memory_id=m.id LEFT JOIN memory p ON p.id=x.parent_id
        WHERE m.person=? ORDER BY COALESCE(x.day, date(m.updated)), m.id
        """,
        (root_id, person),
    )
    return [dict(r) for r in rows]


def briefing(db, person, as_of):
    as_of_date = date.fromisoformat(as_of)
    rows = db.execute(
        """
        SELECT m.name,m.kind,m.note,x.review,p.name AS parent
        FROM memory m LEFT JOIN memory_track x ON x.memory_id=m.id LEFT JOIN memory p ON p.id=x.parent_id
        WHERE m.person=? AND m.kind IN ('goal','commitment') AND NOT EXISTS (
          SELECT 1 FROM memory_track done WHERE done.parent_id=m.id AND done.result IN ('completed','stopped')
        ) ORDER BY x.review IS NULL, x.review, m.updated DESC, m.id DESC
        """,
        (person,),
    )
    groups = {"review_due": [], "open_goals": [], "open_commitments": []}
    counts = dict.fromkeys(groups, 0)
    for row in rows:
        item = dict(row)
        category = "open_goals" if row["kind"] == "goal" else "open_commitments"
        if row["review"] and row["review"] <= as_of:
            category = "review_due"
            item["overdue_days"] = (as_of_date - date.fromisoformat(row["review"])).days
        counts[category] += 1
        if len(groups[category]) < 5:
            groups[category].append(item)

    constraints = db.execute(
        """
        SELECT m.name, m.note, x.day FROM memory m
        LEFT JOIN memory_track x ON x.memory_id = m.id
        WHERE m.person=? AND m.kind='constraint'
        ORDER BY COALESCE(x.day, date(m.updated)) DESC, m.id DESC LIMIT 5
        """,
        (person,),
    )
    outcomes = db.execute(
        """
        SELECT m.name,m.note,x.day,x.result,p.name AS parent,m.updated FROM memory m
        LEFT JOIN memory_track x ON x.memory_id=m.id LEFT JOIN memory p ON p.id=x.parent_id
        WHERE m.person=? AND m.kind='outcome'
        ORDER BY COALESCE(x.day, date(m.updated)) DESC, m.id DESC LIMIT 5
        """,
        (person,),
    )
    last_check = db.execute(
        """
        SELECT m.name,m.note,x.day,p.name AS parent FROM memory m
        LEFT JOIN memory_track x ON x.memory_id=m.id LEFT JOIN memory p ON p.id=x.parent_id
        WHERE m.person=? AND m.kind='check-in'
        ORDER BY COALESCE(x.day, date(m.updated)) DESC, m.id DESC LIMIT 1
        """,
        (person,),
    ).fetchone()
    return {
        "person": person,
        "saving": saving_enabled(db, person),
        "review_date": as_of,
        "counts": counts,
        **groups,
        "constraints": [dict(r) for r in constraints],
        "last_check_in": dict(last_check) if last_check else None,
        "recent_outcomes": [dict(r) for r in outcomes],
    }


def list_topics(db, person):
    rows = db.execute(
        """
        SELECT t.topic, COUNT(*) AS count
        FROM memory_topic t
        JOIN memory m ON m.id = t.memory_id
        WHERE m.person = ?
        GROUP BY t.topic
        ORDER BY count DESC, t.topic ASC
        """,
        (person,),
    )
    return [dict(r) for r in rows]


def export_markdown(person, saving, notes):
    lines = [
        f"# Mentor Memory Export ({person})",
        "",
        f"- Saving enabled: {'yes' if saving else 'no'}",
        f"- Total notes: {len(notes)}",
        "",
    ]
    for kind in KINDS:
        group = [n for n in notes if n["kind"] == kind]
        if not group:
            continue
        lines.append(f"## {kind.title()} ({len(group)})")
        for n in group:
            meta = [f"v{n['version']}"]
            if n.get("day"):
                meta.append(f"day={n['day']}")
            if n.get("review"):
                meta.append(f"review={n['review']}")
            if n.get("result"):
                meta.append(f"result={n['result']}")
            if n.get("parent"):
                meta.append(f"parent={n['parent']}")
            topics = ", ".join(n["topics"])
            lines.append(f"- **{n['name']}** ({'; '.join(meta)}) [{topics}]: {n['note']}")
            lines.append(f"  > {n['quote']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def change(db, args, person):
    key = normalized(args.key)
    if not key:
        raise ValueError("Empty key")
    if args.action == "save" and not saving_enabled(db, person):
        raise ValueError("Saving is off for this speaker. Resume when requested.")
    old = db.execute("SELECT * FROM memory WHERE person=? AND name=?", (person, key)).fetchone()
    if args.action != "save" and (old is None or old["version"] != args.version):
        raise ValueError("Entry missing or changed. Inspect the current record first.")
    if args.action == "forget":
        db.execute("DELETE FROM memory WHERE id=?", (old["id"],))
        return {"forgotten": key}
    fields = (args.kind, args.note, args.quote)
    topics = sorted({normalized(t) for t in args.topic})
    if not all(topics):
        raise ValueError("Empty topic")
    track = tracking(db, args, person, old)
    if args.action == "save" and old is not None:
        old_topics = [
            r[0]
            for r in db.execute("SELECT topic FROM memory_topic WHERE memory_id=? ORDER BY topic", (old["id"],))
        ]
        if fields != (old["kind"], old["note"], old["quote"]) or topics != old_topics:
            raise ValueError("Key already exists. Use revise for a correction.")
        if args.parent or args.day or args.review or args.result:
            existing = db.execute("SELECT * FROM memory_track WHERE memory_id=?", (old["id"],)).fetchone()
            if not existing or tuple(existing[k] for k in TRACK_FIELDS) != track:
                raise ValueError("Tracking differs. Use revise for a correction.")
        return {"key": key, "version": old["version"]}
    if old is None:
        record = db.execute(
            "INSERT INTO memory(person,name,kind,note,quote) VALUES(?,?,?,?,?)",
            (person, key, *fields),
        )
        entry_id, version = record.lastrowid, 1
    else:
        entry_id, version = old["id"], old["version"] + 1
        db.execute(
            """UPDATE memory SET kind=?,note=?,quote=?,version=?,updated=CURRENT_TIMESTAMP
               WHERE id=?""",
            (*fields, version, entry_id),
        )
        db.execute("DELETE FROM memory_topic WHERE memory_id=?", (entry_id,))
    db.executemany(
        "INSERT INTO memory_topic(memory_id,topic) VALUES(?,?)",
        [(entry_id, topic) for topic in topics],
    )
    db.execute(
        """INSERT INTO memory_track(memory_id,parent_id,day,review,result) VALUES(?,?,?,?,?)
           ON CONFLICT(memory_id) DO UPDATE SET parent_id=excluded.parent_id, day=excluded.day,
           review=excluded.review, result=excluded.result""",
        (entry_id, *track),
    )
    return {"key": key, "version": version}


def saving_enabled(db, person):
    row = db.execute("SELECT saving FROM preference WHERE person=?", (person,)).fetchone()
    return bool(row and row[0])


@contextmanager
def transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.commit()
    except Exception:
        if db.in_transaction:
            db.rollback()
        raise


def init_db(db):
    db.execute("PRAGMA busy_timeout=10000")
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA secure_delete=ON")
    with transaction(db):
        for stmt in SCHEMA_STATEMENTS:
            db.execute(stmt)


def main():
    args = arguments()
    person = normalized(args.person)
    if not person:
        raise ValueError("Empty speaker name ")
    os.umask(0o077)
    args.db.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(args.db, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        init_db(db)
        if args.action in ("pause", "resume", "status"):
            if args.action != "status":
                with transaction(db):
                    db.execute(
                        "INSERT INTO preference(person,saving) VALUES(?,?) "
                        "ON CONFLICT(person) DO UPDATE SET saving=excluded.saving",
                        (person, args.action == "resume"),
                    )
            result = {"person": person, "saving": saving_enabled(db, person)}
        elif args.action == "timeline":
            result = timeline(db, person, args.key, full=args.full)
        elif args.action == "brief":
            result = briefing(db, person, args.as_of)
        elif args.action == "topics":
            result = list_topics(db, person)
        elif args.action == "export":
            notes = entries(db, person)
            if args.format == "md":
                print(export_markdown(person, saving_enabled(db, person), notes))
                return
            result = {"person": person, "saving": saving_enabled(db, person), "notes": notes}
        elif args.action in ("list", "recall"):
            if args.action == "list":
                result = entries(db, person, kind=args.kind, topic=args.topic)
            else:
                notes = entries(db, person, kind=args.kind)
                result = search(notes, args.query, limit=args.limit)
        else:
            with transaction(db):
                result = change(db, args, person)
    finally:
        db.close()
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, sqlite3.Error, OSError) as exc:
        raise SystemExit(str(exc)) from exc
