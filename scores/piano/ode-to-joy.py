# vim: foldmethod=marker foldmarker=notes(,) foldtext=getline(v\:foldstart)

# bastien piano basics level 1
piano(36, "ode-to-joy", "yM8u7L2Jots", 4, 85, "40", [ # 1
  section("A", "A", [
    phrase(1.34, "A1"),
    phrase(7.00, "A2"),
    repeat(13.01, "A1"),
    phrase(18.82, "A3")
  ]),
  section("B", "B", [
    phrase(25.13, "B1"),
    phrase(31.12, "B2"),
    repeat(37.12, "A1"),
    repeat(43.23, "A3")
  ]),
  section("B", "B", [
    repeat(49.79, "B1"),
    repeat(55.91, "B2"),
    repeat(62.19, "A1"),
    repeat(68.55, "A3")
  ]),
  section("O", "O", [
    phrase(75.50, "O1"),
    repeat(82.34, "A3", 91.22)
  ]),
], speed=1.5, perform=False)

