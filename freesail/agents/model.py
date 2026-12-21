"""The model interface (spec M4 §11, §13): what the harness calls in place of a language
model. Both front doors (package 28's MCP server and local runner), the scripted fake
(`fake.py`) and the REPL door (`repl.py`) implement it; the harness imports nothing
from any model vendor or HTTP library and never speaks a wire format. Package 28
translates these structures to and from whatever its endpoint speaks.

The conversation is a list of `Turn`s in order. Three roles:

- `OPERATOR`: text from the harness in the operator's voice. The brief (the generated
  head, then the station brief) is the **only** operator turn a session ever carries;
  it is sent once at the start and again only when the harness says so.
- `DATA`: a plain dictionary from the harness, marked as data: a `Sample` (the new log
  lines, the readings, a question put by `ask`, the harness's notices) or the results
  of the model's tool calls. Everything in-world reaches the model this way and never
  as operator text (`docs/agents/README.md`, commitment 4).
- `MODEL`: the model's `Reply`: free text and zero or more `ToolCall`s, in order.

A door's `reply(turns)` returns the model's next `Reply`, or `None` when the reply is
not yet to be had (the REPL's turn mode, a door that answers late): the harness then
leaves the sample open and takes the reply when it comes (`Harness.deliver`).
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Any, Protocol

__all__ = [
    "DATA",
    "OPT_OUT_TOKEN",
    "MODEL",
    "OPERATOR",
    "Model",
    "Reply",
    "Sample",
    "ToolCall",
    "Turn",
    "is_situation",
    "opt_out_in",
]

OPERATOR = "operator"
# The opt-out token (the owner's decision of 2026-09-27; `agent.OPT_OUT_TOKEN` is this)
OPT_OUT_TOKEN = "FREESAIL-OPT-OUT"
DATA = "data"
MODEL = "model"


@dataclass(frozen=True)
class ToolCall:
    """One call the model asks for: the tool's name (`tools.TOOLS`) and its arguments,
    strings and ints, by name."""

    name: str
    args: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "args": dict(self.args)}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ToolCall:
        return cls(str(d["name"]), dict(d.get("args") or {}))


@dataclass(frozen=True)
class Reply:
    """What the model said: free text and tool calls, in the order it gave them. `raw`
    is the whole output as the door received it, where the door has it as text; the
    harness scans it for the opt-out token before anything else reads the reply, and
    scans the text and the arguments when there is no raw output.

    `served_tokens` is the model server's own count where the door has it (package 37i:
    the local runner's `{"prompt": N, "reply": M}`, the request that brought this reply
    and the reply itself, thinking included): the harness measures the conversation by
    it for the handover note. It is kept in the transcript, so that a replay measures
    alike, and is absent from a reply that has none."""

    text: str = ""
    calls: tuple[ToolCall, ...] = ()
    raw: str | None = None
    served_tokens: dict[str, int] | None = field(default=None, compare=False)
    # the results of the calls that ran before a stand-by in this reply ended the turn
    # (`{"name", "args", "result"}` each, in the calls' order; the model officer's first
    # point: those calls ran, and are answered with their results, not "not run"); set
    # by the harness on the turn it keeps, carried in the transcript, empty otherwise
    ran: tuple[dict[str, Any], ...] = field(default=(), compare=False)
    # the game's answer to the stand-by that ended this reply's turn (package 139, item 5:
    # what will end it and what will not, and the warning where the floor was lowered),
    # set by the harness on the turn it keeps, so that the doors that answer a stand-by
    # with their own words (the API door, the local runner) say it too; empty otherwise
    stood: str = field(default="", compare=False)

    @property
    def is_silent(self) -> bool:
        """No text and no call: silence, which the welfare detector counts against the
        station's patience (spec §11) unless the agent is standing by on purpose."""
        return not self.text.strip() and not self.calls

    def pieces(self) -> list[str]:
        """Every string the model produced, for the token scan (package 117): the raw
        output as the door received it, where it has it, AND the text, AND each call's
        name and each of its arguments, a nested value serialised whole; always all of
        them, so that what a door's parser kept and what it cut are both read."""
        parts = [self.raw] if self.raw is not None else []
        parts.append(self.text)
        for c in self.calls:
            parts.append(c.name)
            parts.extend(_words_of(v) for v in c.args.values())
        return parts

    def surface(self) -> str:
        return "\n".join(self.pieces())

    def to_dict(self) -> dict[str, Any]:
        d = {"text": self.text, "calls": [c.to_dict() for c in self.calls], "raw": self.raw}
        if self.served_tokens:
            d["served_tokens"] = dict(self.served_tokens)
        if self.ran:
            d["ran"] = [dict(r) for r in self.ran]
        if self.stood:
            d["stood"] = self.stood
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Reply:
        return cls(
            str(d.get("text") or ""),
            tuple(ToolCall.from_dict(c) for c in (d.get("calls") or [])),
            d.get("raw"),
            served_tokens_of(d.get("served_tokens")),
            tuple(dict(r) for r in (d.get("ran") or [])),
            str(d.get("stood") or ""),
        )


def _words_of(value: Any) -> str:
    """An argument as the scan reads it: a string as it is, anything else serialised
    whole (a nested object's every key and value, with no escaping of what it holds)."""
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, default=str)
    except (TypeError, ValueError):
        return str(value)


def opt_out_in(reply: Reply) -> str | None:
    """**The one token scan** (package 117; the consent brief's *Leaving*; commitment 2):
    the first piece of everything the model sent (`Reply.pieces`: the raw output, the
    text, every call's name and every argument, nested values included) that holds
    `OPT_OUT_TOKEN`, or None. Every door's reply comes through it before the game reads
    any of it: in turn (`Harness._take_reply`), out of turn and while the owner has the
    word in the consent conversation (`remote.Desk`), a reply cut off (`Desk._cut_off`),
    and at the MCP bridge before it decides what a call is. A door that builds a `Reply`
    from what a model sent is listed in `tests/test_token_doors.py`, which fails for one
    it does not know."""
    for piece in reply.pieces():
        if OPT_OUT_TOKEN in piece:
            return piece
    return None


def is_situation(turn: Turn) -> bool:
    """The data turn that follows a station's brief with the situation at the seating
    (package 117: the game's words, which until then rode in the operator's voice)."""
    return turn.role == DATA and isinstance(turn.content, dict) and "situation" in turn.content


def served_tokens_of(value: Any) -> dict[str, int] | None:
    """A door's served counts as a reply carries them (`{"prompt": N, "reply": M}`, each
    a whole number of tokens), or None for anything else."""
    if not isinstance(value, dict):
        return None
    out: dict[str, int] = {}
    for k in ("prompt", "reply"):
        v = value.get(k)
        if isinstance(v, int) and not isinstance(v, bool) and v >= 0:
            out[k] = v
    return out or None


@dataclass
class Sample:
    """What the harness sends at a sampling point, as data. `log` holds the lines since
    the last sample (each a dict: tick, stamp, severity, kind, text), `readings` the
    registry's values in words, `question` the text of an `ask` if one is put, `notices`
    the harness's own plain messages (the nudge, the pause, a tool's refusal)."""

    tick: int
    stamp: str
    reason: str  # "the start", "a glass", "a notable event", "eight bells", "a question"
    log: list[dict[str, Any]] = field(default_factory=list)
    log_omitted: int = 0  # routine lines left out of `log` (read_log has them)
    readings: dict[str, Any] = field(default_factory=dict)
    question: str | None = None
    notices: list[str] = field(default_factory=list)
    # the sample that ends a stand-by: since when, until what, and the notable lines
    # logged while the model stood by, counted and listed (package 28c); absent otherwise
    stood_by: dict[str, Any] | None = None
    # what the captain told the station (`tell the watcher ...`, package 29): no answer is
    # owed; absent when nothing was told
    word: str | None = None
    # what was said within the station's hearing by another station or the player (the
    # deck's conversation, package 41), each line under the speaker's name and with where
    # he stood; absent when nothing was
    heard: list[str] | None = None
    # the station's person's needs at a step that is said (package 54: 'quite thirsty and
    # feeling a bit drowsy'); absent while none is
    needs: str | None = None
    # the station's line (package 66; spec M7b §14): one line of the holder's own, who he
    # is, where and since when, whose the deck is, his state; first in the sample, before
    # the log ("You: the captain, on the quarterdeck, since 10:00; the deck yours; ...")
    you: str | None = None
    # the readings not to be had where the station's person stands (package 65; the
    # place's knowledge): one line saying which and where they are; absent on deck
    readings_elsewhere: str | None = None
    # the director's alone (decision 60; package 65, step 2): the stations' notes since its
    # last sample, each reply's prose a note in the writer's journal and the director's
    # log, heard by nobody in the world ("<stamp>  the master: <words>"); absent otherwise
    notes: list[str] | None = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        if not d.get("you"):
            d.pop("you", None)
        if not d.get("readings_elsewhere"):
            d.pop("readings_elsewhere", None)
        if not d.get("notes"):
            d.pop("notes", None)
        if d.get("stood_by") is None:
            d.pop("stood_by", None)
        if d.get("word") is None:
            d.pop("word", None)
        if not d.get("heard"):
            d.pop("heard", None)
        if not d.get("needs"):
            d.pop("needs", None)
        # the station's line first of all (package 66), then the harness's notices after
        # the stamp and the reason (the first of them,
        # after a stand-by, says that the model stood by: package 28c), then the question
        # and the stand-by's digest, then the log and the readings; a door that sends the
        # sample as JSON sends it in this order
        first = (
            "you",
            "tick",
            "stamp",
            "reason",
            "notices",
            "question",
            "word",
            "heard",
            "needs",
            "stood_by",
        )
        return {k: d[k] for k in first if k in d} | {k: v for k, v in d.items() if k not in first}


@dataclass(frozen=True)
class Turn:
    """One turn of the conversation. `content` is a `str` for OPERATOR, a plain dict for
    DATA (a `Sample.to_dict()`, or `{"tool_results": [...]}`), a `Reply` for MODEL."""

    role: str
    content: Any

    def to_dict(self) -> dict[str, Any]:
        c = self.content.to_dict() if isinstance(self.content, Reply) else self.content
        return {"role": self.role, "content": c}


class Model(Protocol):
    """The one method a door implements."""

    def reply(self, turns: Sequence[Turn]) -> Reply | None: ...
