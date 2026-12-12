# vim: foldmethod=marker foldmarker=notes(,) foldtext=getline(v\:foldstart)

# john thompson grade 1
piano(43, "the-popcorn-man", "eM2_GNjcAvU", 4, 70, "47", [ # 1
  section("A", "A", [
    phrase(1.14, "A1"),
    phrase(4.13, "A2"),
    repeat(7.69, "A1"),
    phrase(11.26, "A4")
  ]),
  section("B", "B", [ # same as a, but @42
    phrase(15.53, "B1"),
    phrase(18.77, "B2"),
    repeat(22.51, "B1"),
    phrase(26.22, "B4")
  ]),
  section("A", "A", [
    repeat(30.57, "A1"),
    repeat(33.88, "A2"),
    repeat(37.64, "A1"),
    repeat(41.37, "A4", 45.45)
  ])
], perform=False)

