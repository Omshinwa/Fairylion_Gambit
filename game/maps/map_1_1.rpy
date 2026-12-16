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

    $ TEAM = [p for p in TEAM if p is not kaworu] or [kallen, lelouch] # kaworu is added below
    $ ROBOTS = [story_new_robot(fen) for fen in 'kr']
    $ story_map_setup('l_map_1_1', "8/8/8/8/8/8/8/8 w - - 0 1", bg='desert', bg_board='sand') 
    play sound 'sound/board/tank.wav'
    show screen s_battlefield(chess) with dissolve
    pause 0.3

    $ chess.drop_with(kaworu, 'd8', 0)
    move kaworu 1 down time 1.0
    $ chess.drop_with('k', 'e8')
    $ chess.drop_with('b', 'd8')
    python:
        get(kaworu).unmovable = True # the deployment can't move kaworu
        TEAM.append(kaworu) # to die like any pilot if taken (l_pilot_death), and come back with an undo
        kaworu.deployed = True # on the board: not in the deployment's reserve
        kaworu.health = 1 # on foot: taken once is dead. Back to full health once rescued (l_map_1_1_Win)

    show kaworu at left
    show kallen at right
    kaworu "Ah... Ah..."
    kallen "?"
    kallen "[kaworu()]!"
    kaworu "[kallen()]!"
    lelouch "A friend?"
    kallen "Yea! [kaworu()], what are you doing here, arent you in the _backfront_?"
    kaworu "There were rumors about your squadron, as soon as I heard I came to the battlefield."
    kallen "You're always act so thoughtlessly, but I'm glad you're here!"
    kaworu "Who's that? Piloting the King?"
    kallen "An ally... I think."
    kaworu "?"
    hide kaworu
    hide kallen
    with dissolve

    lelouch "Introductions can wait. The road is blocked."
    $ chess_camera.center_on()
    play sound 'sound/board/tank.wav'
    $ chess.drop_with('k', 'e8')
    pause 0.2
    play sound 'sound/board/tank.wav'
    $ chess.drop_with('b', 'c8')
    with dissolve

    show soldier_kingdom at right
    soldier_kingdom "There they are! The KING and the Lion's ROOK."
    soldier_kingdom "[oghi()] wants the Lion alive. Nobody said anything about the others."
    hide soldier_kingdom
    show kallen at right
    kallen "Tch. [oghi()]'s dogs, already."
    show kaworu at left
    kaworu "I'll fight too!"
    kallen "On foot? They'll crush you!"
    hide kaworu
    hide kallen
    with dissolve
    lelouch "My KING has a second seat. Your friend can ride with me, if we get there in time."
    lelouch "But we can't win a long fight here. As soon as my KING is across, we leave."
    show kallen at right
    kallen "I'm not leaving without [kaworu()]!"
    hide kallen with dissolve

    $ game.primary_objective = _("Bring the KING to the other side.")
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
    call l_tutorial('story_health') # kaworu has 1 HP: one hit is death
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
        kaworu "[kallen.name!u]! WAIT."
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
