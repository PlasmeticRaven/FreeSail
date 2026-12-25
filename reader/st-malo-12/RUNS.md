# The runs of VERDICT-12, to be sailed again

The stage was `claude/trial` at 58e508f7. Both scripts only read and print. Run them from the root of the tree to be tried:

    python3 <path>/captain.py SHIP HOUR WIND HOURS
    python3 <path>/close.py SHIP HOUR WIND FROM TO     (every half-minute, with her orders; hours from the start; stops if she grounds)

The world's seed is 7, and is fixed in the scripts. She starts at 48.80 N 2.20 W on 12 June 1805, wind 12 knots and steady, bound for St Malo, by her own captain. `captain.py` stops early 14 hours after she lies in the road. `TO=Brest` before the command, and a position after it, change the port and the start.

The run I looked at closely: `close.py merchant-brig 3 315 3.55 4.05`.

## The eleven who went up on the flood

| arguments | the last line it printed on 58e508f7 |
|---|---|
| `merchant-brig 3 315 30` | END 30.0 h at anchor False bay 9.74 road 0.53 nm least under her (-5.26, 21.7, 48.6456, -2.0302) minutes aground 1560 captain in distress |
| `frigate-36 3 315 30` | END 17.3 h at anchor True bay 9.30 road 0.12 nm least under her (7.03, 9.5, 48.6442, -2.0443) minutes aground 0 captain in port |
| `seventy-four 3 315 30` | END 17.3 h at anchor True bay 9.33 road 0.18 nm least under her (5.0, 10.1, 48.6431, -2.0439) minutes aground 0 captain in port |
| `merchant-brig 14 0 30` | END 17.9 h at anchor True bay 9.58 road 0.48 nm least under her (5.36, 10.8, 48.6398, -2.0353) minutes aground 197 captain in port |
| `frigate-36 14 0 30` | END 17.4 h at anchor True bay 9.36 road 0.16 nm least under her (3.78, 10.8, 48.645, -2.0404) minutes aground 0 captain in port |
| `seventy-four 14 0 30` | END 30.0 h at anchor False bay 9.73 road 0.53 nm least under her (-6.44, 23.1, 48.6434, -2.0305) minutes aground 1544 captain in distress |
| `merchant-brig 15 315 18` | END 18.0 h at anchor True bay 9.37 road 0.18 nm least under her (5.35, 11.3, 48.6433, -2.0401) minutes aground 0 captain in port |
| `frigate-36 15 315 18` | END 17.4 h at anchor True bay 9.32 road 0.13 nm least under her (4.5, 10.9, 48.6445, -2.0428) minutes aground 0 captain in port |
| `seventy-four 15 315 18` | END 17.3 h at anchor True bay 9.33 road 0.18 nm least under her (5.07, 9.2, 48.6433, -2.0433) minutes aground 0 captain in port |
| `topsail-schooner 14 0 18` | END 17.5 h at anchor True bay 9.50 road 0.30 nm least under her (5.43, 14.7, 48.6446, -2.0349) minutes aground 0 captain in port |
| `brig 3 315 18` | END 17.4 h at anchor True bay 9.28 road 0.09 nm least under her (8.8, 9.8, 48.6433, -2.0429) minutes aground 0 captain in port |

## The six who waited in the bay

| arguments | the last line it printed on 58e508f7 |
|---|---|
| `merchant-brig 5 315 40` | END 40.0 h at anchor True bay 1.33 road 8.59 nm least under her (21.99, 30.1, 48.6725, -2.2593) minutes aground 0 captain in port |
| `frigate-36 5 315 40` | END 40.0 h at anchor True bay 1.29 road 8.72 nm least under her (18.65, 32.0, 48.6751, -2.2632) minutes aground 0 captain in port |
| `seventy-four 5 315 40` | END 40.0 h at anchor True bay 1.25 road 8.74 nm least under her (16.71, 31.7, 48.6747, -2.2637) minutes aground 0 captain in port |
| `merchant-brig 8 315 40` | END 40.0 h at anchor True bay 1.06 road 9.30 nm least under her (12.13, 28.8, 48.6735, -2.2749) minutes aground 0 captain in port |
| `frigate-36 8 315 40` | END 40.0 h at anchor True bay 1.17 road 8.77 nm least under her (18.64, 29.0, 48.6736, -2.2604) minutes aground 0 captain in port |
| `seventy-four 8 315 40` | END 40.0 h at anchor True bay 1.12 road 8.86 nm least under her (16.73, 29.0, 48.6738, -2.2622) minutes aground 0 captain in port |

`least under her` is (metres, hours from the start, latitude, longitude). A figure below nothing is a ship on the sand with the tide gone from her.

The six were first sailed with a copy of `captain.py` that had St Malo written in and no `TO`; nothing else differs.
