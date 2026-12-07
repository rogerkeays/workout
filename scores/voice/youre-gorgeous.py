# vim: foldmethod=marker foldmarker=notes(,) foldtext=getline(v\:foldstart)

voice(52, "youre-gorgeous", "NFhclaf8wlY", 4, 123, "", [ # 2
  section("I", "street", [
    phrase(0.92, "spelling")  # Y o u r e g o r g e o u s
  ]),
  section("V", "shop", [
    phrase(8.38, "top"), # remember that tank-top you bought me?
    phrase(13.01, "wrote"), # you wrote "you're gorgeous" on it
    phrase(16.77, "car"), # you took me to your rented motor car
    phrase(20.50, "bonnet") # and filmed me on the bonnet
  ]),
  section("V", "bonnet", [
    phrase(24.40, "knees"), # you got me to hitch my knees up
    phrase(28.53, "legs"), # and pulled my legs apart
    phrase(32.25, "camera"), # you took an instamatic camera
    phrase(36.11, "sleeves") # and pulled my sleeves around my heart
  ]),
  section("C", "car", [
    phrase(39.04, "gorgeous"), # because you're gorgeous
    phrase(43.11, "anything"), # i'd do anything for you
    repeat(46.74, "gorgeous"),
    phrase(50.91, "get-me") # i know you'll get me through
  ]),
  section("V", "garage", [
    phrase(55.47, "sexy"), # you said my clothes were sexy
    phrase(59.37, "shirt"), # you tore away my shirt
    phrase(63.25, "ice"), # you rubbed an ice cube on my chest
    phrase(66.65, "hurt") # snapped me till it hurt
  ]),
  section("C", "car", [
    repeat(70.01, "gorgeous"),
    repeat(74.16, "anything"),
    repeat(77.78, "gorgeous"),
    repeat(81.91, "get-me")
  ]),
  section("M", "highway", [
    phrase(86.30, "M1", skip=True)
  ]),
  section("M", "esplanade", [
    phrase(101.32, "baba"), # ("baba ba, baba ba" x3) baba baaaa
    phrase(108.88, "baBA") # ("baba ba, baba ba" x3) baba ba, ha ha
  ]),
  section("V", "hotel", [
    phrase(117.59, "cheap"), # you said i wasn't cheap
    phrase(121.44, "pounds"), # you paid me twenty pounds
    phrase(125.34, "magazine"), # you promised to put me in a magazine
    phrase(128.74, "table") # on every table in every lounge
  ]),
  section("C", "room", [
    repeat(132.14, "gorgeous"),
    repeat(136.22, "anything"),
    repeat(139.81, "gorgeous"),
    repeat(144.00, "get-me")
  ]),
  section("C", "room", [
    repeat(147.54, "gorgeous"),
    repeat(151.76, "anything"),
    repeat(155.39, "gorgeous"),
    phrase(159.51, "get-me-"), # (get-me drop through)
    phrase(161.79, "through.."), # know you'll get me through
  ]),
  section("O", "dream", [
    phrase(165.81, "through"), # (through..) // highest
    phrase(169.69, "through."), # (through..) // higher
    repeat(173.57, "through"),
    repeat(177.42, "through.")
  ]),
  section("O", "dream", [
    phrase(181.32, "through"),
    phrase(185.20, "through."),
    phrase(189.01, "get-me-"),
    phrase(190.97, "through.")
  ]),
  section("o", "dream", [
    phrase(194.41, "get-me+", stop=201.98),  #  i (get-me- x2) (through..)
  ]),
])

