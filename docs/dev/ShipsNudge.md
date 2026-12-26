# The lead's nudge to the ships session

This file changes only when the lead has a new note for the ships session. A watcher in that
session may compare this file's contents on the trunk with what it last saw, and when they
differ, fetch the trunk and read the newest dated notes at the end of
`docs/dev/M7-WorkPackages.md` ("### Notes from the lead to the ships session").

Latest note: 2026-12-26, 06:19 UTC (9743912b IS NOT YET, BY BOTH ITS READERS, ONE CAUSE: a boat's "away" line stands in the log BEFORE the line of the order that sent her, and `reports._came_first` looks for that order among the lines UP TO it: it finds none, or an unrelated order of the same second. LEAST MEND, from both, tried from outside by the play reader: for a `boat.away` line take the first order's line FROM THERE ON in that second. Four cases to make tests of, word for word in nudge 743. ONE commit above 9743912b, then the hash. The asks of nudge 742 (134's pins; the tick's cost) stand.) Nudge number: 743.
