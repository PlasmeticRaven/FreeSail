# The local reader's one mend for its three musts on 0d08a853 (a reader's diff, tried in its own copy; data, not a named change)

```diff
diff --git a/freesail/world/leave.py b/freesail/world/leave.py
index 143bf285b..4c22d0ace 100644
--- a/freesail/world/leave.py
+++ b/freesail/world/leave.py
@@ -141,10 +141,13 @@ _HIS_WORD = (
     r"(?<!not )(?<!don t )wait\w* (?:for|till|until)"
     r"|(?:when|whenever|once|if|as soon as|unless|after|the moment) i"
     r"|(?:till|until) i (?:say|tell|call|give|order)|not (?:before|till|until) i"
+    r"|not without my|(?:when|once|if|as soon as|unless|after|until|till) the captain (?:says|gives|tells"
+    r"|orders|calls|bids)|(?:on|at|by|with) the captain s (?:order|word|command|signal|leave)"
     r"|(?:on|at|by|with|for) my (?:\w+ )?(?:order|word|command|signal|mark|leave|say so|call)"
     r"|(?:when|if|as|unless) (?:told|called|ordered|bid)|leave it to me|for me to"
 )
 _BEFORE_HIS_WORD = re.compile(r"\bonly\b|\bwait\w*(?: to)?$")
+_ONLY_HIS = re.compile(r"\bonly\b.*\b(?:i|me|my|the captain)\b")
 _AT_HIS_WORD = re.compile(rf"\b(?:{_HIS_WORD})\b")
 _HOLDS_THE_LAST = re.compile(rf"^(?:(?:but|and|only) )*(?:{_HIS_WORD})\b")
 # "If it comes to where you have to unmoor, you may": the order before is asked for
@@ -202,7 +205,7 @@ _TOLD_OF = re.compile(
     r"|(?:if|had) (?:we|i|you|she|they|he)(?! (?:please|like|will|can|could|would))"
     r"|(?:too \w+|how|how long|when|failed|took .*|(?:was|were) (?:\w+|about)|to me"
     r"|an? (?:poor|bad|ill) \w+|in no \w+|^a signal) to)\b"
-    r"|^(?!.* you to$|(?:he|they) (?:is|are) to$)"
+    r"|^(?!.* you to$|(?:he|they) (?:is|are) to$|(?:that )?he has (?:my|the captain s) \w+ to$)"
     r"(?:they|he|she|the (?!(?:hands|people|watch|men|crew|guns|other|larboard|starboard"
     r"|officer|captain|lieutenant|master|mate|bosun|boatswain|gunner"
     r"|carpenter|helmsman|topmen|order|orders|signal|plan|ship|best|thing)\b)\w+)\b"
@@ -266,6 +269,7 @@ _ASKING = re.compile(
             rf"(?:the captain s|the|my|your) {_ORDERED} (?:is|are)(?: now)?"
             r" (?:to|for you to|that you)",
             r"(?:the captain s|my) compliments(?: and)?",
+            rf"(?:that )?he (?:may|is to|has (?:my|the captain s) {_ORDERED} to)",
             rf"(?:have|let) (?:them|her|him|us|{_WHO})(?: (?:to|now|all))*",
             rf"(?:get|set|send|put|tell|bid|order) (?:them|her|him|{_WHO})(?: all)? to",
             r"i d|keep(?: her| on)?(?: settled| steady)?|take her (?:in|out|round|over) (?:to|and)",
@@ -362,7 +366,10 @@ def _clauses(sentence: str) -> list[_Clause]:
             out.append(_Clause(piece, struck, joint if at == 0 else ""))
         alone = _FORBID_ALONE.match(c) is not None or (alone and joint == ",")
         # a "no" of the case he gives it for is not the order's: "if there is no wind to trim to"
-        his = _THE_CASE.sub(" ", _NO_FORBIDDING.sub(" ", c))
+        his = _NO_FORBIDDING.sub(" ", c)
+        case = _THE_CASE.search(his)
+        if case is not None and _asked(his[: case.start()].strip()) != ASKS:
+            his = his[: case.start()]  # a case said first may have the "no" after it
         forbidden = forbidden or _FORBID.search(his) is not None
         himself = himself or _HIMSELF.search(c) is not None
         held = held or _HOLDS_THE_REST.search(c) is not None
@@ -693,7 +700,7 @@ def _order_at(run: list[str], ends: list[int], read: Any, granted: bool = False)
             how = BARS  # "my order to tack ship is cancelled"
         elif how in (ASKS, TALK) and _SPOKEN_OF.match(rest):
             continue
-        elif how != BARS and _AT_HIS_WORD.search(rest):
+        elif how != BARS and (_AT_HIS_WORD.search(rest) or _ONLY_HIS.search(rest)):
             how = HOLDS
         return at, *found, how
     return None
```
