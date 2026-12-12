# vim: foldmethod=marker foldmarker=notes(,) foldtext=getline(v\:foldstart)

# bastien piano basics level 1
piano(33, "aloutte", "0sbafZdI8ko", 4, 100, "40", [ # 1
  section("A", "A", [
    phrase(1.05, "A1"),
    phrase(3.44, "A2"),
    repeat(5.82, "A1"),
    phrase(8.32, "A3")
  ]),
  section("B", "B", [
    phrase(10.92, "B1"),
    phrase(13.48, "B2"),
    phrase(16.05, "B3"),
    phrase(18.63, "B4"),
    phrase(21.25, "B5")
  ]),
  section("A", "A", [
    repeat(23.99, "A1"),
    repeat(26.67, "A2"),
    repeat(29.26, "A1"),
    repeat(31.86, "A3", 34.82)
  ])
], perform=False)

