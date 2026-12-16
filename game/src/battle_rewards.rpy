# BATTLE REWARDS
# The rewards screen (s_result_screen in src/roguelike_events.rpy):
# +1 EXP for every pilot who fought, rest for the others (pilot.rest(), or their ship room's effect), +2 EXP for the checkmate.
# The EXP and the rest are given in l_battle_rewards below. In story mode, the day's affinity too
# (affinity_day_won in src/affinity.rpy).
#
#   roguelite:  after each won battle, l_result_screen (src/roguelike.rpy) calls l_battle_rewards.
#   story mode: after the battles with a deployment (from map 1-1 on), once per day, right before the new day:
#               l_new_day (src/day.rpy) calls l_story_day_rewards. If a day has several battles, who fought in any
#               of them gets the EXP, and the last one's checkmate gets the +2.
#
# Who fought is pilot.deployed, set by the deployment, or by the map for a pilot it puts on the board itself (kaworu in
# map 1-1). The day's rewards reset it. Nobody deployed (maps 0-x and 1-0): no rewards.

default rewards_checkmate = [] # pilots of the last won battle's checkmate (in story mode the board is gone by the rewards)
default rewards_pending = False # story mode: a battle was won today, l_new_day shows the rewards
default rewards_seats = set() # story mode: pairs of pilots who sat in the same CHESSMAN today (+3 affinity)

init python:
    def rewards_checkmate_pilots():
        """Pilots of the piece that made the winning move, if it's the player's: they get +2 EXP."""
        if not chess.history:
            return []
        piece = chess.history[-1].move.piece
        if piece.color != chess.player:
            return []
        return list(piece.pilots)

    def rewards_battle_won():
        """Called when a battle is won (l_after_successful_mission), while the board is still there."""
        global rewards_checkmate, rewards_pending
        rewards_checkmate = rewards_checkmate_pilots()
        if not rogue and any(pilot.deployed for pilot in TEAM):
            rewards_seats.update(affinity_seat_pairs()) # see src/affinity.rpy
            rewards_pending = True

# Shared by roguelite and story mode. s_result_screen must be showing; each step waits for a click.
label l_battle_rewards:
    pause
    $ renpy.set_screen_variable('state', 1, screen='s_result_screen')

    python: ### EXP for who fought, rest for the others
        for pilot in TEAM:
            # ignore the dead
            if pilot.health <= 0:
                continue

            if pilot.deployed:
                pilot.increase_xp(1)
                renpy.play('sound/misc/xp.wav', channel='sound')
                if renpy.get_screen_variable('state', screen='s_result_screen') == 1:
                    renpy.pause(0.3, modal=False)

        for pilot in TEAM:
            # ignore the dead
            if pilot.health <= 0:
                continue

            # if we didnt use a pilot, rest it (in a ship room, the room's effect instead, see src/ship.rpy):
            if not pilot.deployed:
                if ship_room_of(pilot) is not None:
                    rested = ship_room_rest(pilot)
                else:
                    rested = pilot.rest()
                if rested:
                    renpy.play('sound/misc/xp.wav', channel='sound')
                    if renpy.get_screen_variable('state', screen='s_result_screen') == 1:
                        renpy.pause(0.3, modal=False)

    $ renpy.set_screen_variable('state', 2, screen='s_result_screen')
    pause
    $ renpy.set_screen_variable('state', 3, screen='s_result_screen')

    python: ### give XP to the checkmating piece
        if len(rewards_checkmate) == 1:
            rewards_checkmate[0].increase_xp(2)
        elif len(rewards_checkmate) >= 2:
            rewards_checkmate[0].increase_xp(2)
            rewards_checkmate[1].increase_xp(2)
        renpy.play('sound/misc/boost.wav')

    if renpy.get_screen_variable('state', screen='s_result_screen')<4:
        pause
        $ renpy.set_screen_variable('state', 4, screen='s_result_screen')
    return

# Story mode: the rewards of the day's battles, on the map (called by l_new_day).
label l_story_day_rewards:
    if not renpy.get_screen('s_result_screen'): # l_map_select usually shows it already, with the map
        show screen s_result_screen
        with dissolve
    call l_battle_rewards
    hide screen s_result_screen
    with dissolve
    python:
        affinity_day_won([pilot for pilot in TEAM if pilot.deployed], rewards_seats) # see src/affinity.rpy
        for pilot in TEAM:
            pilot.deployed = False
        rewards_seats.clear()
    $ rewards_pending = False
    return
