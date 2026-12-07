# Tests for the ship rooms in the story-mode deployment (src/ship.rpy, src/CHESS/s_deployment.rpy):
# the pilots in a room are in the reserve (SHIP on their icon, last in the default sort), deploying one takes them out
# of their room, and starting a battle with an empty room while some pilots are idle asks first.
#
#   TEAM = [lelouch, kallen, kaworu, nunnally], kallen in the TRAINING ROOM, the GRAVITY ROOM empty.
#   ROBOTS = a KING and a ROOK, not on the board. The enemy KING on d5.

testsuite ship_deployment:
    setup:
        $ done_flag["oncePerRun"].add('tuto_basic')
        $ done_flag["oncePerRun"].add('tuto_deployment')
        $ done_flag["oncePerRun"].add('tuto_loyalty') # its tutorial card would eat the clicks (src/loyalty.rpy)

    before testcase:
        $ rogue = False
        $ ship_unlocked = True
        $ chess = Chess_control((6, 5))
        $ TEAM = [lelouch, kallen, kaworu, nunnally]
        $ [setattr(pilot, 'health', pilot.max_health) for pilot in TEAM]
        $ [setattr(pilot, 'deployed', False) for pilot in TEAM]
        $ SHIP_ROOMS = {'training': ShipRoom('training'), 'gravity': ShipRoom('gravity')}
        $ ship_assign(kallen, SHIP_ROOMS['training'])
        $ king = Robot_Piece('k', color=0)
        $ rook = Robot_Piece('r', color=0)
        $ ROBOTS = [king, rook]
        $ Pilot.sort(TEAM, 'default')
        $ chess.drop(Robot_Piece('k', color=1), chess.TO_POS('d5'))
        $ game = Game('l_map_rogue')
        run Jump('l_deployment')
        pause until screen 's_battlefield'

    testcase room_pilots_last_in_default_sort:
        description "The reserve shows every pilot; in the default sort, the ones in a room come last"

        assert eval (TEAM[-1] is not kallen) # or the test proves nothing
        assert eval (ship_deployment_reserve() == [pilot for pilot in TEAM if pilot is not kallen] + [kallen])
        $ Pilot.sort(TEAM, 'HP') # the other sorts keep TEAM's order, room or not
        assert eval (ship_deployment_reserve() == TEAM)
        $ Pilot.sort(TEAM, 'default')

    testcase deploying_takes_pilot_out_of_room:
        description "Dropping a pilot of a ship room on the board takes them out of the room"

        $ f_deploy_drop_piece(rook, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(kallen, chess.TO_POS('b1'))
        assert eval (rook.pilot is kallen and kallen.deployed)
        assert eval (ship_room_of(kallen) is None)
        assert eval (SHIP_ROOMS['training'].pilots == [])
        $ f_dismiss()

    testcase warning_lists_empty_rooms_and_idle_pilots:
        description "An empty room and idle pilots: the question names them"

        $ f_deploy_drop_piece(king, chess.TO_POS('a1'))
        $ f_deploy_drop_piece(lelouch, chess.TO_POS('a1'))
        assert eval (bool(chess.PIECELIST[chess.player]['K']))
        assert eval (ship_idle_warning() == "GRAVITY ROOM is empty and {} and {} are idle, start anyway?".format(nunnally.name, kaworu.name)) # TEAM's order

        # one idle pilot, two empty rooms
        $ ship_assign(kaworu, SHIP_ROOMS['gravity'])
        $ ship_unassign(kallen)
        $ ship_assign(nunnally, SHIP_ROOMS['training'])
        $ SHIP_ROOMS['rest'] = ShipRoom('rest')
        $ SHIP_ROOMS['healing'] = ShipRoom('healing')
        assert eval (ship_idle_warning() == "RESTING ROOM and HEALING TANK are empty and {} is idle, start anyway?".format(kallen.name))

        # a room closed for the day (extended) isn't empty, it can't take anyone
        $ SHIP_ROOMS['healing'].extended_today = True
        assert eval (ship_idle_warning() == "RESTING ROOM is empty and {} is idle, start anyway?".format(kallen.name))

        # nobody idle: no question
        $ ship_assign(kallen, SHIP_ROOMS['rest'])
        assert eval (ship_idle_warning() is None)
        $ f_dismiss()

    testcase warning_no_cancels_the_start:
        description "START with an empty room and idle pilots asks; No stays in the deployment"

        $ f_deploy_drop_piece(king, chess.TO_POS('a1'))
        $ f_deploy_drop_piece(lelouch, chess.TO_POS('a1'))
        $ f_dismiss()
        run Call('l_start_battle')
        pause until screen 'choice'
        click "No"
        pause until screen 's_battlefield'
        assert eval ('deployment' in g.state)
        assert eval (not renpy.get_screen('choice'))
