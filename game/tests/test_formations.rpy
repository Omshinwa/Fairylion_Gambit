# Tests for the formations (src/formations.rpy): the FORMATION screen (LOAD, SAVE, RENAME) of the deployment
# and of the PREPARATION menu of the world map.
#
#   TEAM = [lelouch, kallen, kaworu, nunnally], loyalty B, kallen in the TRAINING ROOM.
#   ROBOTS = a KING, a ROOK, a KNIGHT and 2 PAWNs (story robots, like map 1-2's).
#   The formation of most tests, 8 wide:  b1 ROOK (kallen), e1 KING (lelouch), g1 KNIGHT (kaworu), c2 PAWN (nunnally).

# the world map calls the menu, then it's back on the map
label l_test_formations_editor:
    call l_formations
    $ formation_test_closed = True
    pause
    return

testsuite formations:
    setup:
        $ done_flag["oncePerRun"].add('tuto_basic')
        $ done_flag["oncePerRun"].add('tuto_preparation')
        $ done_flag["oncePerRun"].add('tuto_loyalty') # its tutorial card would eat the clicks (src/loyalty.rpy)

    before testcase:
        $ rogue = False
        $ ship_unlocked = True
        $ g.progress = STORY_RANDOM_FROM
        $ TEAM = [lelouch, kallen, kaworu, nunnally]
        $ [setattr(pilot, 'health', pilot.max_health) for pilot in TEAM]
        $ [setattr(pilot, 'deployed', False) for pilot in TEAM]
        $ [setattr(pilot, 'trust', 15) for pilot in TEAM] # loyalty B: nobody keeps a heart in reserve (src/loyalty.rpy)
        $ SHIP_ROOMS = {'training': ShipRoom('training')}
        $ ship_assign(kallen, SHIP_ROOMS['training'])
        $ ROBOTS = [story_new_robot(fen) for fen in 'krnpp']
        $ formations = [None] * FORMATION_SLOTS
        $ formation_names = [None] * FORMATION_SLOTS
        $ formation_draft = None
        $ formation_test_closed = False

    testcase editor_saves_a_formation:
        description "The PREPARATION menu: SAVE keeps what's on the board in a formation; nobody leaves their ship room"

        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        assert eval (tuple(chess.size) == (8, 2))
        assert eval (formation_is_king(chess.board[chess.TO_POS('e1')]))

        $ rook = [robot for robot in ROBOTS if robot.type == '+'][0]
        $ knight = [robot for robot in ROBOTS if robot.type == 'L'][0]
        $ f_prep_drop_piece(rook, chess.TO_POS('b1'))
        $ f_prep_drop_piece(kallen, chess.TO_POS('b1'))
        $ f_prep_drop_piece(lelouch, chess.TO_POS('e1'))
        $ f_prep_drop_piece(knight, chess.TO_POS('g1'))
        $ f_prep_drop_piece(kaworu, chess.TO_POS('g1'))
        $ f_prep_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_dismiss()
        assert eval (rook.pilot is kallen and knight.pilot is kaworu)
        assert eval (ship_room_of(kallen) is SHIP_ROOMS['training']) # the menu only makes a formation

        click "FORMATION"
        pause until screen 's_formations'
        click "FORMATION 2"
        click "SAVE"
        pause until eval (formations[1] is not None)
        $ formation = formations[1]
        assert eval (formation['back'][1] == (robot_uid(rook), '+', [kallen]))
        assert eval (formation['back'][4][1:] == ('#', [lelouch]))
        assert eval (formation['back'][6] == (robot_uid(knight), 'L', [kaworu]))
        assert eval (formation['pawns'] == {2: nunnally})
        assert eval (renpy.get_screen('s_formations') is not None) # still open: its preview shows the new formation

        click "BACK"
        pause until eval (renpy.get_screen('s_formations') is None)
        click "BACK"
        pause until eval (formation_test_closed)
        assert eval (not formation_editing and tuple(chess.size) == (8, 8)) # reset_board: the world map's empty board
        assert eval (not [pilot for pilot in TEAM if pilot.deployed])
        assert eval (ship_room_of(kallen) is SHIP_ROOMS['training'])
        assert eval (formation_draft == formation) # the board is kept for the next visit

    testcase editor_loads_a_formation:
        description "LOAD puts a formation on the PREPARATION menu's board, which is still there at the next visit"

        $ king, rook, knight = [[robot for robot in ROBOTS if robot.type == t][0] for t in '#+L']
        $ formations[3] = {'back': {1: (robot_uid(rook), '+', [kallen]), 4: (robot_uid(king), '#', [lelouch]), 6: (robot_uid(knight), 'L', [kaworu])}, 'pawns': {2: nunnally}}
        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        assert eval (chess.board[chess.TO_POS('b1')] is c.EMPTY)

        click "FORMATION"
        pause until screen 's_formations'
        click "FORMATION 4"
        click "LOAD"
        pause until eval (renpy.get_screen('s_formations') is None)
        assert eval (chess.board[chess.TO_POS('b1')].type == '+' and chess.board[chess.TO_POS('b1')].pilot is kallen)
        assert eval (chess.board[chess.TO_POS('e1')].pilot is lelouch and chess.board[chess.TO_POS('c2')].pilot is nunnally)
        assert eval (chess.board[chess.TO_POS('g1')].type == 'L' and chess.board[chess.TO_POS('g1')].pilot is kaworu)
        run Jump('l_formations_close')
        pause until eval (formation_test_closed)

        $ formation_test_closed = False
        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        assert eval (chess.board[chess.TO_POS('g1')].pilot is kaworu and chess.board[chess.TO_POS('c2')].pilot is nunnally)
        run Jump('l_formations_close')
        pause until eval (formation_test_closed)

    testcase editor_6_wide_keeps_edge_columns:
        description "The WIDE toggle, to 6: the board's edge columns go back to the reserve but are kept, back to 8 puts them back; CLEAR empties them too"

        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        $ f_prep_drop_piece([robot for robot in ROBOTS if robot.type == '+'][0], chess.TO_POS('a1'))
        $ f_prep_drop_piece(kallen, chess.TO_POS('a1'))
        $ f_prep_drop_piece([robot for robot in ROBOTS if robot.type == 'L'][0], chess.TO_POS('g1'))
        $ f_prep_drop_piece(kaworu, chess.TO_POS('g1'))
        $ f_prep_drop_piece(nunnally, chess.TO_POS('h2'))
        $ f_dismiss()

        click id "formation_width" # the toggle: to 6 wide
        pause until eval (tuple(chess.size) == (6, 2))
        assert eval (formation_is_king(chess.board[chess.TO_POS('d1')])) # e1 -> d1
        assert eval (chess.board[chess.TO_POS('f1')].type == 'L' and chess.board[chess.TO_POS('f1')].pilot is kaworu) # g1 -> f1
        assert eval (not kallen.deployed and not nunnally.deployed)
        assert eval (not [robot for robot in ROBOTS if robot.type == '+' and robot.deployed])

        # the ROOK and kallen of the a column are put on the board: the a column is gone
        $ f_prep_drop_piece([robot for robot in ROBOTS if robot.type == '+'][0], chess.TO_POS('a1')) # b1 on 8 wide
        $ f_prep_drop_piece(kallen, chess.TO_POS('b2')) # c2 on 8 wide
        $ f_dismiss()
        click "6 WIDE" # the toggle shows the board's width: back to 8 wide
        pause until eval (tuple(chess.size) == (8, 2))
        assert eval (chess.board[chess.TO_POS('a1')] is c.EMPTY)
        assert eval (chess.board[chess.TO_POS('b1')].type == '+' and chess.board[chess.TO_POS('b1')].pilot is None)
        assert eval (chess.board[chess.TO_POS('c2')].pilot is kallen and chess.board[chess.TO_POS('h2')].pilot is nunnally)
        assert eval (chess.board[chess.TO_POS('g1')].pilot is kaworu)

        click id "formation_width" # to 6 wide
        pause until eval (tuple(chess.size) == (6, 2))
        click "CLEAR"
        pause until eval (formation_empty(formation_draft))
        click id "formation_width" # to 8 wide
        pause until eval (tuple(chess.size) == (8, 2))
        assert eval (chess.board[chess.TO_POS('h2')] is c.EMPTY and not nunnally.deployed)
        run Jump('l_formations_close')
        pause until eval (formation_test_closed)

    testcase deployment_loads_a_formation:
        description "LOAD of the deployment's FORMATION screen: a pilot in a ship room leaves it"

        $ king, rook, knight = [[robot for robot in ROBOTS if robot.type == t][0] for t in '#+L']
        $ formations[2] = {'back': {1: (robot_uid(rook), '+', [kallen]), 4: (robot_uid(king), '#', [lelouch]), 6: (robot_uid(knight), 'L', [kaworu])}, 'pawns': {2: nunnally}}
        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1') # robots made again: same uids
        run Jump('l_preparation')
        pause until screen 's_battlefield'

        click "FORMATION"
        pause until screen 's_formations'
        click "FORMATION 3"
        click "LOAD"
        pause until eval (chess.board[chess.TO_POS('c2')] is not c.EMPTY)
        assert eval (renpy.get_screen('s_formations') is None)
        assert eval (chess.board[chess.TO_POS('b1')].type == '+' and chess.board[chess.TO_POS('b1')].pilot is kallen)
        assert eval (chess.board[chess.TO_POS('e1')].type == '#' and chess.board[chess.TO_POS('e1')].pilot is lelouch)
        assert eval (chess.board[chess.TO_POS('g1')].type == 'L' and chess.board[chess.TO_POS('g1')].pilot is kaworu)
        assert eval (chess.board[chess.TO_POS('c2')].type == '^' and chess.board[chess.TO_POS('c2')].pilot is nunnally)
        assert eval (len(story_pawns()) == 1)
        assert eval (ship_room_of(kallen) is None) # pulled out of the TRAINING ROOM to fight

        # loading it again changes nothing
        $ formation_load(2)
        assert eval (chess.board[chess.TO_POS('b1')].pilot is kallen and len(story_pawns()) == 1)
        assert eval (len([piece for piece in chess.get_pieces(chess.player) if isinstance(piece, Robot_Piece)]) == 4)

    testcase deployment_saves_a_formation:
        description "SAVE of the deployment's FORMATION screen keeps what's on the board; replacing a formation asks first"

        $ formations[4] = {'back': {}, 'pawns': {3: kaworu}}
        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_preparation')
        pause until screen 's_battlefield'
        $ rook = [robot for robot in ROBOTS if robot.type == '+'][0]
        $ f_prep_drop_piece(rook, chess.TO_POS('b1'))
        $ f_prep_drop_piece(kallen, chess.TO_POS('b1'))
        $ f_prep_drop_piece(lelouch, chess.TO_POS('e1'))
        $ f_prep_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_dismiss()

        click "FORMATION"
        pause until screen 's_formations'
        click "FORMATION 5"
        click "SAVE"
        pause until screen 'confirm'
        click "Yes"
        pause until eval (formations[4]['pawns'] == {2: nunnally})
        assert eval (formations[4]['back'][1] == (robot_uid(rook), '+', [kallen]))
        assert eval (formations[4]['back'][4][1:] == ('#', [lelouch]))

    testcase six_wide_deployment_leaves_out_edges:
        description "On a 6-wide board, LOAD leaves out the formation's edge columns without calling them missing; SAVE leaves them empty"

        $ king, rook, knight = [[robot for robot in ROBOTS if robot.type == t][0] for t in '#+L']
        $ formations[1] = {'back': {0: (robot_uid(rook), '+', [kallen]), 4: (robot_uid(king), '#', [lelouch]), 6: (robot_uid(knight), 'L', [kaworu])}, 'pawns': {7: nunnally}}
        $ story_map_setup('l_map_1_test', '2k3/6/6/6/6/6 w - - 0 1')
        run Jump('l_preparation')
        pause until screen 's_battlefield'
        assert eval (tuple(chess.size) == (6, 6))

        assert eval (formation_put(formations[1]) == [])
        assert eval (chess.board[chess.TO_POS('d1')].pilot is lelouch) # e1 -> d1
        assert eval (chess.board[chess.TO_POS('f1')].type == 'L' and chess.board[chess.TO_POS('f1')].pilot is kaworu) # g1 -> f1
        assert eval (not kallen.deployed and not nunnally.deployed)
        assert eval (not [robot for robot in ROBOTS if robot.type == '+' and robot.deployed])

        $ formation_save(1)
        assert eval (sorted(formations[1]['back']) == [4, 6] and formations[1]['pawns'] == {})

    testcase rename_a_formation:
        description "A click on the selected formation, or RENAME, names it; an empty name gives the default back"

        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_preparation')
        pause until screen 's_battlefield'
        click "FORMATION"
        pause until screen 's_formations'
        click "FORMATION 1"
        click "FORMATION 1"
        pause until eval (renpy.get_screen('s_formations').scope['renaming'] is not None)
        type "RUSH" # a default name isn't in the field: the new one replaces it
        assert eval (formation_names[0] == 'RUSH') # kept as it's typed
        keysym "K_RETURN"
        pause until eval (renpy.get_screen('s_formations').scope['renaming'].done)
        assert eval (formation_name(0) == 'RUSH')

        click "RENAME"
        pause until eval (not renpy.get_screen('s_formations').scope['renaming'].done)
        keysym "K_BACKSPACE"
        keysym "K_BACKSPACE"
        keysym "K_BACKSPACE"
        keysym "K_BACKSPACE"
        keysym "K_RETURN"
        pause until eval (renpy.get_screen('s_formations').scope['renaming'].done)
        assert eval (formation_names[0] is None and formation_name(0) == 'FORMATION 1')

    testcase load_skips_whats_missing:
        description "A robot that's gone, a pilot who left: skipped, the rest is placed"

        $ king, rook, knight = [[robot for robot in ROBOTS if robot.type == t][0] for t in '#+L']
        $ formations[0] = {'back': {1: (robot_uid(rook), '+', [kallen]), 4: (robot_uid(king), '#', [lelouch]), 6: (999, 'L', [kaworu])}, 'pawns': {2: nunnally}}
        $ TEAM.remove(kallen) # she left
        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_preparation')
        pause until screen 's_battlefield'

        $ missing = formation_put(formations[0])
        assert eval (missing == [kallen.name, 'KNIGHT', kaworu.name])
        assert eval (chess.board[chess.TO_POS('b1')].type == '+' and chess.board[chess.TO_POS('b1')].pilot is None) # her ROOK, empty
        assert eval (chess.board[chess.TO_POS('g1')] is c.EMPTY)
        assert eval (chess.board[chess.TO_POS('e1')].pilot is lelouch and chess.board[chess.TO_POS('c2')].pilot is nunnally)
        assert eval (not kaworu.deployed)

    testcase loyalty_checked_at_load_only:
        description "A pilot who won't risk their last heart can be put in a formation, but the deployment's LOAD skips them"

        $ nunnally.trust = 5 # loyalty C: her only heart is kept in reserve
        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        $ f_prep_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_dismiss()
        assert eval (chess.board[chess.TO_POS('c2')].pilot is nunnally)
        $ formation_save(0)
        assert eval (formations[0]['pawns'] == {2: nunnally})
        run Jump('l_formations_close')
        pause until eval (formation_test_closed)

        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_preparation')
        pause until screen 's_battlefield'
        assert eval (formation_put(formations[0]) == [nunnally.name])
        assert eval (chess.board[chess.TO_POS('c2')] is c.EMPTY and not nunnally.deployed)

    testcase formation_screen_pages:
        description "6 formations a page: PAGE 2 shows FORMATION 7 to 12, SAVE goes in the one picked there; changing page drops the selection"

        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_preparation')
        pause until screen 's_battlefield'
        $ f_prep_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_dismiss()

        click "FORMATION"
        pause until screen 's_formations'
        click "FORMATION 6"
        pause until eval (renpy.get_screen('s_formations').scope['selected'] == 5)
        click "PAGE 2"
        pause until eval (renpy.get_screen('s_formations').scope['page'] == 1)
        assert eval (renpy.get_screen('s_formations').scope['selected'] is None)
        click "FORMATION 12"
        click "SAVE"
        pause until eval (formations[11] is not None)
        assert eval (formations[11]['pawns'] == {2: nunnally})
        assert eval (all(formation is None for formation in formations[:11]))

        click "PAGE 1"
        pause until eval (renpy.get_screen('s_formations').scope['page'] == 0)
        click "BACK"
        pause until eval (renpy.get_screen('s_formations') is None)

    testcase old_save_gets_the_new_formations:
        description "A save from when there were 6 formations: after loading, the 6 new ones are empty"

        assert eval (formation_after_load in config.after_load_callbacks)
        $ formations = [None] * 5 + [{'back': {}, 'pawns': {3: kaworu}}]
        $ formation_names = [None] * 5 + ['RUSH']
        $ formation_after_load()
        assert eval (len(formations) == len(formation_names) == FORMATION_SLOTS == 12)
        assert eval (formations[5]['pawns'] == {3: kaworu} and formation_name(5) == 'RUSH')
        assert eval (all(formation is None for formation in formations[6:]) and formation_name(11) == 'FORMATION 12')

    testcase old_save_gets_the_formation_names:
        description "A save from when formations were called team presets: after loading, they're the formations, and the old names are gone"

        $ formations = [None] * FORMATION_SLOTS
        $ store.team_presets = [None] * 6
        $ store.team_presets[2] = {'back': {}, 'pawns': {3: kaworu}}
        $ store.team_preset_names = [None, None, 'RUSH', None, None, None]
        $ store.team_preset_draft = {'back': {}, 'pawns': {2: nunnally}}
        $ formation_after_load()
        assert eval (formations[2]['pawns'] == {3: kaworu} and formation_name(2) == 'RUSH' and len(formations) == FORMATION_SLOTS)
        assert eval (formation_draft['pawns'] == {2: nunnally})
        assert eval (not hasattr(store, 'team_presets') and not hasattr(store, 'team_preset_names') and not hasattr(store, 'team_preset_draft'))
