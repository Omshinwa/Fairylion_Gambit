# MAP 1-4 (draft): through the ruins of the royal castle, on the road to the Prince.
# The castle fell three years ago (chapter 0) and its walls are RUBBLE now. An Imperial patrol guards the courtyard:
# a fight with a deployment (story_map_setup) on a board with RUBBLE ('#', c.RUBBLE in python-packages/fairylion/CONSTANT.py).
# RUBBLE blocks the sliding CHESSMEN, and any CHESSMAN can move onto it to destroy it. Its tutorial cards
# ('rubble', then 'rubble2') show before the deployment.
# The enemy: a KING, a ROOK, a BISHOP and a PAWN, whatever the difficulty. The game's MCTS playing both sides
# (2026-12-02) found it about even against K, R, B and 2 PAWNS (it depends on the deployment).
# Win: checkmate their KING. Lose: lelouch's KING is checkmated.
# This is the last written map: the random battles start after it (STORY_RANDOM_FROM in src/story_battles.rpy).

label l_map_1_4:
    stop music
    call l_black_scene_change
    show bg castle:
        xysize (1.0, 1.0)
    with dissolve
    "The royal castle."

    show kallen at left
    show lelouch at right
    kallen "So this is the royal castle... It's so quiet."
    lelouch "[name('The Holy Empire')] took what they wanted, and left a patrol behind."
    lelouch "The siege brought down the outer walls. The courtyard is still full of them."
    kallen "And the Prince is past all this?"
    lelouch "Past the courtyard. Stay close, and stay quiet."
    hide kallen
    hide lelouch
    with dissolve

    play sound 'sound/board/tank.wav'
    show soldier_empire at right
    soldier_empire "Halt! This castle belongs to [name('the Holy Empire')]!"
    show lelouch at left
    lelouch "So much for quiet."
    hide soldier_empire
    hide lelouch
    with dissolve

    # the fight: in the courtyard, among the fallen walls
    show black onlayer screens with dissolve
    scene
    show bg castle:
        xysize (1.0, 1.0)
    $ story_map_setup('l_map_1_4', "1r1kb1/4p1/1#2#1/3#2/6/6 w - - 0 1", bg='castle', bg_board='sand')
    $ game.custom_objective = _("Checkmate the enemy KING.")
    show screen s_battlefield(chess)
    hide black onlayer screens with dissolve

    if scientist not in DEAD_OR_DESERT:
        show scientist at left
        scientist "Look at all this RUBBLE! Our ROOK and BISHOP can't shoot through it."
        scientist "Theirs can't either."
    if mercenary not in DEAD_OR_DESERT:
        show mercenary at right
        mercenary "Then we smash through it. Rubble doesn't shoot back."
    hide scientist
    hide mercenary
    with dissolve
    call l_tutorial('rubble')

    show lelouch at left
    lelouch "Use the walls. Let them come to us."
    hide lelouch with dissolve
    jump l_preparation

label l_map_1_4_endTurn:
    if len([piece for piece in chess.get_pieces(2) if piece.fen == c.RUBBLE]) < 3 and not_done('rubble', 'onceEveryFight'): # the first RUBBLE destroyed
        if scientist not in DEAD_OR_DESERT:
            scientist "The wall is down! Now the lines are open... for both sides."
    if not get('r') and not_done('rook', 'onceEveryFight'): # their ROOK was destroyed
        soldier_empire "Our ROOK! Hold the courtyard!"
    return

label l_map_1_4_Lost:
    lelouch "Not here... Not this close to the Prince. Again."
    return

label l_map_1_4_Win:
    show soldier_empire at right
    soldier_empire "Retreat! Warn the garrison!"
    hide soldier_empire
    show kallen at left
    show lelouch at right
    kallen "They'll be back with more."
    lelouch "By then, we'll be gone. The Prince is waiting."
    hide kallen
    hide lelouch
    with dissolve
    return
