# The code reader's tried cure for its two musts on the officer's tip (f6335e53)

A reader's trial on its own copy, not a commit: about fifteen lines in `freesail/world/reports.py`. Data for the builder, who builds its own.

```diff
diff --git a/freesail/world/reports.py b/freesail/world/reports.py
index 9c46742c9..f276fee1d 100644
--- a/freesail/world/reports.py
+++ b/freesail/world/reports.py
@@ -968,16 +968,16 @@ def keep_captains_word(agent: Any, words: str, speaker: dict[str, str] | None =
 # tack", "never mind the royals" and "do not wait for me" forbid nothing of the ship's
 _FORBID = re.compile(
     r"\b(?:(?<!why )(?:not|never|don t|dont|won t|can t|mustn t|shan t|needn t)"
-    r"(?! (?:fail|forget|hesitate|mind|wait|call)\b)|cease|avoid|by no means|on no account"
+    r"(?! (?:fail|forget|hesitate|mind|wait|call)\b)|by no means|on no account"
     r"|under no|in no case|no need|no more|nor|neither|forbid|forbidden|forbear|refrain"
-    r"|leave off)\b"
+    r")\b"
 )
 # ...said alone, before what they forbid ("do not, on any account, set the royals")
 _FORBID_ALONE = re.compile(
     r"^(?:(?:please|pray|but|mr \w+) )*(?:you (?:are|must|may|will|shall|should|do) )?"
     r"(?:do not|don t|dont|not|never|by no means|on no account|under no \w+|in no case)$"
 )
-_IN_PLACE_OF = re.compile(r"\b(?:rather than|instead of)\b")  # forbids its own clause alone
+_IN_PLACE_OF = re.compile(r"\b(?:rather than|instead of|cease|avoid|leave off)\b")  # its own clause alone
 # ...and those that hold an order till the captain says it: "call me before you tack ship", "wait
 # to tack till I come up", "tack ship when I give the word". Not "steer west till I come up"
 _WAITS = re.compile(r"\b(?:before you|(?<!not )(?<!don t )wait(?: to| till i| until i))\b")
@@ -1026,6 +1026,17 @@ _VALUES = (
 )
 
 
+def _whole(words: str, vocab: Any) -> str:
+    """The words with the "and" of an order's own words ("full and by") kept from parting it."""
+    words = str(words or "").lower()
+    if vocab is None or " and " not in words:
+        return words
+    own = sorted((p for p in vocab.phrase_to_verb if " and " in p and p in words), key=len)
+    for p in reversed(own):
+        words = re.sub(rf"(?<!\w){re.escape(p)}(?!\w)", p.replace(" and ", " \x01 "), words)
+    return words
+
+
 def _told_clauses(words: str) -> list[tuple[str, str, bool]]:
     """The captain's words in clauses: each with the clause before it in its sentence, and
     whether what stands about it there forbids it, holds it till he says, or keeps it to
@@ -1037,7 +1048,7 @@ def _told_clauses(words: str) -> list[tuple[str, str, bool]]:
         forbidden = himself = held = alone = False
         before, joint = "", ""
         for part in _PARTS.split(sentence):
-            c = _norm(part or "")
+            c = _norm(part or "").replace("\x01", "and")
             if not c or c in ("and", "then", "and then"):
                 joint = str(part or "").strip() or joint
                 continue
@@ -1086,7 +1097,7 @@ def told_covers(ship: Any, told: Any, text: str, order: Any = None, vocab: Any =
     thing = _thing(order, vocab)
     taken_back = 0
     for words in reversed(list(told or ())):
-        clauses = _told_clauses(words)
+        clauses = _told_clauses(_whole(words, vocab))
         said = [parse(c) if parse is not None else None for c, _, _ in clauses]
         back = [k for k, (c, _, _) in enumerate(clauses) if _takes_back(c, said[k])]
         found = [_said_in(c, b, mine, order, said[k]) for k, (c, b, _) in enumerate(clauses)]
```
