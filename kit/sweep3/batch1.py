import sys; sys.path.insert(0,"/KIT/sweep3"); from mover import move
K="(package 147, the depth sweep)"
M={
"morlaix":dict(at=(48.67050,-3.88220),
  fix=f"then 160 m west, from the deep's edge into its middle, 12 m, Faden's six or seven fathoms with room to swing {K}",
  note="Faden's words are kept, \"above the point on the other side ... in 6 or 7 fathoms\": from the edge of the deep, 4.3 fathoms, 160 m west into the middle of it, 6.5.",
  port=[("the anchorage is placed in the deepest water of the entrance, 8 m.","the anchorage is placed in the deepest water of the entrance, 12 m (8 m\n# at its edge, before package 147's depth sweep)."),
        ("where the river of Morlaix's anchorage holds 8 m; a merchant brig","where the river of Morlaix's anchorage holds 12 m; a merchant brig")]),
"san-sebastian-de-la-gomera":dict(at=(28.08764,-17.10529),
  fix=f"moved 80 m east-south-east, a cable off the beach as Glas has it, in 21 m (14 before), where a frigate has room to swing {K}",
  note="Glas's words are kept: the best berth \"about a cable's length from the beach\", in 15 to 7 fathoms. The mark kept them before too, in 7.9, but a brig swung into the shoal; it stands 80 m farther out, in 11."),
"collo":dict(at=(36.99293,6.58718),fig=12,
  fix=f"then 440 m south-south-east, into twelve fathoms with the town north-west by west; Bérard's mosque NNW cannot be kept, for on that line the chart has seven at the most: its ground off the town is shoaler than the survey of 1913 has it, 10 and 11 fathoms two cables off (carried fault 415) {K}",
  note="One word of the pilot's is lost. Bérard anchors in 14 and 15 brasses with the mosque NNW, and the Derrotero in 15 to 18 brazas with the town NW: the mark has the depth, twelve fathoms, and the town north-west by west. The mosque NNW cannot be kept: on that bearing the chart has seven fathoms at the most. The Admiralty's survey of 1913 (p. 391) has 10 and 11 fathoms two cables from the town, where the chart has land or under one: the ground is wrong there, and is not mended here (carried fault 415).",
  says=[("The bay of Collo, thirteen fathoms of mud","The bay of Collo, twelve fathoms of mud")],
  port=[("Anchor in thirteen fathoms of mud with the mosque bearing north-north-west;","Anchor in twelve fathoms of mud with the mosque bearing north-west by west;"),("  name: in the bay, the mosque bearing NNW\n","  name: in the bay, the mosque bearing NW by W\n")]),
}
move(sys.argv[1],M)
