"""Runnable demo: a best of 5 after two games, then the game 3 plan.
Run: python3 demo.py"""

from fearless import Series, series_plan

s = Series(best_of=5)
# Game 1
for side, name in [("blue", "Aatrox"), ("red", "K'Sante"),
                   ("blue", "Sejuani"), ("red", "Vi"),
                   ("blue", "Ahri"), ("red", "Azir"),
                   ("blue", "Kai'Sa"), ("red", "Ashe"),
                   ("blue", "Nautilus"), ("red", "Rakan")]:
    s.pick(side, name)
s.finish_game()
# Game 2: game 1 picks are fearless locked for both teams
for side, name in [("blue", "Renekton"), ("red", "Ornn"),
                   ("blue", "Lee Sin"), ("red", "Sylas"),
                   ("blue", "Orianna"), ("red", "Corki"),
                   ("blue", "Varus"), ("red", "Ezreal"),
                   ("blue", "Lulu"), ("red", "Braum")]:
    s.pick(side, name)
s.finish_game()

print(series_plan(s, side="blue"))
