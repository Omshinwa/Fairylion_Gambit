label l_map_1_0:
    stop music
    call l_black_scene_change
    
    jagen "Test, im dead so this shouldnt display."
    "3 years later into the conflict-"

    $ game = Game('l_map_1_0')
    $ TEAM = [kallen, lelouch] # the flashback team of map 0-4 is over (TEAM is shown by the rewards screen)
    $ chess = Chess_control((5,5), bg='desert', bg_board='sand')
    $ chess.set_fen("5/5/5/5/5")
    $ chess.drop(kallen, 'c3', 0)
    $ chess.drop(oghi, 'e3', 1)
    show screen s_battlefield(chess) with dissolve
    with dissolve

    show kallen at left
    show oghi at right
    kallen "You traitors!"
    kallen "Not only defecting... but joining the [name('Imperials')]?!"
    oghi "[kallen()], give it up."
    oghi "The war is lost, the Prince is dead."
    kallen "You don't know that!"
    oghi "He's been missing for 3 years. Most of the platoon agree."
    kallen "You're crazy! Have you seen the way they think?!"
    oghi "Oh I do! Survival of the fittest? That talks to me."
    oghi "I'm good as long as I survive."
    kallen "..."
    oghi "Come [kallen()]. You have potential, they welcome skilled pilots."
    kallen "If you think I would ever join [name('the Empire')], you knew nothing about me."
    oghi "I'm sad to hear you say that..."
    $ chess_camera.center_on()
    play sound 'sound/board/foot_road.wav'
    $ chess.drop('i', 'c2', 0)
    with dissolve
    play sound 'sound/board/foot_road.wav'
    $ chess.drop('i', 'c4', 0)
    with dissolve
    show soldier_kingdom zorder 2 at left
    show kallen zorder -19 at left
    kallen "!"
    kallen "Let me go!"
    oghi "Then we will use you as leverage to prove our good faith to [name('the Empire')]."
    oghi "You know, you already have a reputation?"
    oghi "They call you {i}The Lion on the battlefield{/i}."
    oghi "Maybe has something to do with the hair?"
    kallen "!"
    kallen "Gnn! let me GO-OAAAH!"
    move kallen 1 left time 0.5
    $ chess.remove_piece(get(kallen))
    with dissolve
    hide kallen
    "{i}[kallen()] ran away."
    oghi "!"
    oghi "What are you waiting for? Go after her!"
    oghi "Use the CHESSMEN if you have to!"
    scene
    scene onlayer screens
    with dissolve

    show bg desert:
        xysize (1.0, 1.0)
    with dissolve

    $ chess = Chess_control((5,5), bg='desert', bg_board='sand')
    $ chess.set_fen("7/7/7/7/7/7")
    show screen s_battlefield(chess) with dissolve
    $ chess.drop_with(kallen, 'g3', 0)
    kallen "Ha... Ha..."
    kallen "They're still behind me!"
    # put an arrow on every sq on the A sq
    $ chess.ui['arrows'] = {(chess.XY_TO_POS[0][j], chess.XY_TO_POS[0][j]) for j in range(chess.size[1])}
    $ chess_camera.center_on(chess.XY_TO_POS[0][0])
    pause
    $ AUTO_CENTER_ON_SPEAK_CHAR_BATTLEFIELD = False
    kallen "The mountains are over there."
    kallen "I might just be able to hide."
    $ AUTO_CENTER_ON_SPEAK_CHAR_BATTLEFIELD = True

    $ chess_camera.center_on()

    move kallen 1 left
    pause 0.3
    $ chess.drop_with('n', 'g4')
    $ chess_camera.center_on('g4')
    soldier_kingdom "You won't get very far."
    kallen "!"

    # $ chess_camera.move(800, 0, 0.5)
    # pause 0.5
    # show lelouch zorder -1 at left
    # show nunnally at left
    # $ MOVE_SPEAK_CHAR_FORWRD[0] = False
    # nunnally "Brother, she's coming. And she has pursuers."
    # lelouch "Just as expected, let's bail her out."
    # hide lelouch
    # hide nunnally
    # with dissolve

    $ game.custom_objective = _("[kallen()] escapes (reaches column A).")
    jump l_start_battle

    move kallen 1 left
    kallen "?! What's this."
    kallen "What is an empty ROOK doing here?"
    "a rook attacks and free kallen, Kallen runs toward the rook but finds it empty."
    "Do you want to live? do you want to beat the empire? Then follow my instructions."
    "Beat the empire..."

init python:
    def kallen_piece_1_0(engine):
        """The piece Kallen is in: on foot, or in the KING's second seat once Lelouch rescued her (easy mode).
        Seats hold Pilots on the board, pilot ids in the AI's copy (engine_utils copy)."""
        for piece in engine.get_pieces(0):
            for pilot in piece._pilot:
                if pilot is not None and getattr(pilot, 'id', pilot) == 'kallen':
                    return piece
        return None

    # lessons:
    # set a -c.MAX_SCORE and a c.MAX_SCORE condition
    def eval_map_1_0(self):
        kallen_on_board = kallen_piece_1_0(self)
        if kallen_on_board is None:
            return -c.MAX_SCORE
        kallen_x = kallen_on_board.x
        if kallen_x == 0:
            return c.MAX_SCORE
        kallen_position_bonus = (6 - kallen_x) * 10
        return self.eval_default() + kallen_position_bonus

label l_map_1_0_start:
    call l_tutorial('story_stranded')
    # $ game.win_con = 'get(kallen) and get(kallen).x == 0' # on first rank
    $ chess.stalemate_flag = 2
    python:
        chess.CRITICAL[0] = [get(kallen)]
    $ chess.goal = eval_map_1_0
    return

label l_map_1_0_Lost:
    lelouch "That idiot...!"
    return

label l_map_1_0_endTurn:
    $ sq = get(kallen).pos_a8
    if len(chess.history) > 9 and not_done('1', 'onceEveryFight'):
        kallen "I can't make any progress..."
        if chess.is_sq_atk(chess.A8_TO_POS('a5')):
            $ chess.drop_with('K', 'a2')
        else:
            $ chess.drop_with('K', 'a5')
        $ get('K').pilot = lelouch
        kallen "?!"
        kallen "A Chessman KING?"
        lelouch "Let's get her out of here."
        $ chess.CRITICAL[0].append(get('K'))
        $ get('K')._pilot.append(None)
        call l_tutorial('story_rescue')
    return

label l_map_1_0_Win:
    # $ chess.remove_with(get(kallen), direction='left')
    # $ chess.remove_with(get(lelouch), direction='left')
    soldier_kingdom "Damnit. They're out of reach, I better report back."
    if get('n'):
        $ chess.remove_with(get('n'), direction='right')
    pause .5

    if get(lelouch) is None:
        $ chess.drop('K', 'b6')
        $ get('K').pilot = lelouch
        with dissolve
    elif get(kallen) is get(lelouch): # easy: she rode out in the KING's second seat, she steps out
        $ seats = get('K')._pilot
        $ seats[seats.index(kallen)] = None
        $ free_sq, free_dir = free_side_of(get('K'))
        $ chess.drop_with(kallen, free_sq, direction=free_dir)
        pause .5

    # kallen has to be at least 2 space away from lelouch
    if abs(get(lelouch).x - get(kallen).x) + abs(get(lelouch).y - get(kallen).y) > 2:
        move kallen 1 toward lelouch

    show kallen at right
    kallen "..."
    kallen "Thank you, but who are you?"

    kallen "Only royalty and high ranking officers are allowed to pilot a Chessman KING."
    kallen "Prince...?"
    $ get('K').pilot = None
    $ free_sq, free_dir = free_side_of(get('K'))
    if free_sq is not None:
        $ chess.drop_with(lelouch, free_sq, direction=free_dir)
    $ get('K').check_for_pilot()
    show lelouch at left
    pause 1
    kallen "No... Who are you?"
    lelouch "Do you want to know where the prince is?"
    kallen "?!"
    lelouch "Do you want to defeat [name('the Holy Empire')]?"
    kallen "What are you talking about?! Who are you!"
    lelouch "Follow me."
    hide lelouch
    kallen "..."
    hide kallen

label l_map_1_0_bis:
    show black with dissolve
    $ chess.set_fen("7/7/7/7/7/7")
    $ chess.drop('R', 'd5', 2)
    $ chess.drop(lelouch, 'c2', 0)
    $ chess.drop(kallen, 'd3', 0)
    hide black with dissolve

    $ AUTO_CENTER_ON_SPEAK_CHAR_BATTLEFIELD = False
    pause 1
    move kallen 1 up

    show kallen at right

    kallen "This... how did you get it?"
    show lelouch at left
    lelouch "Can you pilot a ROOK?"
    kallen "What do you want from me?"
    lelouch "Pilot it. You'll need it to defeat [name('the Holy Empire')]."
    kallen "Defeat... [name('the Holy Empire')]..."

    $ game = Game('l_map_1_0_bis')
    $ game.custom_objective = _("Enter the ROOK and take arms.")
    jump l_start_battle

label l_map_1_0_bis_start:
    call l_tutorial('story_enter')
    $ game.win_con = "get('R') and kallen in get('R')._pilot"
    return

label l_map_1_0_bis_Lost:
    lelouch "idk how you even lost that"
    return

label l_map_1_0_bis_endTurn:
    if chess.is_stalemated(1):
        $ chess.side = 0
    return

label l_map_1_0_bis_Win:
    lelouch "Let's go, Fiery Lion. We have a long road ahead."

    scene
    with dissolve

    show bg desert:
        xysize (1.0, 1.0)
    with dissolve
    pause .1
    show oghi at right
    pause .05
    show soldier_kingdom at left
    oghi "What do you mean you lost them?"
    oghi "Go after them! Take more Chessmen if you have to!"
    $ g.progress = 101
    return