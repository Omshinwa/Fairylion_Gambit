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
        $ done_flag["oncePerRun"].add('tuto_deployment')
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
        $ formation_editing = False # a testcase that failed in the PREPARATION menu didn't close it
        $ renpy.hide_screen('s_map_select')
        $ renpy.hide_screen('s_map_over_battle')
        $ renpy.hide_screen('s_formations') # SAVE leaves it open: a click on the FORMATION button under it would land on the panel
        $ formation_test_closed = False

    testcase editor_saves_a_formation:
        description "The PREPARATION menu: SAVE keeps what's on the board in a formation; nobody leaves their ship room"

        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        assert eval (tuple(chess.size) == (8, 2))
        assert eval (formation_is_king(chess.board[chess.TO_POS('e1')]))

        $ rook = [robot for robot in ROBOTS if robot.type == '+'][0]
        $ knight = [robot for robot in ROBOTS if robot.type == 'L'][0]
        $ f_deploy_drop_piece(rook, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(kallen, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(lelouch, chess.TO_POS('e1'))
        $ f_deploy_drop_piece(knight, chess.TO_POS('g1'))
        $ f_deploy_drop_piece(kaworu, chess.TO_POS('g1'))
        $ f_deploy_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_dismiss()
        assert eval (rook.pilot is kallen and knight.pilot is kaworu)
        assert eval (ship_room_of(kallen) is SHIP_ROOMS['training']) # the menu only makes a formation

        click id "formations_button" # FORMATIONS, in the middle of the top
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

        click id "formations_title" # FORMATIONS, the panel's title, closes it
        pause until eval (renpy.get_screen('s_formations') is None)
        click "WORLDMAP"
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

        click id "formations_button" # FORMATIONS, in the middle of the top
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

    testcase editor_load_takes_the_formation_width:
        description "LOAD in the PREPARATION menu switches the board to the formation's width: 6 for FORMATION 11 to 20, 8 for the others"

        $ king, rook, knight = [[robot for robot in ROBOTS if robot.type == t][0] for t in '#+L']
        $ formations[10] = {'back': {1: (robot_uid(rook), '+', [kallen]), 4: (robot_uid(king), '#', [lelouch])}, 'pawns': {2: nunnally}}
        $ formations[1] = {'back': {6: (robot_uid(knight), 'L', [kaworu])}, 'pawns': {7: nunnally}}
        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        assert eval (tuple(chess.size) == (8, 2))

        click id "formations_button"
        pause until screen 's_formations'
        click id "formations_page_3"
        pause until eval (renpy.get_screen('s_formations').scope['page'] == 2)
        click "FORMATION 11"
        click "LOAD"
        pause until eval (tuple(chess.size) == (6, 2))
        assert eval (chess.board[chess.TO_POS('a1')].type == '+' and chess.board[chess.TO_POS('a1')].pilot is kallen) # b1 on 8 wide
        assert eval (chess.board[chess.TO_POS('d1')].pilot is lelouch and chess.board[chess.TO_POS('b2')].pilot is nunnally)

        $ formation_load(1) # an 8-wide one: back to 8, its h column shows
        assert eval (tuple(chess.size) == (8, 2))
        assert eval (chess.board[chess.TO_POS('g1')].pilot is kaworu and chess.board[chess.TO_POS('h2')].pilot is nunnally)
        assert eval (chess.board[chess.TO_POS('b1')] is c.EMPTY and not kallen.deployed) # LOAD replaced the 6-wide one
        run Jump('l_formations_close')
        pause until eval (formation_test_closed)

    testcase editor_6_wide_keeps_edge_columns:
        description "The WIDE toggle, to 6: the board's edge columns go back to the reserve but are kept, back to 8 puts them back; CLEAR empties them too"

        run Jump('l_test_formations_editor')
        pause until eval (formation_editing and renpy.get_screen('s_battlefield') is not None)
        $ f_deploy_drop_piece([robot for robot in ROBOTS if robot.type == '+'][0], chess.TO_POS('a1'))
        $ f_deploy_drop_piece(kallen, chess.TO_POS('a1'))
        $ f_deploy_drop_piece([robot for robot in ROBOTS if robot.type == 'L'][0], chess.TO_POS('g1'))
        $ f_deploy_drop_piece(kaworu, chess.TO_POS('g1'))
        $ f_deploy_drop_piece(nunnally, chess.TO_POS('h2'))
        $ f_dismiss()

        click id "formation_width" # the toggle: to 6 wide
        pause until eval (tuple(chess.size) == (6, 2))
        assert eval (formation_is_king(chess.board[chess.TO_POS('d1')])) # e1 -> d1
        assert eval (chess.board[chess.TO_POS('f1')].type == 'L' and chess.board[chess.TO_POS('f1')].pilot is kaworu) # g1 -> f1
        assert eval (not kallen.deployed and not nunnally.deployed)
        assert eval (not [robot for robot in ROBOTS if robot.type == '+' and robot.deployed])

        # the ROOK and kallen of the a column are put on the board: the a column is gone
        $ f_deploy_drop_piece([robot for robot in ROBOTS if robot.type == '+'][0], chess.TO_POS('a1')) # b1 on 8 wide
        $ f_deploy_drop_piece(kallen, chess.TO_POS('b2')) # c2 on 8 wide
        $ f_dismiss()
        click id "formation_width" # back to 8 wide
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
        run Jump('l_deployment')
        pause until screen 's_battlefield'

        click id "formations_button" # FORMATIONS, in the middle of the top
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
        run Jump('l_deployment')
        pause until screen 's_battlefield'
        $ rook = [robot for robot in ROBOTS if robot.type == '+'][0]
        $ f_deploy_drop_piece(rook, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(kallen, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(lelouch, chess.TO_POS('e1'))
        $ f_deploy_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_dismiss()

        click id "formations_button" # FORMATIONS, in the middle of the top
        pause until screen 's_formations'
        click "FORMATION 5"
        click "SAVE"
        pause until screen 'confirm'
        click "Yes"
        pause until eval (formations[4]['pawns'] == {2: nunnally})
        assert eval (formations[4]['back'][1] == (robot_uid(rook), '+', [kallen]))
        assert eval (formations[4]['back'][4][1:] == ('#', [lelouch]))

    testcase deployment_worldmap_waits:
        description "The deployment's WORLDMAP: the world map over the battlefield, without a new day; its flag hides it, the same deployment is there"

        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_deployment')
        pause until screen 's_battlefield'
        $ rook = [robot for robot in ROBOTS if robot.type == '+'][0]
        $ f_deploy_drop_piece(rook, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(kallen, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(lelouch, chess.TO_POS('e1'))
        $ f_dismiss()
        assert eval (ship_room_of(kallen) is None) # she left the TRAINING ROOM to fight
        $ formation_save(0)
        $ formation_test_undo = g.items['undo']
        $ formation_test_board = chess
        $ formation_test_game = game

        click id "worldmap_button"
        pause until screen 's_map_over_battle'
        assert eval (renpy.get_screen('s_battlefield') is not None and renpy.get_screen('s_map_select') is None)
        assert eval (chess is formation_test_board and rook.pilot is kallen and kallen.deployed and lelouch.deployed) # the battle waits
        assert eval (ship_room_of(kallen) is None) # she's still on the board
        assert eval (not hasattr(character.kallen, 'char_on_battlefield')) # no cockpit on the world map's say screen
        assert eval (g.items['undo'] == formation_test_undo) # not l_map_select again: no new day
        assert eval (formations[0]['back'][1][2] == [kallen])
        assert eval (renpy.get_widget('s_map_over_battle', 'world_map_flag') is not None) # the world map's flag...
        assert eval (renpy.get_widget('s_map_over_battle', 'world_map_preparation') is None) # ...but no PREPARATION: its menu would make its own board
        $ TALKS_DONE.clear()
        assert eval (get_affinity(lelouch, kallen) >= TALK_RANKS[0] and not talks_available()) # no TALK either: a talk can change chess (src/talks.rpy)

        # g.progress is STORY_RANDOM_FROM: from the world map itself, the flag would start a new random battle
        click id "world_map_flag"
        pause until eval (renpy.get_screen('s_map_over_battle') is None)
        assert eval ('deployment' in g.state and chess is formation_test_board and game is formation_test_game)
        assert eval (chess.board[chess.TO_POS('b1')] is rook and rook.pilot is kallen and kallen.deployed)
        assert eval (character.kallen.char_on_battlefield is rook) # her cockpit is back

    testcase six_wide_deployment_leaves_out_edges:
        description "On a 6-wide board, LOAD leaves out the formation's edge columns without calling them missing; SAVE leaves them empty"

        $ king, rook, knight = [[robot for robot in ROBOTS if robot.type == t][0] for t in '#+L']
        $ formations[1] = {'back': {0: (robot_uid(rook), '+', [kallen]), 4: (robot_uid(king), '#', [lelouch]), 6: (robot_uid(knight), 'L', [kaworu])}, 'pawns': {7: nunnally}}
        $ story_map_setup('l_map_1_test', '2k3/6/6/6/6/6 w - - 0 1')
        run Jump('l_deployment')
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
        description "A click on a formation, or RENAME, names it; an empty name gives the default back"

        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_deployment')
        pause until screen 's_battlefield'
        click id "formations_button" # FORMATIONS, in the middle of the top
        pause until screen 's_formations'
        click "FORMATION 1" # selects it and opens its name field at once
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
        assert eval (formation_names[0] is None and formation_name(0) == 'Formation 1')

        # a click beside the panel while a name is typed closes the panel at once, and keeps the name
        click "RENAME"
        pause until eval (not renpy.get_screen('s_formations').scope['renaming'].done)
        type "B"
        click id "formations_dismiss" pos (0.1, 0.5) # beside the panel, which is in the middle
        pause until eval (renpy.get_screen('s_formations') is None)
        assert eval (formation_name(0) == 'B')

    testcase load_skips_whats_missing:
        description "A robot that's gone, a pilot who left: skipped, the rest is placed"

        $ king, rook, knight = [[robot for robot in ROBOTS if robot.type == t][0] for t in '#+L']
        $ formations[0] = {'back': {1: (robot_uid(rook), '+', [kallen]), 4: (robot_uid(king), '#', [lelouch]), 6: (999, 'L', [kaworu])}, 'pawns': {2: nunnally}}
        $ TEAM.remove(kallen) # she left
        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_deployment')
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
        $ f_deploy_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_dismiss()
        assert eval (chess.board[chess.TO_POS('c2')].pilot is nunnally)
        $ formation_save(0)
        assert eval (formations[0]['pawns'] == {2: nunnally})
        run Jump('l_formations_close')
        pause until eval (formation_test_closed)

        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_deployment')
        pause until screen 's_battlefield'
        assert eval (formation_put(formations[0]) == [nunnally.name])
        assert eval (chess.board[chess.TO_POS('c2')] is c.EMPTY and not nunnally.deployed)

    testcase formation_screen_pages:
        description "5 formations a page, 4 pages; SAVE goes in the one picked on P3, FORMATION 12, which is 6 wide: it leaves out the board's edge columns, and so does its preview; changing page drops the selection; a click beside the panel closes it"

        $ story_map_setup('l_map_1_test', '3k4/8/8/8/8/8/8/8 w - - 0 1')
        run Jump('l_deployment')
        pause until screen 's_battlefield'
        $ f_deploy_drop_piece(nunnally, chess.TO_POS('c2'))
        $ f_deploy_drop_piece(kaworu, chess.TO_POS('h2')) # an edge column
        $ f_dismiss()

        click id "formations_button" # FORMATIONS, in the middle of the top
        pause until screen 's_formations'
        click "FORMATION 5"
        pause until eval (renpy.get_screen('s_formations').scope['selected'] == 4)
        click id "formations_page_3"
        pause until eval (renpy.get_screen('s_formations').scope['page'] == 2)
        assert eval (renpy.get_screen('s_formations').scope['selected'] is None)
        click "FORMATION 12"
        click "SAVE"
        pause until eval (formations[11] is not None)
        assert eval (formations[11]['pawns'] == {2: nunnally}) # h2 is left out
        assert eval (all(formation is None for formation in formations[:11]))
        assert eval (formation_width(9) == 8 and formation_width(10) == 6)
        assert eval (len(formation_cells(formations[11], formation_width(11))) == 12) # the preview: 2 rows of 6
        assert eval (not formation_cells(None, 6)[6][2]) # its a1 is dark, like the board's

        click id "formations_page_4"
        pause until eval (renpy.get_screen('s_formations').scope['page'] == 3)
        click id "formations_page_1"
        pause until eval (renpy.get_screen('s_formations').scope['page'] == 0)
        click id "formations_dismiss" pos (0.1, 0.5) # beside the panel, which is in the middle
        pause until eval (renpy.get_screen('s_formations') is None)

    testcase old_save_gets_the_new_formations:
        description "A save from when there were 12 formations, all 8 wide: after loading, the 8 new ones are empty, and the 6-wide ones lose their edge columns"

        assert eval (formation_after_load in config.after_load_callbacks)
        $ formations = [None] * 5 + [{'back': {}, 'pawns': {3: kaworu}}] + [None] * 4 + [{'back': {}, 'pawns': {0: kallen, 3: nunnally}}, {'back': {}, 'pawns': {7: kallen}}]
        $ formation_names = [None] * 5 + ['RUSH'] + [None] * 6
        $ formation_after_load()
        assert eval (len(formations) == len(formation_names) == FORMATION_SLOTS == 20)
        assert eval (formations[5]['pawns'] == {3: kaworu} and formation_name(5) == 'RUSH')
        assert eval (formations[10]['pawns'] == {3: nunnally} and formations[11] is None) # 6 wide: their a and h columns are gone
        assert eval (all(formation is None for formation in formations[12:]) and formation_name(19) == 'Formation 20')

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
