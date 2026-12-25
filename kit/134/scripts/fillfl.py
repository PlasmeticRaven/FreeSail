p="/scratch/wak/docs/design/Report-CarriedFault282.md"
s=open(p).read()
new='''They were timed again with the machine quiet, the cure beside the trunk it stands on (edcc8e5c), two rounds each. The two that looked slower on the cure, and the seventy-four's, were then timed four rounds more, the trees taking turns to go first. In ticks a second:

  | Truth | Floor | Trunk | The cure |
  |---|---|---|---|
  | 51, the frigate under the starter routines | 500 | 392, 460 | 565, 493 |
  | the day under systems | 500 | 496, 524 | 538, 504 |
  | the gate's day with the region | 500 | 489, 449 | 482, 467 |
  | the passage | 500 | 588, 604 | 572, 555 |
  | the merchant passage's start | 500 | 877, 963; then 657, 648, 741, 779 | 534, 774; then 667, 784, 694, 669 |
  | 7-159, the convoy of six | 500 | 429, 488; then 413, 425, 434, 407 | 248, 388; then 390, 440, 337, 315 |
  | 7-196, a seventy-four crewed | 60 | passed twice, no figure kept; then 66, 72, 49, 53 | 52, 54; then 73, 51, 53, 55 |

  **This machine does not hold the floors on either tree.** On the trunk five of the seven fell short in one round or another, on the cure the same five. The merchant passage's start held in every round on both, and so did the passage once the machine was quiet. **7-159 came out lower on the cure in five rounds of six, and that is not explained.** It cannot be the cure's lines: in the last three rows' four rounds more the changed function was counted, and it is not called once; the ships, the clock and the length of the log end the same on both trees; and nothing else in the game's code differs. No floor was changed. The owner's machine and the cloud's whole run are the judges of them.'''
assert s.count("FLOORS")==1
s=s.replace("FLOORS",new); open(p,"w").write(s)
