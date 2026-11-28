label l_pre_map_1_1:
    lelouch "Currently I control 3 CHESSMEN. 1 King, 1 Rook."

# MAP 1-1: on the way to rendezvous point A, kallen and lelouch meet kaworu, kallen's friend.
# oghi's men catch up with them: kaworu joins the team (TEAM) and pilots the spare PAWN of lelouch's convoy.
# Win: no enemy CHESSMAN left (eval_map_1_1). Lose: lelouch's KING is checkmated.
# The next map is 1-2 (rendezvous point A). Until it's written, the random battles start after this one
# (STORY_RANDOM_FROM in src/story_battles.rpy).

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
    lelouch "First, let's go to rendez-vous point A."
    # switch scene
    # a KING and a ROOK moves in the desert
    # kaworu is here

    # should my pieces be able to rescue yet?
    hide kallen
    hide lelouch
    with dissolve

    $ game = Game('l_map_1_1')
    $ TEAM = [p for p in TEAM if p is not kaworu] or [kallen, lelouch] # kaworu joins below
    $ chess = Chess_control((6,6), bg='desert', bg_board='sand')
    $ chess.set_fen("6/6/6/6/6/6")
    show screen s_battlefield(chess) with dissolve
    $ chess.drop_with('K', 'a1')
    $ get('K').pilot = lelouch
    play sound 'sound/board/tank.wav'
    $ chess.drop_with('R', 'a2')
    $ get('R').pilot = kallen
    pause 0.3
    call l_move_piece('a2f2', 0.5)
    call l_move_piece('a1b1', 0.4)
    pause 0.3

    # kaworu runs to them, on foot
    $ chess.drop_with(kaworu, 'd4', 0, direction='up')
    pause 0.2
    call l_move_piece('d4d3', 0.4)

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

    lelouch "Introductions can wait. We were followed."
    $ chess_camera.center_on()
    play sound 'sound/board/tank.wav'
    $ chess.drop_with('n', 'd6')
    pause 0.2
    play sound 'sound/board/foot_road.wav'
    $ chess.drop_with('p', 'b5')
    $ chess.drop_with('p', 'e5')
    if g.difficulty != 'easy':
        $ chess.drop_with('p', 'c5')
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
    lelouch "Not if you're in a CHESSMAN."
    lelouch "I control three CHESSMEN. A KING, a ROOK..."
    play sound 'sound/board/tank.wav'
    $ chess.drop_with('P', 'd2', 2, direction='down')
    pause 0.3
    lelouch "...and a PAWN my convoy left behind. Nobody pilots it."
    lelouch "Can you pilot a PAWN?"
    show kaworu at left
    kaworu "Leave it to me!"
    call l_move_piece('d3d2', 0.4) # kaworu enters the PAWN
    $ TEAM.append(kaworu)
    kaworu "It's a bit cramped... but it moves!"
    show kallen at right
    kallen "[kaworu()], stay close to my ROOK. A PAWN can't take a hit like I can."
    hide kaworu
    hide kallen
    with dissolve

    $ game.custom_objective = _("Destroy every enemy CHESSMAN.")
    $ chess.side = chess.player # the scripted moves above don't leave the turn to the player
    jump l_start_battle

init python:
    def eval_map_1_1(self):
        """Won when the enemy has no CHESSMAN left, see eval_map_1_0 (maps/map_1_0.rpy)."""
        if not self.get_pieces(1):
            return c.MAX_SCORE
        return self.eval_default()

label l_map_1_1_start:
    call l_tutorial('story_health') # kaworu has 2 HP: a destroyed CHESSMAN costs HP
    $ chess.stalemate_flag = 2 # a side that can't move loses: the enemy has no KING to checkmate
    $ chess.goal = eval_map_1_1
    return

label l_map_1_1_endTurn:
    if not get('n') and not_done('1', 'onceEveryFight'): # their KNIGHT was destroyed
        soldier_kingdom "Our KNIGHT is down! Hold the line!"
    return

label l_map_1_1_Lost:
    lelouch "A miscalculation... It won't happen twice."
    return

label l_map_1_1_Win:
    show soldier_kingdom at right
    soldier_kingdom "Retreat! Tell [oghi()] the Lion has friends now!"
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

    show kaworu at left
    show kallen at right
    kaworu "Phew... We did it!"
    kallen "Not bad, for someone who walked all the way here."
    kaworu "I told you, I came to help. I'm not going back."
    hide kaworu
    show lelouch at left
    lelouch "Then keep the PAWN."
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
