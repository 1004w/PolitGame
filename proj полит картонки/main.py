import cProfile
import pstats

import gamedata
from cards_data import *
from cards_systems import *
from effect import *
from modules import *

pygame.init() 

gamedataa = gamedata.GameData()
effmapping = EffectInfoMapping(gamedataa)
# menu = MainMenu (gamedataa)
game = Game(gamedataa)
gamedataa.show_mode = 1


modes = {
    1: game.update,
    # 2: menu.update,
}


def main():
    while True:
        events = pygame.event.get()
        modes[gamedataa.show_mode](events)


profile_filename = "profile_results.prof"
cProfile.run("main()", profile_filename)


p = pstats.Stats(profile_filename)
p.sort_stats("cumtime")
#p.print_stats(50)
