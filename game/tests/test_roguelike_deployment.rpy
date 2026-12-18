# Tests for the roguelike deployment screen
#
# Board layout used (6×5):
#
#   ┌────────────────────┐
#   │  . . . K . .   ← rank 5 (enemy)
#   │  . . . . . .   ← rank 4
#   │  . . . . . .   ← rank 3
#   │  . . . . . .   ← rank 2 (pawn rank — white)
#   │  Q Q . . . .   ← rank 1 (innermost — white)
#   └────────────────────┘
#     a b c d e f
#
#   a1 = white queen, NO pilot  (queen_a)
#   b1 = white queen WITH GenericPilot inside  (queen_b / gp)
#   d5 = enemy king
#
#   TEAM = [penny, gp]
#
# Penny has can_drive = {'*': 'q'}  (drive_q skill → queen-type only).
#
# Key behaviours under test (swaps and greyed squares: test_story_deployment.rpy):
#   1. Dropping penny on an empty queen works, then clicking the queen twice undeploys both (penny.deployed → False).
#   2. Dropping penny on an occupied queen ejects the old pilot.

testsuite roguelite:
    setup:
        $ done_flag["oncePerRun"].add('tuto_basic')
        $ done_flag["oncePerRun"].add('tuto_deployment')
        $ done_flag["oncePerRun"].add('tuto_loyalty') # its tutorial card would eat the clicks (src/loyalty.rpy)
        $ g.money = 10
        $ g.items['undo'] = 3
        $ rogue = Roguelike()

    teardown:
        $ g.state = {'cutscene'} # not {'deployment'}: l_start_battle would run its deployment checks in the next suites

    # Run before every testcase in this suite: rebuild a fresh board,
    # reset penny, and jump into l_deployment. Keeps testcases free of
    # duplicated scaffolding and isolates state between tests.
    before testcase:
        $ chess = Chess_control((6, 5))
        $ reset_pilot('penny')  # re-applies drive_q → penny.can_drive = {'*': 'q'}
        $ gp = GenericPilot()
        $ TEAM = [penny, gp]
        $ ROBOTS = []
        # enemy king at d5
        $ chess.drop(Robot_Piece('k', color=1), chess.TO_POS('d5'))
        # white queen at a1 (empty)
        $ queen_a = Robot_Piece('q', color=0)
        $ chess.drop(queen_a, chess.TO_POS('a1'))
        # white queen at b1 with gp inside
        $ queen_b = Robot_Piece('q', color=0)
        $ chess.drop(queen_b, chess.TO_POS('b1'))
        $ queen_b.pilot = gp
        $ gp.deployed = True
        $ queen_b.check_for_pilot()
        $ queen_b.setup_piece()
        $ game = Game('l_map_rogue')
        run Jump('l_deployment.deploy')
        pause until screen 's_battlefield'

    testcase undeploy_penny_by_clicking:
        description "Penny is dropped on an empty queen, then clicking the deployed queen twice undeploys it (penny.deployed → False)"

        # Deploy penny into queen_a by click-click:
        #   1. click penny in reserve — selects her, populates chess.ui['moves']
        #   2. click the target queen — f_chessboard_clicked routes through
        #      f_click_on_move_sq → f_deploy_drop_piece
        click until id "penny"
        click id "penny"
        click until id "piece_a1"
        click id "piece_a1"

        assert eval (penny.deployed) timeout 1.0
        assert eval (penny in queen_a._pilot) timeout 1.0
        assert eval (chess.ui['selected'] == queen_a) timeout 1.0
        # Now undeploy: click the deployed piece, then click the move indicator
        # that sits on the same square. When selected is deployed, the viewport's
        # move indicator (id "move_a1") is shown and f_click_on_move_sq detects
        # the reclick and calls f_undeploy.
        click until id "move_a1"
        click id "move_a1"

        assert eval (not penny.deployed) timeout 1.0
        assert eval (not queen_a.deployed) timeout 1.0


    testcase drop_penny_on_occupied_queen:
        description "Dropping penny on an occupied queen ejects the old pilot"

        # Preconditions: gp is inside queen_b, penny is in reserve
        assert eval (queen_b.pilot == gp) timeout 1.0
        assert eval (gp.deployed) timeout 1.0
        assert eval (not penny.deployed) timeout 1.0

        # Drop penny onto the occupied queen by click-click:
        #   1. click penny — selects her from reserve
        #   2. click piece_b1 — f_deploy_drop_piece ejects gp and installs penny
        click until id "penny"
        click id "penny"
        click until id "piece_b1"
        click id "piece_b1"

        assert eval (penny.deployed) timeout 1.0
        assert eval (queen_b.pilot == penny) timeout 1.0
        # gp was ejected from the queen, so deployed must be False
        assert eval (not gp.deployed) timeout 1.0
