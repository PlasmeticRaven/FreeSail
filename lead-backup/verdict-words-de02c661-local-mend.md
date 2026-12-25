# The words reader's tried mend on de02c661 (a diff, kept as text; not applied by the lead)

```diff
--- freesail/world/leave.py	2026-12-25 05:01:19.422324681 +0000
+++ SCRATCH/revJoinedWords/leave_cure.py	2026-12-25 05:35:27.613417092 +0000
@@ -101,7 +101,7 @@
 _NO_FORBIDDING = re.compile(
     r"\b(?:why (?:not|don t you|do you not)|(?:do not|don t|never|not) (?:fail|forget|hesitate"
     r"|mind|worry|wait|call)|never mind|now or never|(?:without|with no) (?:\w+ )?delay"
-    r"|no (?:doubt|matter|problem|trouble|sooner)|if not|not only"
+    r"|no (?:doubt|matter|problem|trouble|sooner)|if not|not only|(?:not|no) (?:more|less) than"
     r"|not (?:before|till|until|later than)(?! i\b))\b"
 )
 _THE_CASE = re.compile(r"\b(?:if|when|while|since|because|as long as|until|till)\b.*$")
@@ -162,6 +162,7 @@
 _ONLY_HIS = re.compile(_OF_HIM)
 _BEFORE_HIS_WORD = re.compile(r"\bonly\b|\bwait\w*(?: to)?$")
 _AT_HIS_WORD = re.compile(rf"\b(?:{_HIS_WORD})\b")
+_TILL_HIS_WORD = re.compile(rf" (?:only )?(?:{_HIS_WORD})\b.*$")
 _HOLDS_THE_LAST = re.compile(
     rf"^(?:(?:but|and|only) )*(?:{_HIS_WORD})\b"
     rf"|^(?:(?:but|and) )*(?=only (?:after|when|if|once|on|at|by|with)\b){_OF_HIM}"
@@ -238,7 +239,9 @@
 _NO_ORDER_AFTER = re.compile(
     r"\b(?:the|a|an|(?<!have )(?<!let )her|his|its|our|their|my|your|this|that|these|those|of|with"
     r"|in|on|from|at|under|over|into|upon|about|(?<!orders )are|is|am|was|were|be|been|being"
-    r"|has|have|had|having|does|did|she|he|it|they|who|which|what)$"
+    r"|has|have|had|having|does|did|she|he|it|they|who|which|what"
+    # what the captain does himself: "till I come up"
+    r"|(?:till|until|when|whenever|before|once|if|while|unless|after|as soon as) i)$"
 )
 # What stands before an order in its clause where he plainly asks for it: every word of it one of
 # these, one way of asking after another. After such an order need not name its thing ("trim",
@@ -567,6 +570,11 @@
                 run += [*([n.joint] if n.joint not in ("", ",") else []), *n.words.split()]
                 ends.append(len(run))
             took = _order_at(run, ends, read, c.struck == ASKS)
+            if took and last and c.joint and not last[0].gives and took[0] and took[0] < ends[0]:
+                # "...or the main royal till the hands come up"
+                each = _other(read, last[1], " ".join(run[: took[0]]), clauses[k:])
+                if each is not None:
+                    out.append(Heard(each, False, last[0].timed))
             own = _by_its_words(ship, vocab, run, ends)
             if own is not None and (took is None or own[0] <= took[0]):
                 at, text, n, how = own
@@ -582,15 +590,20 @@
             if took is None:
                 if last is not None and c.joint:
                     before = last[0]
-                    for text in _of_things(last[1], c.words, [] if before.gives else clauses[k:]):
-                        again = read(text.split(), [len(text.split())])
-                        if again and _said_all(again[0], text) and read.strict(again[0]):
-                            # "clew up the foresail and the topgallants"
-                            out.append(Heard(again[0], before.gives, before.timed))
-                            break
+                    # "the royals only with my leave": of the royals
+                    thing = _TILL_HIS_WORD.sub("", c.words) if before.gives else c.words
+                    held = before.gives and (c.struck in (BARS, HOLDS) or _waits(c.words))
+                    whole = clauses[k:] if held or not before.gives else []
+                    each = _other(read, last[1], thing, whole)
+                    if each is not None:
+                        # "clew up the foresail and the topgallants"
+                        out.append(Heard(each, before.gives and not held, before.timed))
+                        if held:  # "let go the small bower and the best bower when I give the word"
+                            out = [x._replace(gives=False) if x is before else x for x in out]
                 elif c.struck == BARS or _FORBID.search(_NO_FORBIDDING.sub(" ", c.words)):
                     # "do not set the fore or main royal": of what the last of them names
-                    own_, ends_ = c.words.split(), _last_words(clauses[k:])
+                    own_ = [w for w in c.words.split() if w != "either"]
+                    ends_ = _last_words(clauses[k:])
                     for words_ in ([*own_, *end.split()] for end in ends_):
                         took = _order_at(words_, [len(words_)], read)
                         # its verb is his in this clause: not "no, weigh anchor"
@@ -604,6 +617,13 @@
             used = next((i + 1 for i, e in enumerate(ends) if at + n <= e), len(ends))
             head, rest = " ".join(run[:at]), " ".join(run[at + n : ends[used - 1]])
             how = how if how == BARS else c.struck or how
+            if used > 1 and how in (ASKS, TALK):
+                # what is said after the last of them bears on them all: "set the jib and the royals
+                # when I give the word", "..., but not till I say"
+                if _TAKEN_AFTER.search(_NO_FORBIDDING.sub(" ", rest)):
+                    how = BARS
+                elif clauses[k + used - 1].struck == HOLDS or _waits(rest):
+                    how = HOLDS
             asks = how in (ASKS, TALK)
             if order.verb == "belay that" and not _gear(ship, text):
                 # his word taken back in the grammar's other words ("avast there"), and never an
@@ -629,6 +649,21 @@
                     again = read(each.split(), [len(each.split())])
                     if again and again[0] == each and not _gear(ship, each) <= _gear(ship, text):
                         out.append(Heard(each, heard.gives, heard.timed))
+            if not asks:
+                # a "no" and a wait reach every thing after it: "do not steer north, west or south",
+                # "steer north or west when I give the word"
+                parts = [run[at : ends[0]], *(x.words.split() for x in clauses[k + 1 : k + used])]
+                others = [" ".join(x) for x in parts if used > 1] + re.split(r"\bn?or ", rest)[1:]
+                for words_ in others:
+                    if (each := _other(read, order, words_, clauses[k:])) is not None:
+                        out.append(Heard(each, False, heard.timed))
+                if not order.object:
+                    # "do not let go or slip the best bower"
+                    for end_ in _last_words(clauses[k + used - 1 :]):
+                        again = read(f"{text} {end_}".split(), [n + len(end_.split())])
+                        if again and _said_all(again[0], f"{text} {end_}"):
+                            out.append(Heard(again[0], False, heard.timed))
+                            break
             if (no := _FORBID.search(text)) is not None:
                 # "do not fire" is an order of the game's, and forbids another besides
                 past = len(text[: no.end()].split())
@@ -703,6 +738,15 @@
     return f"{order.verb_phrase.removesuffix(' the')} the {_bare(words)}"
 
 
+def _other(read: Any, order: Any, words: str, after: list[_Clause]) -> str | None:
+    """The order it is with another thing's name for its own, where that reads; None for none."""
+    for text in _of_things(order, words, after):
+        again = read(text.split(), [len(text.split())])
+        if again and _said_all(again[0], text) and read.strict(again[0]):
+            return again[0]
+    return None
+
+
 def _of_things(order: Any, words: str, after: list[_Clause]) -> Iterator[str]:
     """The same done to another thing, as it may be read. A "no" reaches to the end of its clause,
     and to a thing named by half its name (the lead's rule, nudge 531's round): "do not steer north
@@ -713,6 +757,7 @@
         # "steer" and "west"; "let go", of "let go the small bower", and "the best bower"
         said = order.verb_phrase.split()
         yield from (" ".join([*said[:n], words]) for n in range(len(said), 0, -1))
+        yield from (_of_it(order, x) for x in _shorter(words))
         for end in _last_words(after):
             yield f"{_of_it(order, words)} {end}"
 
@@ -726,8 +771,15 @@
         last = c.words
         if c.joint != ",":
             break
-    words = last.split()
-    yield from (" ".join(words[-n:]) for n in (1, 2) if len(words) > n)
+    for text in (last, *_shorter(last)):  # "...or main royal till I come up"
+        words = text.split()
+        yield from (" ".join(words[-n:]) for n in (2, 1) if len(words) > n)
+
+
+def _shorter(words: str) -> Iterator[str]:
+    """Some words without the last of them, and without the last two, and so on."""
+    said = words.split()
+    yield from (" ".join(said[:n]) for n in range(len(said) - 1, 0, -1))
 
 
 def _bare(words: str) -> str:
```
