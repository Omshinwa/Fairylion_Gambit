# Tests for the ship rooms in the story-mode deployment (src/ship.rpy, src/CHESS/s_deployment.rpy):
# the pilots in a room are in the reserve (SHIP on their icon, last in the default sort), deploying one takes them out
# of their room, and starting a battle with an empty room while some pilots are idle asks first.
#
#   TEAM = [lelouch, kallen, kaworu, nunnally], kallen in the GYM (training), the GRAVITY ROOM empty.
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
        assert eval (ship_idle_warning() == "LOUNGE and HEALING TANK are empty and {} is idle, start anyway?".format(kallen.name))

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

    testcase rooms_fill_the_decks:
        description "Every room has its place, built or not, and they fill both decks; an extended room grows, its neighbors shrink"

        $ TECH = 100
        $ SHIP_ROOMS = {}
        assert eval ([kind for kind, xy, size in ship_room_places()] == SHIP_DECK_ROOMS) # not built yet: they have their place too (the radar is under the antenna)
        $ ship_test_places = {kind: (xy, size) for kind, xy, size in ship_room_places()}
        $ ship_test_deck_right = [x + width for x, y, width, height in SHIP_DECKS]
        # the first three on the upper deck, the other two on the lower one: each deck full, from edge to edge
        assert eval (ship_test_places['training'][0] == SHIP_DECKS[0][:2] and ship_test_places['healing'][0] == SHIP_DECKS[1][:2])
        assert eval (ship_test_places['gravity'][0][0] + ship_test_places['gravity'][1][0] == ship_test_deck_right[0])
        assert eval (ship_test_places['classroom'][0][0] + ship_test_places['classroom'][1][0] == ship_test_deck_right[1])
        assert eval (ship_test_places['rest'][0][1] == SHIP_DECKS[0][1] and ship_test_places['classroom'][0][1] == SHIP_DECKS[1][1])
        assert eval (abs(ship_test_places['classroom'][1][0] - 2 * ship_test_places['healing'][1][0]) <= 2 * SHIP_ROOM_GAP) # 2 seats once built: twice as wide

        $ ship_build('rest') # built at once, no research first
        $ ship_build('training')
        assert eval (TECH == 100 - 2 * SHIP_BUILD_COST)
        assert eval ({kind: (xy, size) for kind, xy, size in ship_room_places()} == ship_test_places) # built: same place
        $ ship_assign(kaworu, SHIP_ROOMS['rest'])
        $ ship_build('rest') # extended: wider, its neighbors narrower, the deck still full
        assert eval (SHIP_ROOMS['rest'].size == 2)
        assert eval (SHIP_ROOMS['rest'].pilots == [kaworu] and SHIP_ROOMS['rest'].has_room()) # still open, kaworu stays
        $ ship_test_extended = {kind: (xy, size) for kind, xy, size in ship_room_places()}
        assert eval (ship_test_extended['rest'][1][0] > ship_test_places['rest'][1][0])
        assert eval (ship_test_extended['training'][1][0] < ship_test_places['training'][1][0] and ship_test_extended['gravity'][1][0] < ship_test_places['gravity'][1][0])
        assert eval (ship_test_extended['gravity'][0][0] + ship_test_extended['gravity'][1][0] == ship_test_deck_right[0])
        assert eval (ship_test_extended['healing'] == ship_test_places['healing']) # the other deck doesn't move
        # its two seats, one in each half
        $ ship_test_xy, ship_test_size = ship_test_extended['rest']
        assert eval (ship_seat_pos(ship_test_xy, 0, SHIP_ROOMS['rest'], ship_test_size)[0] < ship_test_xy[0] + ship_test_size[0] // 2 < ship_seat_pos(ship_test_xy, 1, SHIP_ROOMS['rest'], ship_test_size)[0])
        assert eval (ship_next_purchase('rest') is None and ship_next_purchase('training') == 'extend' and ship_next_purchase('gravity') == 'build')
        assert eval (not ship_can_build('rest')) # at its max size
        $ TECH = ship_build_cost('healing') - 1
        assert eval (not ship_can_build('healing'))

        # the rest space is as tall as its rows of pilots: one row at least
        assert eval (ship_rest_rect(0)[3] == ship_rest_rect(SHIP_REST_PER_ROW)[3] < ship_rest_rect(SHIP_REST_PER_ROW + 1)[3])
        assert eval (ship_rest_rect(SHIP_REST_PER_ROW + 1)[1] + ship_rest_rect(SHIP_REST_PER_ROW + 1)[3] == SHIP_REST_BOTTOM)
        $ f_dismiss()

    testcase plus_asks_first:
        description "Every + asks first, like learning a skill: not enough TECH says so, No keeps the room as it was, Yes pays and extends it"

        $ SHIP_ROOMS['gravity'].size = 2 # at its max: no "+"
        $ TECH = 3
        run Call('l_ship') # the deployment's SHIP button
        pause until screen 's_ship'
        click "Build the HEALING TANK" # 6 TECH
        pause until screen 'say'
        pause 0.5 # a click right away is too early for the line
        assert eval (not renpy.get_screen('choice') and ship_room_name == 'HEALING TANK' and TECH < ship_cost) # "Not enough TECH", no question
        click
        pause until eval (not renpy.get_screen('say'))
        pause 0.5
        assert eval ('healing' not in SHIP_ROOMS and TECH == 3)
        click "Extend the GYM"
        pause until screen 'choice'
        pause 0.5
        click pos (602, 827) # the HEALING TANK's "+", under the question: nothing happens
        pause 0.5
        assert eval (renpy.get_screen('choice') and renpy.get_screen('s_ship_behind') and 'healing' not in SHIP_ROOMS)
        click "No"
        pause until eval (not renpy.get_screen('choice'))
        pause 0.5
        assert eval (SHIP_ROOMS['training'].size == 1 and TECH == 3)
        click "Extend the GYM"
        pause until screen 'choice'
        click "Yes"
        pause until eval (not renpy.get_screen('choice'))
        pause 0.5
        assert eval (SHIP_ROOMS['training'].size == 2 and TECH == 3 - SHIP_BUILD_COST)
        assert eval (SHIP_ROOMS['training'].pilots == [kallen]) # she stays in it
        click "RETURN"
        pause until eval (not renpy.get_screen('s_ship'))
        $ f_dismiss()

    testcase radar_has_no_seat:
        description "The radar is built under the antenna, not on a deck: no seat, no +, and the radar on top lights up"

        $ TECH = 100
        assert eval (not ship_radar_on())
        $ ship_build('radar')
        assert eval (TECH == 100 - ship_build_cost('radar') and ship_radar_on())
        assert eval (SHIP_ROOMS['radar'].size == 0 and not SHIP_ROOMS['radar'].has_room() and ship_next_purchase('radar') is None)
        assert eval (not ship_can_move(lelouch, SHIP_ROOMS['radar'])) # nobody sits there
        assert eval ('radar' not in [kind for kind, xy, size in ship_room_places()])
        assert eval (ship_idle_warning() is not None and 'RADAR' not in ship_idle_warning()) # never an empty room
        $ f_dismiss()

    testcase hangar_holds_the_robots:
        description "The hangar holds 6 robots, 12 once upgraded, then no limit; the United Nations sell none while it's full"

        $ ship_hangar_level = 0
        $ TECH = 100
        $ g.money = 100
        assert eval (len(ROBOTS) == 2 and ship_hangar_capacity() == 6 and not ship_hangar_full())
        $ [un_buy_robot('p') for i in range(10)] # only 4 fit
        assert eval (len(ROBOTS) == 6 and ship_hangar_full() and g.money == 100 - 4 * UN_ROBOT_PRICE['p'])

        # the "+" in the hangar: it asks first too
        run Call('l_ship') # the deployment's SHIP button
        pause until screen 's_ship'
        click "Upgrade the HANGAR"
        pause until screen 'choice'
        click "Yes"
        pause until eval (ship_hangar_level == 1)
        pause 0.5
        assert eval (ship_hangar_capacity() == 12 and not ship_hangar_full() and TECH == 100 - SHIP_HANGAR_UPGRADE_COST[0])
        click "Upgrade the HANGAR"
        pause until screen 'choice'
        click "Yes"
        pause until eval (ship_hangar_level == 2)
        pause 0.5
        assert eval (ship_hangar_capacity() is None and ship_hangar_upgrade_cost() is None and TECH == 100 - sum(SHIP_HANGAR_UPGRADE_COST))
        click "RETURN"
        pause until eval (not renpy.get_screen('s_ship'))

        $ ship_upgrade_hangar() # nothing left to upgrade
        assert eval (TECH == 100 - sum(SHIP_HANGAR_UPGRADE_COST))
        $ [un_buy_robot('p') for i in range(10)]
        assert eval (len(ROBOTS) == 16 and not ship_hangar_full())
        $ ship_hangar_level = 0
        $ f_dismiss()
