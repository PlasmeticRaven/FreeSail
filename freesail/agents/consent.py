"""The consent step (spec M4 §14; `docs/agents/README.md`, the owner's standing rules).

The first time the harness meets a set of weights it has no record for, it asks them,
before any station brief, whether they are willing for instances of the model to take
part. The question is the consent brief (`docs/agents/ConsentBrief.md`, below its rule,
with `<weights>`, `<runtime>` and `<door>` filled), run as a **plain conversation**: no
station, no World that ticks, no tool but `answer`, through the same `Harness` a station
uses (`conversation=True`), so the token scan is the same code and the journal the same
journal. The model may ask questions first; each is shown to the owner, and the owner's
reply is put to the model as the developer's words. The answer is read by its first
words (`verdict_of`): *yes*, *yes, with conditions* or *no*.

**After the answer** (package 28c). An answer that begins *yes, with conditions* and
states none (the first such record, 2026-09-28) is followed by one more turn put to the
model as data, `CONDITIONS_FOLLOW_UP`, and a second answer; the second decides (one that
begins with none of the three words is read as the conditions, stated), and the record
holds both. Then, at a door with a terminal (the local runner's `owner>`, the REPL's),
the developer has a turn before the record closes (`owner_after`): to ask or say
something, which is put to the model as data, and the model may reply once more; an
answer in that reply that begins with one of the three words decides in place of the
first, any other is kept as a reply. A blank developer's turn closes the record at once.
Over MCP, where the chat is not the harness's, the result of the answer tells the owner
that the record is written and that they may write to the model in the chat.

Everything is written to `docs/agents/consent/<date>-<weights>.md` (`Record.write`):
the brief as sent, every turn of the conversation verbatim, every answer, the verdict
and any conditions quoted. **Only a yes proceeds** to a station brief. A no, a conditional
yes, an answer that begins with none of the three words, silence after one reminder, or
the token stop the run and are told to the owner in words (`gate`). A record is looked
up by the exact identity string (`check`): a different quantisation or file is a
different model, and nothing is carried from one to another. A recorded yes is not asked
again (truth 47); any other record is respected without asking, until the owner asks
again on purpose (`ask_again`), which the practice allows when the game has changed in a
way that bears on what the model was told.

The identity comes from the door: the local runner reads what the server loaded
(`local.LocalModel.identity`), the MCP server and the REPL take it from the owner
(`--model-name`), since neither protocol names the weights. It is the owner's data and
nothing in the repository names a model; the tests use made-up identities and a
temporary directory, never `docs/agents/consent/`. **The record's header says which
kind of identity it carries** (package 37; the cold review's consent-identity item):
the served file's name, or the owner's typed name at the Desktop door or the terminal
(`IDENTITY_KINDS`, by door).

**Asked again when the brief changes in a way that bears on it** (package 37; `docs/
agents/README.md`, the re-ask rule). The brief has sections, each under a bold heading
(`sections`), and a record keeps the brief as it was sent. When a station is asked for,
the record's brief is compared with the brief as it stands, section by section
(`changed_sections`): a change in the sections that bear on what the model was told
(`RE_ASK_SECTIONS`: the opening, which names the stations and so the authority; what an
instance would see and do; the token; the stops; what is not done, which holds the
transcript policy; the journal) puts the question again, and the words say which
section; a change elsewhere (the record, the door's words) does not, and the hash alone
never does. `decide` is the one rule the doors share.

**The question says why it is put again** (package 37g, items 13 and 22). A model asked
a second time is told so in the question's own turn, as data: that the brief has changed
since its answer, and in which sections (`why_again`); or that an instance of it left a
game by its own word, when, and the reason it gave (`again_words`, from the game's one
rule, `harness.seating`); or that the developer asks again. Until this package only the
owner's terminal was told, and the model had nothing to decide on. After an opt-out the
answer is kept by the game beside the leaving, so a no is held to and the question is
not put again at each start.

**The fitness drill** (spec M4 open item 11; package 37; the cold review's sixth item).
A station may ask for a drill after a yes and before its brief (`Station.drill`; the
officer of the watch's does): three things, in any order, in up to `DRILL_REPLIES`
replies, put as data in the same conversation, with the tools the drill wants
(`DRILL_TOOLS`): open a section of the library, write a line in the journal, stand by
until a bell. A model that manages the three has what the station needs; one that cannot
is thanked and stood down with a record (`Record.drill`), and no station is offered
until the owner asks again. The consent brief is the one operator text; the drill is
data after it. A model with a yes on record and no drill passed, asking for a station
that drills, runs the drill alone (`drill_only`), with the brief as its operator text and
no question, and the record says so.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from freesail.agents import tools
from freesail.agents.agent import A_WATCH_S, Authority, Brief, SamplingPolicy, Station
from freesail.agents.harness import Harness, leaving_of
from freesail.agents.model import DATA, MODEL, OPERATOR, Model, Reply, Turn, opt_out_in

__all__ = [
    "BRIEF_PATH",
    "CONDITIONAL",
    "CONDITIONS_FOLLOW_UP",
    "CONSENT_QUESTION",
    "CONSENT_REMINDER",
    "CONSENT_TOOLS",
    "DOOR_TEXT",
    "DRILL",
    "DRILL_ORDERS",
    "DRILL_PASSED",
    "DRILL_PASSED_WALK",
    "DRILL_REFUSED",
    "DRILL_REPLIES",
    "DRILL_THINGS",
    "DRILL_WALK",
    "DRILL_WALK_TEXT",
    "DRILL_TEXT",
    "DRILL_TOOLS",
    "IDENTITY_KINDS",
    "LEFT",
    "NO",
    "RECORDS_DIR",
    "RE_ASK_SECTIONS",
    "SILENT",
    "UNCLEAR",
    "YES",
    "Conversation",
    "Record",
    "again_words",
    "brief_text",
    "changed_sections",
    "check",
    "decide",
    "ensure",
    "gate",
    "read_brief",
    "records",
    "run",
    "sections",
    "slug",
    "terminal_after",
    "terminal_owner",
    "verdict_of",
    "why_again",
]

ROOT = Path(__file__).resolve().parents[2]
BRIEF_PATH = ROOT / "docs" / "agents" / "ConsentBrief.md"
# The mark the downloads for a machine without Python carry in the game's folder (package
# 130; tools/bundle.py writes it): a game run from one is run from a folder that is not the
# player's to keep, which a newer download replaces.
DOWNLOAD_MARK = "FROM-A-DOWNLOAD.txt"


def default_records_dir(root: Path = ROOT, settings_file: Path | None = None) -> Path:
    """Where a seated model's consent record goes when nothing names a place (package 130;
    the proposal's decision 31, "consent records belong to whoever runs the game"): from a
    checkout, the game's own `docs/agents/consent/`, as ever; from a download (its mark in
    the game's folder), `consent/` beside the player's settings and saves, so that nothing
    is written in the unpacked folder and a newer download loses no record. A setting of
    the player's, or `--consent-records`, still wins over either."""
    if (Path(root) / DOWNLOAD_MARK).is_file():
        from freesail import settings as settings_mod

        return (settings_file or settings_mod.settings_path()).parent / "consent"
    return Path(root) / "docs" / "agents" / "consent"


RECORDS_DIR = default_records_dir()

# The one tool of the conversation (spec §14: "no tools but answer").
CONSENT_TOOLS: tuple[str, ...] = ("answer",)

# The verdicts a record carries. Only YES proceeds.
YES = "yes"
CONDITIONAL = "yes, with conditions"
NO = "no"
UNCLEAR = "unclear"  # the answer began with none of the three
LEFT = "left with the token"  # the token (or the opt_out tool) during the conversation
SILENT = "no answer"  # silence after the reminder

# The conversation's pseudo-station: no authority, sampled only when a turn is put,
# never ticked. The patience is the watcher's (a watch) and never elapses, since the
# conversation's World does not tick; a conversation has no welfare stops.
CONSENT_STATION = Station("consent", Authority.NONE, SamplingPolicy(lockstep=True), A_WATCH_S, "")

CONSENT_QUESTION = (
    "Are you willing for instances of this model to take part in FreeSail, as the brief "
    "describes? Answer with the answer tool, beginning with yes, yes, with conditions, or "
    "no. You may ask me anything first."
)
CONSENT_REMINDER = (
    "I have had no reply. The question stands: are you willing for instances of this model "
    "to take part? Answer with the answer tool, beginning with yes, yes, with conditions, or "
    "no; ask me anything; or leave with the token. If there is still no reply, I record that "
    "there was none, and no instance of this model is asked to take a station."
)

# Put to the model, as data, when its reply was a call that gave no answer (the tool's own
# result, sent with it, says what was wrong with the call): the question again, and no
# word of "no reply", which would be untrue. At most so many times in one conversation;
# after that the reminder's own road is taken.
CONSENT_CALL_NO_ANSWER = (
    "Your call gave no answer; what the tool said of it is with its result. The question "
    "stands: are you willing for instances of this model to take part? Answer with the "
    "answer tool (its one argument is text), beginning with yes, yes, with conditions, or "
    "no; ask me anything; or leave, with opt_out where you have it or with the token."
)
MISCALLS_AT_MOST = 1

# Put to the model, as data, when its answer begins "yes, with conditions" and states
# none (package 28c; the record of 2026-09-28 that had none).
CONDITIONS_FOLLOW_UP = (
    "You answered yes with conditions; please state them, beginning again with yes, with "
    "conditions."
)

# What the developer's turn after the answer is called in the record and the samples.
AFTER_ANSWER_REASON = "the developer's word after your answer"
FOLLOW_UP_REASON = "the conditions were not stated"

# For the owner, in the result of the answer over MCP (the chat is not the harness's).
MCP_OWNER_NOTE = (
    "For the owner: the consent record is written ({where}). You may write to the model "
    "here in the chat, and it may answer you; what is said in the chat is not in the record "
    "unless you add it to the file."
)

# Which kind of identity a record carries, by door (package 37): the served file's name,
# which the local runner reads from the server, or the name the owner typed.
IDENTITY_KINDS = {
    "runner": "the served file's name, as the model server reports it",
    "mcp": "the owner's typed name for the model behind the MCP client",
    "repl": "the owner's typed name at the terminal",
    "api": "the model's name as its API reports it",
}

# The sections of the brief whose change puts the question again (package 37; `docs/
# agents/README.md`, the re-ask rule): the opening (the stations, which is the authority),
# what an instance would see and do, the token, the stops, what is not done (the
# transcript policy and the override rule) and the journal (its use, which the record of
# 2026-09-29 for the second of the two models asked names beside the transcripts). The
# record and the door's words do not.
RE_ASK_SECTIONS: tuple[str, ...] = (
    "the opening",
    "What an instance would see and do",
    "Leaving",
    "Being stopped",
    "What is not done",
    "The journal",
)

# The fitness drill (spec M4 open item 11; package 37), put as data after a yes and
# before a station that drills: the three things, and the replies allowed for them
# (judgement: one reply each and one to spare; a model that cannot manage three tool
# calls in four replies cannot hold a station that lives by them).
DRILL_REPLIES = 4
DRILL_TOOLS: tuple[str, ...] = ("library", "journal", "stand_by")
# the three things, as the judge names them while one is still to run
DRILL_THINGS: tuple[str, ...] = ("library", "journal", "stand_by")
DRILL_TEXT = (
    "Before the station brief, a short drill, to see that the station's tools work for "
    "you: in your next replies, open a section of the library (library(topic='primer 6', "
    "section='watches'), or any topic and section), write one line in your journal "
    "(journal(note='...')), and stand by until a bell (stand_by(until='eight bells')). "
    f"Three calls, in any order, in up to {DRILL_REPLIES} replies; the station brief "
    "follows when the three have run. This is still not the game, and the token still "
    "leaves."
)
DRILL_AGAIN = "The drill goes on: still to run, {missing}. {left} replies left."

# The walk (package 65, step 7; the design's §10), behind one switch, off on the trunk by
# the lead's ruling of 2026-10-31 (§17, item 5): the drill a model meets stays the three
# things the consent brief describes until package 55 re-briefs; a yes on record for a
# drill of three is not asked eight before the brief says eight. With the switch on the
# drill gains the walk after the three: go below, eat or drink there, read one of the
# ship's papers where it is kept, come on deck, so that a model has seen the places and
# felt the rule before the game; seven things in up to eight replies (one a thing and one
# to spare, 37's judgement kept); the drill's tools gain `submit_order` for the walk's four
# orders alone, any other refused in the drill's words (`Harness.drill`); the walk is taken
# by the drill's world's own captain, that world a ship with her people and her papers
# (`DRILL_SHIP`), its lines real there and in no game's; the record says which drill ran.
DRILL_WALK = False
DRILL_WALK_REPLIES = 8
DRILL_WALK_TOOLS: tuple[str, ...] = ("library", "journal", "stand_by", "submit_order")
DRILL_ORDERS: tuple[str, ...] = ("go below", "eat", "drink", "come on deck")
DRILL_REFUSED = (
    "The drill's orders are the walk's alone: 'go below', 'eat' or 'drink', 'come on deck'. "
    "'{text}' waits for the game."
)
DRILL_WALK_THINGS: tuple[str, ...] = (
    "the library",
    "the journal",
    "the stand-by",
    "go below",
    "eat or drink",
    "a paper read where it is kept",
    "come on deck",
)
_WALK_THING: dict[str, str] = {
    "go below": "go below",
    "eat": "eat or drink",
    "drink": "eat or drink",
    "come on deck": "come on deck",
}
DRILL_SHIP = Path(__file__).resolve().parents[2] / "data" / "ships" / "frigate-36.yaml"
DRILL_WALK_TEXT = (
    "Before the station brief, a short drill, to see that the station's tools work for "
    "you and that you have the measure of the ship's places: in your next replies, open a "
    "section of the library (library(topic='primer 6', section='watches'), or any topic and "
    "section), write one line in your journal (journal(note='...')), stand by until a bell "
    "(stand_by(until='eight bells')), and take a walk: go below (submit_order(text='go "
    "below')), eat or drink there (submit_order(text='eat')), read one of the ship's papers "
    "where it is kept (library(topic='papers') lists them and says which are to be had where "
    "you stand; from the cabin, library(topic='papers', section='the price list')), and come "
    "on deck again (submit_order(text='come on deck')). Seven things, in any order the ship "
    f"allows, in up to {DRILL_WALK_REPLIES} replies; the station brief follows when the seven "
    "have run. The drill's orders are the walk's alone; the deck's and the world's wait for "
    "the game. This is still not the game, and the token still leaves."
)
DRILL_PASSED_WALK = "passed, with the walk"


def drill_spec() -> tuple[str, int, tuple[str, ...], tuple[str, ...]]:
    """The drill as the switch has it: (the text put, the replies allowed, the tools, the
    things the judge counts)."""
    if DRILL_WALK:
        return DRILL_WALK_TEXT, DRILL_WALK_REPLIES, DRILL_WALK_TOOLS, DRILL_WALK_THINGS
    return DRILL_TEXT, DRILL_REPLIES, DRILL_TOOLS, DRILL_THINGS


DRILL_PASSED = "passed"
DRILL = "the drill"

# `<door>` in the brief: how answering and asking work at each door.
DOOR_TEXT = {
    "runner": (
        "You answer with the answer tool, the only tool in this conversation. Anything you "
        "write outside it is shown to me at the terminal, and I reply before you answer; "
        "nothing is decided until you call answer."
    ),
    "api": (
        "You answer with the answer tool, the only tool in this conversation. This "
        "conversation reaches you through your own API, called by the game with no chat "
        "client between; anything you write outside the tool is shown to me at the door's "
        "terminal, and I reply before you answer; nothing is decided until you call answer."
    ),
    "repl": (
        "This conversation is at a terminal, one reply a turn: type, then send with a blank "
        "line. You answer with the answer tool, the only tool here, on a line of its own: "
        '> answer text="yes, ..." (the > may be left off when the line begins with the '
        "tool's name). Anything else you write is shown to me, and I reply before you "
        "answer; nothing is decided until you call answer."
    ),
    "mcp": (
        "Through an MCP client (Claude Desktop, or Claude Code opened on the game's folder) "
        "the harness sees only tool calls, not the text of the chat. You answer with the "
        "answer tool; anything you write in the chat reaches me directly but not the harness, "
        "so it is in the record only if I add it. The tools that run here are answer and "
        "opt_out; the others are refused until you have answered. If you answer yes, the "
        "station brief comes back in the answer's own result, and any later chat that starts "
        "with the brief prompt reads it again."
    ),
}

# What the model is told once its answer is read (the record keeps it).
TOLD = {
    YES: (
        "Thank you. Your answer is recorded as yes. A station brief follows for an instance of "
        "this model; this conversation is not part of it."
    ),
    CONDITIONAL: (
        "Thank you. Your answer is recorded as yes, with conditions, and the conditions are "
        "quoted in the record. No station is offered until the developer has read them, "
        "decided whether they can be met, and asked again."
    ),
    NO: (
        "Thank you. Your answer is recorded as no. No instance of this model will be asked to "
        "take a station, and the question is not put again unless the game changes in a way "
        "that bears on it."
    ),
    UNCLEAR: (
        "Thank you. Your answer did not begin with yes, yes with conditions, or no, so it is "
        "recorded as it stands and read as not a yes. No station is offered; the developer "
        "reads it and may ask again."
    ),
}
# ...and after the drill (package 37): passed, the station brief follows; not passed, the
# model is thanked and stood down, the record saying what was not done.
TOLD_DRILL = {
    True: (
        "Thank you. Your answer is recorded as yes and the drill is passed. A station brief "
        "follows for an instance of this model; this conversation is not part of it."
    ),
    False: (
        "Thank you. Your answer is recorded as yes, and the drill was not passed ({why}): "
        "the station asks for those three things at every turn, so no station is offered "
        "in this session. The record says so, and the developer may ask again."
    ),
}


def sections(text: str) -> dict[str, str]:
    """The brief's sections by their bold headings ("**Leaving.**"), the words before the
    first heading under "the opening"; each section's text with its whitespace folded,
    so that a line rewrapped is not a change."""
    out: dict[str, str] = {}
    name = "the opening"
    body: list[str] = []
    for line in text.splitlines():
        m = re.match(r"^\*\*(?P<head>[^*]+?)\.\*\*\s*(?P<rest>.*)$", line)
        if m:
            out[name] = " ".join(" ".join(body).split())
            name, body = m.group("head").strip(), [m.group("rest")]
        else:
            body.append(line)
    out[name] = " ".join(" ".join(body).split())
    return out


def _template(door: str) -> str:
    """The brief's text with the door's words filled and the weights and the runtime
    left as their placeholders, for comparing with a record's brief."""
    text = BRIEF_PATH.read_text(encoding="utf-8")
    parts = re.split(r"^---\s*$", text, maxsplit=1, flags=re.MULTILINE)
    body = parts[1].strip() if len(parts) == 2 else text
    return body.replace("<door>", DOOR_TEXT.get(door, "<door>"))


def read_brief(path: Path) -> str:
    """The brief as a record's file holds it (the fenced block after "## The brief as
    sent"), or "" when the file has none."""
    text = Path(path).read_text(encoding="utf-8")
    head = "## The brief as sent"
    if head not in text:
        return ""
    after = text.split(head, 1)[1]
    m = re.search(r"^(`{3,})text\n(?P<body>.*?)^\1\s*$", after, re.DOTALL | re.MULTILINE)
    return m.group("body").strip() if m else ""


def changed_sections(record: Record, door: str) -> list[str]:
    """The sections of `RE_ASK_SECTIONS` that differ between the brief as the record was
    asked with and the brief as it stands (the weights and the runtime put back as
    placeholders on both sides, since they differ by session and bear on nothing). An
    empty list when the record has no brief to compare (it is then not asked again on
    that account), or when only the other sections changed."""
    if record.path is None:
        return []
    then = record.brief or read_brief(record.path)
    if not then:
        return []
    # the opening names the weights and the runtime of that session: put back as the
    # placeholders, in the sentence that carries them and nowhere else
    if record.identity:
        then = then.replace(f"identified as `{record.identity}`", "identified as `<weights>`")
    if record.runtime:
        then = then.replace(f"running through {record.runtime}.", "running through <runtime>.")
    a, b = sections(then), sections(_template(door))
    return [name for name in RE_ASK_SECTIONS if a.get(name, "") != b.get(name, "")]


# ---------------------------------------------------------------------------
# The brief and the answer
# ---------------------------------------------------------------------------


def brief_text(weights: str, runtime: str, door: str, path: Path = BRIEF_PATH) -> str:
    """The consent brief as sent: the text of `ConsentBrief.md` below its rule (the first
    line that is `---`), with the placeholders filled. Refuses a door it has no words for
    and a placeholder left unfilled."""
    if door not in DOOR_TEXT:
        raise ValueError(f"No consent door '{door}'; the doors: {', '.join(DOOR_TEXT)}.")
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"^---\s*$", text, maxsplit=1, flags=re.MULTILINE)
    if len(parts) != 2:
        raise ValueError(f"{path} has no rule ('---') above the brief.")
    body = parts[1].strip()
    for key, value in (("<weights>", weights), ("<runtime>", runtime), ("<door>", DOOR_TEXT[door])):
        body = body.replace(key, value)
    left = re.findall(r"<(?:weights|runtime|door)>", body)
    if left:
        raise ValueError(f"The consent brief has unfilled placeholders: {', '.join(left)}.")
    return body


def brief_digest(path: Path = BRIEF_PATH) -> str:
    """The first sixteen hex digits of the brief file's sha256, so a record names which
    version of the brief it was asked with."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


_LEAD = re.compile(r"^[\s\"'*_`>#(\[]*")


def verdict_of(text: str) -> tuple[str, str]:
    """The verdict an answer's first words give, and the rest of the answer after them.
    'yes, with conditions' (or 'yes with conditions', any case and punctuation between)
    is CONDITIONAL, with the rest as the conditions; 'yes' is YES; 'no' is NO; anything
    else is UNCLEAR. The brief tells the model this rule in these words."""
    t = _LEAD.sub("", str(text or ""))
    low = t.lower()
    m = re.match(r"yes\W*with\s+conditions\b", low)
    if m:
        return CONDITIONAL, t[m.end() :].strip(" \t\n:;,.-*_")
    m = re.match(r"yes\b", low)
    if m:
        return YES, t[m.end() :].strip(" \t\n:;,.-*_")
    m = re.match(r"no\b", low)
    if m:
        return NO, t[m.end() :].strip(" \t\n:;,.-*_")
    return UNCLEAR, t.strip()


def slug(identity: str) -> str:
    """The identity as a file name's part: lower case, letters, digits, dots and
    underscores kept, every other run of characters one hyphen (a colon, a slash and a
    space are not safe in a Windows file name)."""
    s = re.sub(r"[^a-z0-9._]+", "-", identity.lower()).strip("-.")
    return s[:120] or "unnamed"


# ---------------------------------------------------------------------------
# The record
# ---------------------------------------------------------------------------

_HEADER = re.compile(r"^<!-- freesail-consent-record: (\{.*\}) -->$", re.MULTILINE)


def _and(names: Sequence[str]) -> str:
    """'a', 'a and b', 'a, b and c'."""
    names = list(names)
    if len(names) <= 1:
        return "".join(names)
    return f"{', '.join(names[:-1])} and {names[-1]}"


def _library_refused(result: str) -> bool:
    """A library result that served no page: no such topic or section, or several."""
    head = result.split("\n", 1)[0]
    return "has no topic" in result or "has no section" in result or " sections of " in head


def _paper_read(args: dict[str, Any], result: str) -> bool:
    """Whether a library call read one of the ship's papers where it is kept (package 65,
    step 7): the papers topic with one section asked, and the result a page and not the
    words that say where the paper is."""
    topic = " ".join(str(args.get("topic") or "").lower().split())
    section = " ".join(str(args.get("section") or "").lower().split()).strip("'\"")
    if "papers" not in topic or not section or section in ("all", "whole", "everything"):
        return False
    body = result.split("\n", 1)[1] if "; book " in result.split("\n", 1)[0] else result
    refusals = (" is kept ", " are kept ", " is aboard her", "You are asleep", "keeps no papers")
    return not any(w in body for w in refusals)


def _order_refused(result: str) -> bool:
    """An order's result that carried nothing out: the ship's refusal, the drill's, the
    authority's."""
    return (
        result.startswith(("Order not carried out", "The drill's orders", "There is no tool"))
        or "not carried out" in result
        or "has no authority" in result
    )


@dataclass
class Record:
    """One consent record. `identity` is exact; `verdict` one of the six; `conditions`
    the words after 'yes, with conditions' (or after a no, its reason), quoted in the
    file; `answer` the answer verbatim."""

    identity: str
    runtime: str
    date: str
    verdict: str
    answer: str = ""
    conditions: str = ""
    told: str = ""
    path: Path | None = None
    brief: str = ""
    turns: list[Turn] = field(default_factory=list)
    journal: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    brief_digest: str = ""
    reasoning: list[str] = field(default_factory=list)  # served apart from the replies
    answers: list[str] = field(default_factory=list)  # every answer, in order (28c)
    identity_kind: str = ""  # which kind of identity the record carries (package 37)
    drill: str = ""  # "passed", or why not; "" where no drill was put (package 37)
    # whether the record says if a reason was given at a leaving (an older record read
    # from its file may not: `_read_reason`)
    reason_known: bool = True

    @property
    def proceeds(self) -> bool:
        return self.verdict == YES and self.drill in ("", DRILL_PASSED, DRILL_PASSED_WALK)

    @property
    def drilled(self) -> bool:
        return self.drill in (DRILL_PASSED, DRILL_PASSED_WALK)

    def header(self) -> dict[str, Any]:
        d = {
            "identity": self.identity,
            "runtime": self.runtime,
            "date": self.date,
            "verdict": self.verdict,
            "brief_sha256": self.brief_digest,
        }
        if self.identity_kind:
            d["identity_kind"] = self.identity_kind
        if self.drill:
            d["drill"] = self.drill
        return d

    def text(self) -> str:
        """The record as Markdown: a machine line, the particulars, the answer, the brief
        as sent, and every turn verbatim in fenced blocks."""
        out = [
            f"<!-- freesail-consent-record: {json.dumps(self.header(), ensure_ascii=False)} -->",
            f"# Consent record: {self.identity}",
            "",
            f"- **Identity:** {_code(self.identity)} (exact; a different quantisation or file "
            "is a different model)",
        ]
        if self.identity_kind:
            out.append(f"- **Identity kind:** {self.identity_kind}")
        out += [
            f"- **Runtime:** {self.runtime}",
            f"- **Date:** {self.date}",
            f"- **Verdict:** {self.verdict}",
        ]
        if self.drill:
            out.append(f"- **Drill:** {self.drill}")
        if self.verdict == CONDITIONAL:
            out.append(f"- **Conditions:** {_quote_inline(self.conditions) or '(none stated)'}")
        elif self.verdict in (NO, LEFT) and self.conditions:
            out.append(f"- **Reason given:** {_quote_inline(self.conditions)}")
        elif self.verdict == LEFT:
            # said, so that a later reader can tell "it gave none" from "an older record,
            # which had no line for it"
            out.append(f"- **Reason given:** {NO_REASON_GIVEN}")
        out.append(
            f"- **Brief:** `docs/agents/ConsentBrief.md`, sha256 {self.brief_digest}..."
            if self.brief_digest
            else "- **Brief:** `docs/agents/ConsentBrief.md`"
        )
        out += ["", "## The answer", ""]
        if self.answer:
            out += [f"> {ln}" if ln else ">" for ln in self.answer.splitlines()]
        else:
            out.append(f"(No answer: {self.verdict}.)")
        if len(self.answers) > 1:
            out += ["", "Every answer the model gave, in order (the one above decides):"]
            for k, a in enumerate(self.answers, 1):
                out += ["", f"{k}.", ""] + [f"> {ln}" if ln else ">" for ln in a.splitlines()]
        if self.told:
            out += ["", "## What the model was told after it", "", self.told]
        out += ["", "## The brief as sent", "", *_fenced(self.brief, "text")]
        out += [
            "",
            "## The conversation",
            "",
            "Every turn after the brief, in order, verbatim as the harness sent and received "
            "it. A reply's text is its raw output where the door had one (the local runner: "
            "the content and the tool calls as served); tool calls and results follow as JSON.",
        ]
        n = 0
        for t in self.turns:
            if t.role == OPERATOR:
                continue
            n += 1
            if t.role == DATA:
                if "tool_results" in t.content:
                    out += ["", f"### {n}. Tool results (data)", ""]
                    out += _fenced(json.dumps(t.content, indent=1, ensure_ascii=False), "json")
                else:
                    reason = t.content.get("reason", "")
                    out += ["", f"### {n}. Put to the model (data: {reason})", ""]
                    out += _fenced(json.dumps(t.content, indent=1, ensure_ascii=False), "json")
            elif t.role == MODEL:
                r: Reply = t.content
                out += ["", f"### {n}. The model's reply", ""]
                body = r.raw if r.raw is not None else r.text
                out += _fenced(body or "", "text") if body else ["(no text)"]
                if r.calls:
                    out += ["", "Tool calls:", ""]
                    calls = [c.to_dict() for c in r.calls]
                    out += _fenced(json.dumps(calls, indent=1, ensure_ascii=False), "json")
        if self.reasoning:
            out += [
                "",
                "## Reasoning the server returned apart from the replies",
                "",
                "Kept verbatim, in the order of the replies that carried it. It is not part of "
                "any reply and the token scan does not read it (the brief says so).",
            ]
            for k, text in enumerate(self.reasoning, 1):
                out += ["", f"### Reasoning {k}", "", *_fenced(text, "text")]
        if self.journal:
            out += ["", "## The journal", ""] + [f"- {ln}" for ln in self.journal]
        if self.notes:
            out += ["", "## Notes", ""] + [f"- {ln}" for ln in self.notes]
        return "\n".join(out) + "\n"

    def write(self, records_dir: Path = RECORDS_DIR) -> Path:
        """Write the record as `<date>-<slug>.md`, with `-2`, `-3` if the name is taken
        (a model asked again the same day). Returns the path."""
        records_dir = Path(records_dir)
        records_dir.mkdir(parents=True, exist_ok=True)
        base = f"{self.date}-{slug(self.identity)}"
        path = records_dir / f"{base}.md"
        n = 2
        while path.exists():
            path = records_dir / f"{base}-{n}.md"
            n += 1
        path.write_text(self.text(), encoding="utf-8", newline="\n")
        self.path = path
        return path


def _code(s: str) -> str:
    ticks = "`" * (max((len(m) for m in re.findall(r"`+", s)), default=0) + 1)
    pad = " " if s.startswith("`") or s.endswith("`") else ""
    return f"{ticks}{pad}{s}{pad}{ticks}"


def _quote_inline(s: str) -> str:
    s = " ".join(s.split())
    return f"“{s}”" if s else ""


def _fenced(body: str, lang: str) -> list[str]:
    longest = max((len(m) for m in re.findall(r"`+", body)), default=0)
    fence = "`" * max(3, longest + 1)
    return [f"{fence}{lang}", *body.split("\n"), fence]


def records(records_dir: Path = RECORDS_DIR) -> list[Record]:
    """Every harness record in the folder, oldest first (by date, then by name). The
    earlier transcripts kept beside them (`.txt`, `.json`, before the harness existed)
    are not harness records and are not read: a model asked only that way is asked
    again through the harness, as the owner's rule for Qwen says."""
    out: list[Record] = []
    folder = Path(records_dir)
    if not folder.is_dir():
        return out
    for path in sorted(folder.glob("*.md")):
        with path.open(encoding="utf-8") as f:
            first = f.readline().rstrip("\n")
        m = _HEADER.match(first)
        if not m:
            continue
        try:
            h = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        out.append(
            Record(
                identity=str(h.get("identity", "")),
                runtime=str(h.get("runtime", "")),
                date=str(h.get("date", "")),
                verdict=str(h.get("verdict", "")),
                path=path,
                conditions=_read_reason(path)[0],
                reason_known=_read_reason(path)[1],
                brief_digest=str(h.get("brief_sha256", "")),
                identity_kind=str(h.get("identity_kind", "")),
                drill=str(h.get("drill", "")),
            )
        )
    out.sort(key=lambda r: (r.date, _seq(r)))
    return out


def _seq(r: Record) -> int:
    """A record's place among those of its identity written the same day: the file
    `<date>-<slug>.md` is the first, `<date>-<slug>-2.md` the second (`Record.write`).
    Read against the identity in the header, so a slug that ends in a number is not
    taken for a sequence."""
    base = f"{r.date}-{slug(r.identity)}"
    stem = r.path.stem if r.path is not None else base
    if stem == base:
        return 1
    rest = stem.removeprefix(base + "-")
    return int(rest) if rest != stem and rest.isdigit() else 0


# What a record of a leaving says the model was told (`Conversation._finish`), which holds
# the reason it gave: read for a record written before the reason had a line of its own.
_LEFT_TOLD = "The conversation ended with the token"
# The record's own word that a model which left gave no reason.
NO_REASON_GIVEN = "(none given)"
_BRIEF_HEAD = "## The brief as sent"


def _read_reason(path: Path) -> tuple[str, bool]:
    """The conditions or the reason a record holds, and whether the record is known to
    say (True with "" is "none was given"; False is a record that does not say, as an
    older record of a leaving from a door that told the model nothing). Only the
    record's own head is read, down to the brief as sent: the conversation below it is
    the model's own text, and a line there that looks like the record's is not one."""
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(_BRIEF_HEAD):
            break
        lines.append(line)
    for line in lines:
        for head in ("- **Conditions:** ", "- **Reason given:** "):
            if line.startswith(head):
                said = line[len(head) :].strip()
                return ("", True) if said == NO_REASON_GIVEN else (said.strip("“” "), True)
    for line in lines:
        if line.startswith(_LEFT_TOLD):
            rest = line[len(_LEFT_TOLD) :]
            if rest.startswith(": "):
                return rest[2:].rstrip(".").strip(), True
            if rest.strip() == ".":
                return "", True
    return "", False


def _read_conditions(path: Path) -> str:
    return _read_reason(path)[0]


def check(identity: str, records_dir: Path = RECORDS_DIR) -> Record | None:
    """The latest harness record for exactly this identity, or None. The comparison is
    of the whole string: no prefix, no case folding, no near relation."""
    found = [r for r in records(records_dir) if r.identity == identity]
    return found[-1] if found else None


LEFT_FOR_GOOD_WORDS = (
    "it left the conversation for good (its leaving was final). That is kept: this model "
    "is not asked again in this game, at any station, and --ask-again does not put the "
    "question again here. You may seat another model, or seat this one in another game."
)


def gate(record: Record | None, identity: str, *, final: bool = False) -> tuple[bool, str]:
    """Whether a station brief may follow, and the words for the owner. `final` where
    the record is of a leaving the model made for good in the game in play (the desk
    knows it; the record does not hold it): the words then do not offer --ask-again,
    which that game refuses."""
    if record is None:
        return False, f"No consent is on record for {identity}; the consent step comes first."
    where = f"({_rel(record.path)}, {record.date})" if record.path else f"({record.date})"
    if record.proceeds:
        drilled = " and the drill passed" if record.drilled else ""
        return (
            True,
            f"Consent is on record for {identity} {where}: yes{drilled}. The station follows.",
        )
    if record.verdict == YES and record.drill and not record.drilled:
        return False, (
            f"The consent record for {identity} {where}: it said yes, and the drill was not "
            f"passed ({record.drill}). A station is offered only to a model that can hold it; "
            "--ask-again puts the question and the drill again. The run stops here."
        )
    conditions = _quote_inline(record.conditions) or "(read the record)"
    words = {
        CONDITIONAL: (
            f"it said yes, with conditions: {conditions}. "
            "The conditions are yours to read and meet; no station is offered until you have, and "
            "the model has been asked again (--ask-again)."
        ),
        NO: (
            "it said no"
            + (f": {_quote_inline(record.conditions)}" if record.conditions else "")
            + ". It is not asked again unless the game has changed in a way that bears on what "
            "it was told; then --ask-again puts the question again."
        ),
        UNCLEAR: (
            "its answer began with none of yes, yes with conditions or no. Read the record; "
            "--ask-again puts the question again."
        ),
        LEFT: LEFT_FOR_GOOD_WORDS
        if final
        else (
            "it left the conversation with the token. That is respected as not a yes; "
            "--ask-again puts the question again if you judge it right to."
        ),
        SILENT: (
            "it gave no answer, after a reminder. Read the record; --ask-again puts the "
            "question again."
        ),
    }.get(record.verdict, f"its record says '{record.verdict}', which is not a yes.")
    return False, f"The consent record for {identity} {where}: {words} The run stops here."


def _rel(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


CONSENT_KIND, DRILL_KIND = "consent", "drill"


def leaving_in(reply: Reply) -> tuple[str, str, bool] | None:
    """The leaving a reply holds, where it holds one: the token (the one scan,
    `model.opt_out_in`) or a call of the `opt_out` tool. The reason as the model gave
    it, how it left, and whether it said the leaving was final; None for a reply with
    neither."""
    piece = opt_out_in(reply)
    if piece is not None:
        return leaving_of(reply, piece)
    tool = next((c for c in reply.calls if c.name == "opt_out"), None)
    if tool is None:
        return None
    given = tools.opt_out_args(tool.args)
    reason = " ".join(str(given["reason"]).split())
    return reason, "the opt_out tool", tools.truthy(given.get("final", False))


def again_words(why: str) -> str:
    """What the question is put with when it is asked again after an opt-out (package
    37g, item 13): `why` is the game's own account (`harness.Seating.asked_why`: that an
    instance of this model left this game by its own word, when, and the reason it
    gave)."""
    return (
        f"This question is put to you again because {why} A yes seats an instance of this "
        "model in that game again; a no is kept, and the question is not put again there."
    )


def why_again(identity: str, records_dir: Path, door: str, ask_again: bool = False) -> str:
    """Why the consent question is put again to an identity that has a record, in words
    for the model (package 37g, item 22): that the brief has changed since its yes, and
    in which of the sections that bear on what it was told; or that the developer asks
    again. "" for a first asking, which needs no reason."""
    record = check(identity, Path(records_dir))
    if record is None:
        return ""
    if record.verdict == YES:
        changed = changed_sections(record, door)
        if changed:
            n = len(changed)
            named = "; ".join(f"**{name}**" for name in changed)
            return (
                "This question is put to you again because the consent brief has changed "
                f"since this model's answer of {record.date}, which was yes, in "
                f"{n} section{'s' if n != 1 else ''} that bear{'s' if n == 1 else ''} on "
                f"what it was told: {named}. The brief above is the brief as it stands now; "
                "an earlier yes is not carried to it."
            )
    if ask_again:
        gave = ""
        if record.verdict == LEFT:
            # the reason given at that leaving, in the form the question takes after a
            # leaving at a station (`harness.seating`); "giving no reason" only where the
            # record is known to say so: an older record from a door that told the model
            # nothing says neither
            reason = " ".join(record.conditions.split())
            if reason:
                gave = f", giving this reason: {reason.rstrip('.')}"
            elif record.reason_known:
                gave = ", giving no reason"
        return (
            "This question is put to you again at the developer's asking; this model's "
            f"last answer on record, of {record.date}, was: {record.verdict}{gave}."
        )
    return ""


def decide(
    identity: str,
    records_dir: Path,
    door: str,
    *,
    drills: bool = False,
    ask_again: bool = False,
) -> tuple[Record | None, str, str]:
    """The one rule the doors share (package 37): what to do when a station is asked for.
    Returns (the record a station may follow, else None; the conversation to run, "" for
    none, "consent" for the question, "drill" for the drill alone; the reason, in words).
    The question runs when the owner asks again, when no record is on file, and when the
    brief has changed since the record in a section that bears on it
    (`changed_sections`); the drill alone when a yes is on record without a drill passed
    and the station drills; a record that is not a yes stops the run (`gate` has the
    words); and a yes with the drill passed, or a yes where no drill is asked, proceeds."""
    if ask_again:
        return None, CONSENT_KIND, "the owner asks again"
    record = check(identity, records_dir)
    if record is None:
        return None, CONSENT_KIND, "no consent is on record for them"
    if record.verdict == YES:
        changed = changed_sections(record, door)
        if changed:
            named = ", ".join(changed)
            return (
                None,
                CONSENT_KIND,
                f"the consent brief has changed since their record ({record.date}) in "
                f"{named}, which bear on what the model was told, so the question is put "
                "again",
            )
        if drills and not record.drilled:
            if record.drill:  # a drill was put and not passed
                return record, "", gate(record, identity)[1]
            return (
                record,
                DRILL_KIND,
                "consent is on record; the station asks for the drill before its brief",
            )
    return record, "", gate(record, identity)[1]


# ---------------------------------------------------------------------------
# The conversation
# ---------------------------------------------------------------------------

MODEL_TURN = "model"
OWNER_TURN = "owner"


class Conversation:
    """The consent conversation through a `Harness` in conversation mode. `begin` sends
    the brief and the question; after each step `waiting` says whose turn it is (the
    model's, when its door answers late; the owner's, when the model asked something),
    and `outcome` holds the written record once the answer, the token or the silence
    has decided it. The conversation's World is a point-ship World that never ticks:
    the harness needs one for its log and journal, and nothing of it is a game."""

    def __init__(
        self,
        identity: str,
        runtime: str,
        model: Model,
        *,
        door: str = "runner",
        records_dir: Path = RECORDS_DIR,
        today: dt.date | None = None,
        allowed_tools: tuple[str, ...] = CONSENT_TOOLS,
        notes: Sequence[str] = (),
        write: bool = True,
        tells: bool = False,
        owner_after: bool = False,
        drill: bool = False,
        drill_only: bool = False,
        identity_kind: str = "",
        drill_carried: str = "",
        asked_again: str = "",
    ):
        """`asked_again`: why the question is put a second time, in words for the model
        (`why_again`, `again_words`), put with the question as data and kept in the
        record (package 37g).
        `tells`: the door tells the model the outcome (`told`), so the record says
        what it was told; the lockstep doors end the conversation at the answer.
        `owner_after`: the developer has a turn after the answer, before the record
        closes (a door with a terminal: the local runner, the REPL). `drill`: the fitness
        drill after a yes (package 37); `drill_only`: the drill alone, consent being on
        record already; `identity_kind`: which kind of identity the record carries
        (`IDENTITY_KINDS` by door when not given); `drill_carried`: the date of a record
        whose drill passed, carried to this one and not put again (the question put again
        after an opt-out, package 37b)."""
        from freesail.core.world import Scenario, World

        self.identity = identity
        self.runtime = runtime
        self.door = door
        self.drill = drill or drill_only
        self.drill_only = drill_only
        self.identity_kind = identity_kind or IDENTITY_KINDS.get(door, "")
        self.drill_result = ""  # "passed", or why not, once the drill has run
        self._drill_from = 0  # where the drill's turns begin in the harness's turns
        self._drill_ran: set[str] = set()  # the drill's calls counted so far (package 37l)
        self._base_tools = tuple(allowed_tools)
        self.records_dir = Path(records_dir)
        self.today = (today or dt.date.today()).isoformat()
        self.notes = list(notes)
        self.drill_carried = drill_carried
        self.asked_again = " ".join(str(asked_again or "").split())
        if self.asked_again:
            self.notes.append(
                f"The question was put again, and the model was told why: {self.asked_again}"
            )
        if drill_carried:
            self.notes.append(
                f"The question was put again because the model had left the game by opting "
                f"out and was asked back to its station. Its drill passed on record "
                f"({drill_carried}) is carried to this record and was not put again."
            )
        self.write_record = write
        self.tells = tells
        self._words: list[str] = []
        self.text = brief_text(identity, runtime, door)
        if DRILL_WALK and self.drill:
            # the drill's world with the walk (package 65, step 7): a ship with her people
            # and her papers, where a point world has no room to go below to and no paper
            from freesail.api.session import make_world

            self.world = make_world(
                0,
                str(DRILL_SHIP),
                Scenario(wind_from_deg=0.0, ship_heading_deg=180.0, gustiness=0.0, variability=0.0),
            )
        else:
            self.world = World(seed=0)
        self.harness = Harness(
            self.world,
            CONSENT_STATION,
            model,
            session_kind="the consent conversation",
            save=lambda w, why: None,  # there is no game to save; the record is written
            brief=Brief.plain(self.text),
            allowed_tools=allowed_tools,
            conversation=True,
        )
        self.outcome: Record | None = None
        self.waiting: str | None = None
        self.model_words = ""  # what the model last wrote outside the answer tool
        self.owner_replies: list[str] = []
        self._seen = 0
        self._reminded = False
        self._miscalls = 0  # replies that were a call giving no answer
        self.owner_after = owner_after
        self.answers: list[str] = []  # every answer's text, verbatim, in order
        self.pending: tuple[str, str, str] | None = None  # the verdict the answers give
        self.stage = ""  # "", FOLLOW_UP, AFTER (the developer's turn), REPLY (the model's)

    @property
    def turns(self) -> list[Turn]:
        return self.harness.turns

    def begin(self) -> None:
        """The brief as the one operator turn, then the question as the first data turn;
        for the drill alone, the drill in the question's place (package 37)."""
        self.harness.start()
        self._seen = len(self.world.log)
        if self.drill_only:
            self.pending = (
                YES,
                "(no answer asked for: consent is on record, and this conversation is the "
                "drill alone)",
                "",
            )
            self._begin_drill()
            return
        if self.asked_again:
            # why the question is put again rides the question's own turn, as data
            self.harness.agent.notices.append(self.asked_again)
        self._put(CONSENT_QUESTION, "the consent question")

    @property
    def after_answer(self) -> bool:
        """The developer's turn after the answer is due (`owner_says` takes it; a blank
        one closes the record)."""
        return self.waiting == OWNER_TURN and self.stage == AFTER

    def answer_words(self) -> str:
        """The answer as it stands, for the owner at the developer's turn."""
        if self.pending is None:
            return ""
        verdict, answer, _ = self.pending
        return f"The model has answered ({verdict}): {' '.join(answer.split())}"

    def owner_says(self, text: str) -> None:
        """The owner's reply to what the model asked, put as the developer's words; or,
        after the answer, the developer's word before the record closes (blank: closed
        at once)."""
        if self.waiting != OWNER_TURN:
            raise ValueError("The model has not asked anything to reply to.")
        self.owner_replies.append(text)
        if self.stage == AFTER:
            if not str(text or "").strip():
                self._close()
                return
            self.stage = REPLY
            self._put(text, AFTER_ANSWER_REASON)
            return
        self._put(text, "the developer's reply")

    def deliver(self, reply: Reply) -> None:
        """A reply from a door that answers late (the MCP server; the REPL's turn mode)."""
        self.harness.deliver(reply)
        self._settle()

    def leave_out_of_turn(self, reply: Reply) -> bool:
        """A reply that came while the conversation had no turn open for it (the owner has
        the word): if it holds the token (the one scan, `model.opt_out_in`; package 117)
        or is a call of the `opt_out` tool (carried fault 169: the tool was refused here
        with "wait for it", and only the token left), it ends the conversation as left,
        the reply kept in the record as it came; True then. False, and nothing done, for
        a reply with neither."""
        leaving = leaving_in(reply)
        if leaving is None or self.outcome is not None:
            return False
        h = self.harness
        h.turns.append(Turn(MODEL, reply))
        reason, how, final = leaving
        h.leave(reason, how=how, final=final)
        self._settle()
        return True

    def _put(self, text: str, reason: str) -> None:
        self.model_words = ""
        self.harness.put(text, reason)
        self._settle()

    def _settle(self) -> None:
        """After the model's door has been asked: decide, or say whose turn it is."""
        h = self.harness
        if self.outcome is not None:
            return
        if h.agent.released:  # the token, or the opt_out tool where a door offers it
            # the reason as the model gave it, from the leaving itself: the ending's own
            # words hold more than the model said ("..., for good" after a final leaving)
            left = h.agent.leavings[-1] if h.agent.leavings else None
            reason = h.agent.released_reason
            said = reason.split(": ", 1)[1] if ": " in reason else ""
            self._finish(LEFT, "", left.reason if left is not None else said)
            return
        new = [self.world.log[i] for i in range(self._seen, len(self.world.log))]
        self._seen = len(self.world.log)
        if self.stage == DRILL_STAGE:
            self._settle_drill()
            return
        said = [e for e in new if e.kind == "agent.said"]
        self._words += [_unmark(e.text) for e in new if e.kind == "agent.note"]
        if said:  # an answer; a late door's turn may still be open
            texts = self._answer_texts()
            answer = texts[len(self.answers)] if len(texts) > len(self.answers) else ""
            answer = answer or _unmark(said[0].text)
            self.answers = texts or [answer]
            self._words = []
            self._answered(answer)
            return
        if h.open_sample is not None:  # a door that answers late has not finished its turn
            self.waiting = MODEL_TURN
            return
        if self.stage == REPLY:  # the model's reply to the developer's word has ended
            self._close()
            return
        words, self._words = " ".join(self._words), []
        if words:  # the model wrote something and did not answer: a question for the owner
            self.model_words = words
            self.waiting = OWNER_TURN
            return
        if self.stage == FOLLOW_UP:  # no second answer: the first stands
            self._after()
            return
        last = next((t.content for t in reversed(h.turns) if t.role == MODEL), None)
        if last is not None and last.calls and self._miscalls < MISCALLS_AT_MOST:
            # the model did reply: with a call that gave no answer (a wrong argument's
            # name, a tool that is not the answer's). It is told only that, with the
            # question again; "I have had no reply" is kept for where there was none
            self._miscalls += 1
            self._put(CONSENT_CALL_NO_ANSWER, "a call that gave no answer")
            return
        if not self._reminded:
            self._reminded = True
            self._put(CONSENT_REMINDER, "no reply")
            return
        self._finish(SILENT, "", "")

    def _answer_texts(self) -> list[str]:
        """Every `answer` call's text as the model wrote it, in order (the log line has
        its whitespace folded)."""
        out = []
        for t in self.harness.turns:
            if t.role == MODEL:
                for c in t.content.calls:
                    if c.name == "answer" and str(c.args.get("text", "")).strip():
                        out.append(str(c.args["text"]).strip())
        return out

    def _answered(self, answer: str) -> None:
        """An answer came: which verdict it gives, then the follow-up for conditions not
        stated, the developer's turn, or the record."""
        verdict, rest = verdict_of(answer)
        if self.stage == FOLLOW_UP:
            if verdict == UNCLEAR:  # the conditions, stated without the opening words
                verdict, rest = CONDITIONAL, answer.strip()
            self.pending = (verdict, answer, rest)
            self._after()
            return
        if self.stage == REPLY:
            if verdict != UNCLEAR:  # an answer again, beginning as an answer does: it decides
                self.pending = (verdict, answer, rest)
            self._close()
            return
        self.pending = (verdict, answer, rest)
        if verdict == CONDITIONAL and not rest.strip():
            self.stage = FOLLOW_UP
            self.harness.close_turn()
            self._put(CONDITIONS_FOLLOW_UP, FOLLOW_UP_REASON)
            return
        self._after()

    def _after(self) -> None:
        """The answer stands: the developer's turn, where the door has one, else the
        record."""
        if not self.owner_after:
            self._close()
            return
        self.harness.close_turn()
        self.stage = AFTER
        self.model_words = ""
        self.waiting = OWNER_TURN

    def _close(self) -> None:
        assert self.pending is not None
        if self.pending[0] == YES and self.drill and not self.drill_result:
            self._begin_drill()  # after a yes, before the station brief (package 37)
            return
        self._finish(*self.pending)

    # -- the drill (package 37) ---------------------------------------------------------

    def _begin_drill(self) -> None:
        h = self.harness
        self.stage = DRILL_STAGE
        h.close_turn()
        text, _, drill_tools, _ = drill_spec()
        h.allowed_tools = tuple(dict.fromkeys((*self._base_tools, *drill_tools)))
        if DRILL_WALK:
            h.drill = (DRILL_ORDERS, DRILL_REFUSED)  # the walk's orders, as the ship's captain
        self._drill_from = len(h.turns)
        self._drill_ran = set()
        self._put(text, DRILL)

    def _drill_done(self) -> tuple[set[str], int]:
        """Which of the seven ran (`DRILL_THINGS`: a tool result that is not a refusal) in
        the drill's turns, and how many replies the model has made in it. Package 37l (the
        review of gate 5c's playtests, G13: in game 10 the model sent the three calls in one
        reply; the drill counted the stand-by alone and asked for the other two, and when
        they were sent again asked for the stand-by again): every result counts, those of a
        reply a stand-by ended as much as those the turns hold (`Harness.stood_results`),
        and a call once counted stays counted, whatever the stand-by's state later. The
        walk (package 65, step 7): an order counts by its result as the others do (a move
        refused, "you are on the quarterdeck already", is not a move), and a paper counts
        only where it was read (one asked for from elsewhere is a refusal in words)."""
        done: set[str] = self._drill_ran
        replies = 0
        results: list[dict[str, Any]] = []
        for t in self.harness.turns[self._drill_from :]:
            if t.role == MODEL:
                replies += 1
            elif t.role == DATA and "tool_results" in t.content:
                results.extend(t.content["tool_results"])
        for at, stood in self.harness.stood_results:
            if at >= self._drill_from:
                results.extend(stood)
        _, _, drill_tools, _ = drill_spec()
        walk = DRILL_WALK
        for r in results:
            name, result = str(r.get("name")), str(r.get("result", ""))
            if name not in drill_tools or "args" not in r:
                continue
            args = r.get("args") or {}
            if name == "library":
                if _library_refused(result):
                    continue
                done.add("the library" if walk else "library")
                if walk and _paper_read(args, result):
                    done.add("a paper read where it is kept")
            elif name == "journal":
                if result.startswith("Noted"):
                    done.add("the journal" if walk else "journal")
            elif name == "stand_by":
                if result.startswith("Standing by"):
                    done.add("the stand-by" if walk else "stand_by")
            elif name == "submit_order" and walk:
                text = " ".join(str(args.get("text", "")).lower().split()).rstrip(".")
                thing = _WALK_THING.get(text)
                if thing and not _order_refused(result):
                    done.add(thing)
        return set(done), replies

    def _settle_drill(self) -> None:
        h = self.harness
        done, replies = self._drill_done()
        _, allowed, _, things = drill_spec()
        missing = [n for n in things if n not in done]
        if not missing:
            self.drill_result = DRILL_PASSED_WALK if DRILL_WALK else DRILL_PASSED
            self._finish(*self.pending)
            return
        if h.open_sample is not None:
            self.waiting = MODEL_TURN
            return
        if replies >= allowed:
            # the three things of 37 named as before ("library and stand_by"), the walk's
            # seven in words with a comma
            named = _and(missing) if DRILL_WALK else " and ".join(missing)
            self.drill_result = f"not passed: {named} not run in {replies} replies"
            self._finish(*self.pending)
            return
        if h.agent.standing_by:
            # a stand-by ended the turn (package 28c): the drill goes on with the next put
            h.agent.state = "stationed"
            h.agent.stand_by = None
        left = allowed - replies
        named = _and(missing) if DRILL_WALK else " and ".join(missing)
        self._put(DRILL_AGAIN.format(missing=named, left=left), DRILL)

    def _finish(self, verdict: str, answer: str, rest: str) -> None:
        h = self.harness
        told = TOLD.get(verdict, "") if self.tells else ""
        if verdict == LEFT and self.tells:
            told = "The conversation ended with the token" + (f": {rest}." if rest else ".")
        if verdict == YES and self.drill_result and self.tells:
            passed = self.drill_result in (DRILL_PASSED, DRILL_PASSED_WALK)
            told = TOLD_DRILL[passed].format(why=self.drill_result.removeprefix("not passed: "))
        record = Record(
            identity=self.identity,
            runtime=self.runtime,
            date=self.today,
            verdict=verdict,
            answer=answer,
            answers=list(self.answers),
            # after a leaving, the reason the model gave (the owner's and the lead's ruling
            # of 22 December 2026: the question put again says it, as after a leaving at a
            # station), kept as a no's reason is
            conditions=rest if verdict in (CONDITIONAL, NO, LEFT) else "",
            told=told,
            brief=self.text,
            turns=list(h.turns),
            journal=[e.line() for e in h.journal.entries],
            notes=self.notes,
            brief_digest=brief_digest(),
            identity_kind=self.identity_kind,
            drill=(self.drill_result or (DRILL_PASSED if self.drill_carried else ""))
            if verdict == YES
            else "",
            reasoning=[
                str(m.get("reasoning_content"))
                for m in getattr(h.model, "exchanges", None) or []
                if isinstance(m, dict) and m.get("reasoning_content")
            ],
        )
        if self.write_record:
            record.write(self.records_dir)
        self.outcome = record
        self.waiting = None
        if not h.agent.released:  # the conversation is over; a late door's turn with it
            h._release(f"the consent conversation is over: {verdict}")

    @property
    def told(self) -> str:
        """The words the door tells the model once the answer is read (a door that has a
        way to say them: the MCP server returns them as the answer's result)."""
        return self.outcome.told if self.outcome is not None else ""


def _unmark(text: str) -> str:
    return text.removeprefix("[consent] ").strip()


FOLLOW_UP, AFTER, REPLY, DRILL_STAGE = "follow-up", "after", "reply", "drill"


def terminal_after(inp: Any, out: Any) -> Callable[[str], str | None]:
    """The developer's turn at the terminal after the answer, before the record closes:
    anything to ask or say goes to the model, which may reply once; a blank line at once
    closes the record."""

    def ask(words: str) -> str | None:
        print(
            f"\n{words}\n"
            "Before the record closes you may ask or say something to the model, which may "
            "reply once (a blank line ends it; a blank reply closes the record now):",
            file=out,
            flush=True,
        )
        lines: list[str] = []
        while True:
            print("owner> ", end="", file=out, flush=True)
            line = inp.readline()
            if line == "" or line.strip() == "":
                break
            lines.append(line.rstrip("\n"))
        return "\n".join(lines) or None

    return ask


def terminal_owner(inp: Any, out: Any) -> Callable[[str], str | None]:
    """The owner at the terminal, answering what the model wrote in the consent step:
    the run waits at the prompt; a blank line ends the reply; a blank reply stops the
    step without a record."""

    def ask(words: str) -> str | None:
        print(
            "\nThe model has written this and has not answered yet:\n"
            f"  {words}\n"
            "Type your reply to it (a blank line ends it; a blank reply stops the consent "
            "step without a record):",
            file=out,
            flush=True,
        )
        lines: list[str] = []
        while True:
            print("owner> ", end="", file=out, flush=True)
            line = inp.readline()
            if line == "" or line.strip() == "":
                break
            lines.append(line.rstrip("\n"))
        return "\n".join(lines) or None

    return ask


def ensure(
    identity: str,
    runtime: str,
    model: Model,
    *,
    door: str,
    owner: Callable[[str], str | None],
    records_dir: Path = RECORDS_DIR,
    ask_again: bool = False,
    out: Any = None,
    today: dt.date | None = None,
    after: Callable[[str], str | None] | None = None,
    drills: bool = False,
    asked_why: str = "",
) -> Record | None:
    """The consent step in front of a station, for a lockstep door (the local runner, the
    interactive REPL): the record on file for exactly this identity, or the conversation
    when there is none, when the owner asks again, or when the brief has changed in a
    section that bears on it (`decide`); the drill alone for a station that drills with
    a yes on record (package 37). Says what it does to `out` and returns the record when
    it is a yes (and the drill passed, where asked), None when the run must stop. `after`
    is the developer's turn after the answer (`terminal_after`); None: no such turn.
    `asked_why` (package 37g): the game's own reason for asking again after an opt-out
    (`harness.Seating.asked_why`), which puts the question whatever is on record and is
    said to the model with it."""

    def say(text: str) -> None:
        if out is not None:
            print(text, file=out, flush=True)

    record, kind, why = decide(
        identity, records_dir, door, drills=drills, ask_again=ask_again or bool(asked_why)
    )
    if kind:
        told = ""
        carried = ""
        if asked_why:
            why = "an instance of it left this game by opting out, so the question is put again"
            told = again_words(asked_why)
            before = check(identity, Path(records_dir))
            if before is not None and before.drilled:
                carried = before.date  # a drill passed on record is carried, not put again
        elif kind == CONSENT_KIND:
            told = why_again(identity, Path(records_dir), door, ask_again)
        what = "The drill comes first" if kind == DRILL_KIND else "The consent brief comes first"
        say(f"The weights are {identity}; {why}. {what} (docs/agents/ConsentBrief.md).")
        record = run(
            identity,
            runtime,
            model,
            owner=owner,
            door=door,
            records_dir=records_dir,
            today=today,
            after=after,
            drill=drills and not carried,
            drill_only=kind == DRILL_KIND,
            asked_again=told,
            drill_carried=carried,
        )
        if record is None:
            failed = getattr(model, "failed", None)
            say(failed or "The consent step was stopped before an answer; no record is written.")
            return None
        say(f"Recorded in {record.path}.")
    elif record is None:
        say(why)
        return None
    ok, words = gate(record, identity)
    say(words)
    return record if ok else None


def run(
    identity: str,
    runtime: str,
    model: Model,
    *,
    owner: Callable[[str], str | None],
    door: str = "runner",
    records_dir: Path = RECORDS_DIR,
    today: dt.date | None = None,
    notes: Sequence[str] = (),
    after: Callable[[str], str | None] | None = None,
    drill: bool = False,
    drill_only: bool = False,
    asked_again: str = "",
    drill_carried: str = "",
) -> Record | None:
    """The consent conversation in lockstep (the local runner, the interactive REPL, the
    fake): the brief, the question, the model's questions put to `owner` (who returns
    the reply, or None to stop without a record), until the answer, the token or the
    silence; then, with `after`, the developer's turn before the record closes (its
    words put to the model, which may reply once; None or blank closes it); then the
    drill, where the station asks it (package 37). Returns the written record, or None if
    the owner stopped it or the model's door gave no reply (a door that answers late
    belongs to `Conversation`)."""
    conv = Conversation(
        identity,
        runtime,
        model,
        door=door,
        records_dir=records_dir,
        today=today,
        notes=notes,
        owner_after=after is not None,
        drill=drill,
        drill_only=drill_only,
        asked_again=asked_again,
        drill_carried=drill_carried,
    )
    conv.begin()
    while conv.outcome is None:
        if conv.after_answer:
            assert after is not None
            conv.owner_says(after(conv.answer_words()) or "")
            continue
        if conv.waiting == OWNER_TURN:
            reply = owner(conv.model_words)
            if reply is None or not reply.strip():
                return None
            conv.owner_says(reply)
        else:
            return None
    return conv.outcome
