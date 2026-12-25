# The local reader's mend for its two musts on 535fc8af (a reader's diff, tried in its own copy; data, not a named change)

```diff
diff --git a/freesail/world/leave.py b/freesail/world/leave.py
index f2245da4d..63f185744 100644
--- a/freesail/world/leave.py
+++ b/freesail/world/leave.py
@@ -140,16 +140,17 @@ _FIRST = re.compile(r"\b(?:before you|hold till|hold until)\b")  # "call me befo
 # it, and what he had given before is held with it, for his latest word governs. "Till I come up"
 # and "when she is round" hold nothing; nor does an "only" after the order that is not of his word
 # ("come up a quarter point only"), as captains have said it
-_THEN = "(?:when|whenever|once|if|as soon as|unless|after|the moment|till|until)"
+_THEN = "(?:when|whenever|once|if|as soon as|unless|after|the moment|not till|not until)"
 _HIS_WORD = (
     r"(?<!not )(?<!don t )wait\w* (?:for|till|until)"
     r"|(?:when|whenever|once|if|as soon as|unless|after|the moment) i"
-    r"|(?:till|until) i (?:say|tell|call|give|order)|not (?:before|till|until) i|not without my"
+    r"|not (?:before|till|until) i|not without my"
     rf"|{_THEN} the captain (?:says|gives|tells|orders|calls|bids)"
-    rf"|{_THEN} you (?:have|ve|hear|get|receive)(?: \w+){{0,2}} (?:me|my|the captain s)"
-    r"|(?:on|at|by|with|for) my (?:\w+ )?(?:order|word|command|signal|mark|leave|say so|call)"
-    r"|(?:on|at|by|with) the captain s (?:\w+ )?(?:order|word|command|signal|mark|leave|call)"
+    rf"|{_THEN} you (?:have|ve|hear|get|receive)(?: \w+){{0,2}} (?:me|(?:my|the captain s) (?:\w+ )?(?:order|word|command|signal|mark|leave|call))"
+    r"|(?:on|at|with|for) my (?:\w+ )?(?:order|word|command|signal|mark|leave|say so|call)"
+    r"|(?:on|at|with) the captain s (?:\w+ )?(?:order|word|command|signal|mark|leave|call)"
     r"|(?:when|if|as|unless) (?:told|called|ordered|bid)|leave it to me|for me to"
+    r"|by (?:my|the captain s) (?:\w+ )?(?:leave|(?:order|word|command) only)"
 )
 # "Only at my bidding", "only after asking me"
 _OF_HIM = r"\bonly (?!then\b)(?:\w+ ){0,6}?(?:me|i \w+|(?:my|the captain(?: s)?) (?:\w+ )?\w+)$"
```
