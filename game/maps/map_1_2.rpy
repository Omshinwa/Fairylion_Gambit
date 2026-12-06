# MAP 1-2 (draft): rendezvous point A, a hidden hangar.
# lelouch, kallen and kaworu meet nunnally, the scientist and the mercenary. They join the team (TEAM), with the
# hangar's BISHOP and PAWN: the player's first robots (ROBOTS).
# Then soldiers of the Holy Empire find the hangar: the first fight with a deployment (story_map_setup).
# Win: checkmate their KING. Lose: lelouch's KING is checkmated.

label l_map_1_2:
    stop music
    call l_black_scene_change
    show bg bunker:
        xysize (1.0, 1.0)
    with dissolve
    "Rendezvous point A."

    $ game = Game('l_map_1_2')
    $ chess = Chess_control((8,6), bg='bunker', bg_board='metal')
    $ chess.set_fen("8/8/8/8/8/8")
    show screen s_battlefield(chess) with dissolve

    # in the hangar: the mercenary's BISHOP, an empty PAWN, and the scientist and nunnally on foot
    $ chess.drop('B', 'f5', 0)
    $ get('B').pilot = mercenary
    $ chess.drop('P', 'd5', 2)
    $ chess.drop(scientist, 'd6', 0)
    $ chess.drop(nunnally, 'e6', 0)
    with dissolve

    # lelouch's convoy comes in
    play sound 'sound/board/tank.wav'
    $ chess.drop_with('K', 'a2')
    $ get('K').pilot = lelouch
    call l_move_piece('a2c2', 0.5)
    $ chess.drop_with('R', 'a1')
    $ get('R').pilot = kallen
    call l_move_piece('a1c1', 0.5)
    if kaworu not in DEAD_OR_DESERT:
        $ chess.drop_with('P', 'a3')
        $ get('P').pilot = kaworu
        call l_move_piece('a3b3', 0.4)
    pause 0.3

    $ chess.ui['arrows'] = {(chess.TO_POS('f5'), chess.TO_POS('c2'))} # the BISHOP aims at the KING
    show mercenary at right
    mercenary "Stop right there. This hangar is private property."
    mercenary "Unless you're paying. Then it's whatever you want it to be."
    show kallen at left
    kallen "A BISHOP? Who's piloting that thing?"
    hide kallen
    show lelouch at left
    lelouch "Lower your aim, [mercenary()]. It's me."
    $ chess.ui['arrows'] = set()
    mercenary "Boss! You're late. Late costs extra."
    lelouch "Put it on my account."
    mercenary "Your account is the only reason I'm still here."
    hide mercenary
    show kallen at right
    kallen "You hired a mercenary?"
    lelouch "He guards what I can't afford to lose."
    hide lelouch
    hide kallen
    with dissolve

    show mercenary at right
    show kaworu at left
    mercenary "[mercenary()], at your service. Two coins a battle, and I never ask who we're fighting."
    kaworu "And if we run out of coins?"
    mercenary "Then I'll fight for free. Once. As a sample."
    hide kaworu
    hide mercenary
    with dissolve

    # the scientist runs to the ROOK
    call l_move_piece('d6d4', 0.4)
    show scientist at right
    scientist "Is it them? It's them! Oh, look at the ROOK!"
    scientist "The left tread is worn down to the frame. Someone has been charging head first into everything."
    show kallen at left
    kallen "...Excuse me?"
    scientist "You must be the Lion of the battlefield! I've read all your battle reports. Mostly the damage sections."
    hide kallen
    show lelouch at left
    lelouch "[scientist()]. She has kept my CHESSMEN running for years."
    scientist "Six years and four months. Not that I count. I do count."
    hide scientist
    hide lelouch
    with dissolve

    # nunnally comes to the KING
    call l_move_piece('e6d3', 0.6)
    show nunnally at right
    nunnally "Brother!"
    show kallen at left
    kallen "...Brother?"
    hide kallen
    show lelouch at left
    lelouch "Nunnally. Are you hurt?"
    nunnally "I'm fine. [mercenary()] didn't let anyone come near the hangar."
    show mercenary at right
    mercenary "It wasn't easy. Your sister kept trying to pay me in cookies."
    show nunnally at right
    nunnally "They were good cookies."
    hide lelouch
    show kallen at left
    kallen "You have a sister."
    hide nunnally
    show lelouch at right
    lelouch "Is that so surprising?"
    kallen "You don't look like someone with a family."
    lelouch "..."
    show kaworu at left
    kaworu "\"Someone I have to pick up\"... So that's who."
    hide kaworu
    hide kallen
    hide lelouch
    with dissolve

    show lelouch at left
    lelouch "The BISHOP and the PAWN in this hangar are mine too. From now on, we travel together."
    show scientist at right
    scientist "Finally! Real field data!"
    hide scientist
    show nunnally at right
    nunnally "I can help too, brother. I could pilot the PAWN, I've practiced in the lab..."
    lelouch "No."
    nunnally "..."
    hide nunnally
    show scientist at right
    scientist "Then the PAWN is mine. It's the only CHESSMAN I know how to drive. For tests, mostly."
    call l_move_piece('d4d5', 0.4) # the scientist enters the PAWN
    $ TEAM += [pilot for pilot in (nunnally, scientist, mercenary) if pilot not in TEAM]
    $ ROBOTS = [story_new_robot(fen) for fen in 'krpbp'] # the convoy's KING, ROOK and PAWN, and the hangar's BISHOP and PAWN
    hide scientist
    hide lelouch
    with dissolve

    # the Holy Empire found the hangar
    play sound 'sound/board/alarm_107.wav'
    with vpunch
    show mercenary at right
    mercenary "Company. [name('Imperial')] colors, coming through the main gate."
    show lelouch at left
    lelouch "So [name('the Holy Empire')] had the same intel."
    hide mercenary
    show kallen at right
    kallen "Let them come. I owe them a few."
    hide kallen
    show scientist at right
    scientist "An attack on the hangar? But my calibrations!"
    hide scientist
    show mercenary at right
    mercenary "Relax, doc. Fighting's my job. And my job isn't free."
    lelouch "Everyone to a CHESSMAN. Nunnally, stay in the lab."
    hide mercenary
    show nunnally at right
    nunnally "...Yes, brother."
    hide nunnally
    hide lelouch
    with dissolve

    # the fight: a new board, the enemy at the gate, and a deployment
    show black onlayer screens with dissolve
    hide screen s_battlefield
    if g.difficulty == 'easy':
        $ story_map_setup('l_map_1_2', "1n2kb2/4p3/8/8/8/8 w - - 0 1", bg='bunker', bg_board='metal')
    else:
        $ story_map_setup('l_map_1_2', "1n2kb2/3pp3/8/8/8/8 w - - 0 1", bg='bunker', bg_board='metal')
    $ game.custom_objective = _("Checkmate the enemy KING.")
    show screen s_battlefield(chess)
    hide black onlayer screens with dissolve
    show soldier_empire at right
    soldier_empire "The traitor's KING is in there! Take it, and take whoever drives it alive!"
    hide soldier_empire
    show lelouch at left
    lelouch "Choose your CHESSMEN. Only a pilot who can drive one can take it."
    hide lelouch
    jump l_preparation

label l_map_1_2_endTurn:
    if not get('b') and not_done('1', 'onceEveryFight'): # their BISHOP was destroyed
        show scientist at right
        scientist "Did you see that? Their BISHOP folded at the joint! I'm writing this down."
        hide scientist
    return

label l_map_1_2_Lost:
    lelouch "Not here... Not with Nunnally inside."
    return

label l_map_1_2_Win:
    show soldier_empire at right
    soldier_empire "Fall back! Report to the commander: the KING has an army now!"
    hide soldier_empire
    with dissolve

    show scientist at right
    scientist "Fascinating. Truly fascinating. I need to take everything apart."
    show lelouch at left
    lelouch "Not tonight. They'll send more, and this hangar isn't hidden anymore."
    hide scientist
    show mercenary at right
    mercenary "We're moving out, then. Where to, boss?"
    lelouch "Where I promised [kallen()] we would go."
    hide mercenary
    show kallen at right
    kallen "The Prince."
    lelouch "The Prince."
    return
