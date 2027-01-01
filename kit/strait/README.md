# The Strait: how its sheets were read (1 January 2027)

`fit.py` fits a scan to places that stand today; `over.py` lays the land model's shore over it to judge the fit; `rd.py NAME FIT.json` and `rdpic.py` read
the soundings by hand off the scan; `writeo.py` writes the chart's override files from the readings. `shoreof.py` gives the land model's shore at a height.
`build.sh` builds the region without its ground, derives the ground and builds again; `heights.sh` builds the five pieces of the heights.
`crestcmp.py` measures the Rock's raised crest against two other land models. `pins.py` and `pinsw.py` print the heights' tiles and works for
`tests/test_heights.py`. `/KIT` is the scratch folder they ran in.
