label l_pre_map_1_1:
    lelouch "Currently I control 3 CHESSMEN. 1 King, 1 Rook."

# MAP 1-1: on the way to rendezvous point A, kallen and lelouch find kaworu, kallen's friend, on foot in the middle
# of the road, and oghi's men on the other side of it: a KING and a BISHOP, whatever the difficulty.
# The first fight with a deployment (story_map_setup): lelouch's KING, with a 2nd seat, and kallen's ROOK.
# Win: the KING reaches the last row (or checkmates theirs). Lose: lelouch's KING is checkmated.
# Optional: rescue kaworu (l_map_1_1_Win).
#   - aboard a CHESSMAN at the end: kaworu joins the team
#   - still on foot: left behind, in DEAD_OR_DESERT
#   - taken: dead, like any pilot (l_pilot_death)
# kaworu starts on the BISHOP's color and a step on foot changes color. The game's MCTS playing both sides (2026-12-16):
# with a KING that runs to the last row kaworu is nearly always taken, with one that goes to kaworu first the rescue works.
# The next map is 1-2 (rendezvous point A).

label l_map_1_1:
    stop music
    call l_black_scene_change
    show bg desert:
        xysize (1.0, 1.0)
    with dissolve
    show kallen at right
    show lelouch at left
    kallen "So, what's the plan? You really know where the prince is?"
    lelouch "I do."
    kallen "So he's safe! Thank God."
    lelouch "But maybe not for long. If I got this intel, it's possible [name('the Holy Empire')] also got it."
    kallen "Let's hurry then! Where is he?"
    lelouch "We gotta make a detour first, I have to meet up with some of my men."
    kallen "Is it far?"
    lelouch "We just need to cross this path."
    hide kallen
    hide lelouch
    with dissolve

    $ TEAM = [kallen, lelouch]
    $ ROBOTS = [story_new_robot(fen) for fen in 'kr']
    $ ROBOTS[0]._pilot = [None, None]
    $ story_map_setup('l_map_1_1', "8/8/8/8/8/8/8/8 w - - 0 1", bg='desert', bg_board='sand') 
    show screen s_battlefield(chess) with dissolve
    pause 0.3

    $ chess.drop_with(kaworu, 'd8', 0)
    move kaworu 1 down time 1.0
    $ chess.drop_with('k', 'e8')
    $ chess.drop_with('b', 'd8')
    $ kaworu.health = 1 # on foot: taken once is dead. Back to full health once rescued (l_map_1_1_Win)
    
    kaworu "Ah... Ah..."
    move kaworu 1 down time 1.0
    lelouch "Some enemies are blocking the road. And they're pursuing someone."
    kallen "[kaworu()]!"
    
    lelouch "You know her?"
    kallen "She's a friend, let's save her!"
    lelouch "(We're a bit short-handed, she might prove useful)"
    lelouch "Fine I'll try but I can't guarantee anything."

    $ game.primary_objective = _("Bring the KING to the top row.")
    $ game.optional_objective = _("Rescue [kaworu()].")
    $ chess_camera.center_on()
    jump l_deployment

init python:
    def eval_map_1_1(self):
        """The KING on the last row wins, and each row it climbs counts, so the AI tries to stop it."""
        king_y = self.POS_TO_XY[self.PIECELIST[0]['K'][0].pos][1]
        if king_y == self.size[1] - 1:
            return c.MAX_SCORE
        return self.eval_default() + king_y * 20

label l_map_1_1_start:
    $ chess.goal = eval_map_1_1
    $ chess.stalemate_flag = 2 # the one who gets stalemated loses
    python:
        TEAM.append(kaworu) # to die like any pilot if taken (l_pilot_death), and come back with an undo
        kaworu.deployed = True # kaworu fought too, for the day's rewards (src/battle_rewards.rpy)
    kaworu "[kallen()]! Is that you?"
    kallen "Don't worry, we're coming!"
    return

label l_map_1_1_endTurn:
    if get(kaworu) and get(kaworu).fen != 'i' and not_done('rescue', 'onceEveryFight'): # kaworu is aboard
        kaworu "It's a bit cramped... but I'm in!"
    if not get('b') and not_done('1', 'onceEveryFight'): # their BISHOP was destroyed
        soldier_kingdom "Our BISHOP is down! Hold the line!"
    return

label l_map_1_1_Lost:
    lelouch "A miscalculation... It won't happen twice."
    return

label l_map_1_1_Win:
    show soldier_kingdom at right
    soldier_kingdom "They got through! Tell [oghi()] the Lion has friends now!"
    hide soldier_kingdom
    with dissolve

    if kaworu in DEAD_OR_DESERT:
        show kallen at right
        kallen "[kaworu()]..."
        kallen "You idiot. You should have stayed in the backfront."
        show lelouch at left
        lelouch "..."
        lelouch "Rendezvous point A is still far. We leave now."
        return

    if get(kaworu).fen == 'i': # still on foot: left behind
        show kaworu at left
        kaworu "[kallen()!u]! WAIT."
        show lelouch at right
        lelouch "We can't wait on useless pilots."
        hide kaworu
        $ TEAM.remove(kaworu)
        $ DEAD_OR_DESERT.append(kaworu)
        show kallen at left
        kallen "..."
        return

    $ kaworu.health = kaworu.max_health
    show kaworu at left
    show kallen at right
    kaworu "Phew... We did it!"
    kallen "Not bad, for someone who walked all the way here."
    kaworu "I told you, I came to help. I'm not going back."
    hide kaworu
    show lelouch at left
    lelouch "Then you'll need a CHESSMAN. There's an empty PAWN in my convoy, take it."
    lelouch "Someone who walks into a battlefield alone is either a fool, or someone I can use."
    show kaworu at left
    kaworu "...Which one am I?"
    lelouch "We'll see."
    kallen "Don't mind him. He's always like that."
    lelouch "Rendezvous point A is past the dunes. We leave at once."
    kaworu "What's at rendezvous point A?"
    lelouch "Someone I have to pick up."
    kallen "Who?"
    lelouch "You'll see."
    return
