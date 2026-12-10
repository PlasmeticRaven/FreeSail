# Report: package 90, the polacre's two ship files (her builder)

The polacre's builder's report to the coordinating session. Her design is
`docs/design/Design-Ship-Polacre.md` (Pol-D), with her step 1's notes
`docs/design/ships-design/pages-polacre.md` (PP) and `design-changes-polacre-step1.md` (DCP); her
plan is `docs/design/Plan-Package90.md` §8.0 and §8.2. The owner's rows are Part F of
`docs/design/Decisions-Package90-2026-11.md`. This file is the builder's only way to reach the
coordinating session: each question, stop, hold or finished step is a new dated heading at the
end, committed and pushed.

## 1. 2026-12-10: her branch, her base, and two questions before her files

### 1.1 Her branch

- `claude/pkg-90-polacre`, cut at b37b133a (the trunk at nudge 172), then fast-forwarded to the
  trunk at 136f2924, which holds the ship documents (`claude/pkg-90-shipdocs` at acdaa1e3, merged
  by the lead). Her design is read there. Nothing rebased or forced.
- **The base:** the fast tier whole on b37b133a, with `--junitxml`, in a separate worktree of this
  container. Its result is reported when it ends.

### 1.2 Question 1: the second file's name

The brief asks me to ask it. **Plan §13.1 item 5 records the lead's ruling of the lean on nudge 18:
`polacre-of-war.yaml`** (with `coastguard-tartane.yaml`, `merchant-xebec.yaml`, `corvette-20.yaml`
and `three-decker.yaml`). I build on `data/ships/polacre-of-war.yaml` and its people file
`data/people/polacre-of-war.yaml`, and rename both if the lead gives another name.

### 1.3 Question 2: her corsair fit, with no `corsair` role on the trunk

Pol-D decision 11 gives the polacre of war's file two fits, `spanish navy 1800` (the default) and
`corsair` (the regency's cruiser, fourteen small guns), the second under a new role `corsair` with
its own doctrine book, `data/captains/corsair.yaml` (the plan's N2). **N2 stopped and was never
built** (`docs/design/Report-Package90-N1-N3.md` §3: `ROLES` needs `freesail/world/service.py`
and other files outside that row). The trunk has no `corsair` role and no such book, and both are
outside my §7.1 row.

What I do unless told otherwise:
- **The `corsair` fit is not written** in her file. Her design's figures for it (fourteen guns,
  seven a side, "probably 4-pounders", James vol. 3 p. 160; her 80 filed at 71) are kept in her
  module as data, unused, with the reason in its comment and in this report.
- **Her hull is still pierced for it**, seven a side with chase ports, by the lead's ruling of the
  lean (Plan §13.1 item 4): one hull for every fit.
- When N2 lands, the fit is a few lines of her module and a regeneration.

The other way, a `corsair` fit under an existing role (`privateer` or `cruiser`), would give the
regency's cruiser a King's or a privateer's doctrine, which her design does not want. I do not
take it.
