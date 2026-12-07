# Tests for the story-mode deployment phase: no lone pilot (INFANTRY), and the PAWN robots
# of ROBOTS are counted (src/story_battles.rpy).
#
# Board layout used (6×5):
#
#   ┌────────────────────┐
#   │  . . . K . .   ← rank 5 (enemy)
#   │  . . . . . .   ← rank 4
#   │  . . . . . .   ← rank 3
#   │  . . . . . .   ← rank 2 (pawn rank — white)
#   │  . . . . . .   ← rank 1 (innermost — white)
#   └────────────────────┘
#     a b c d e f
#
#   TEAM = [gp] (GenericPilot, can drive '^')
#   ROBOTS = [pawn_1, pawn_2] (story pawns, not on the board)

testsuite story_deployment:
    setup:
        $ done_flag["oncePerRun"].add('tuto_basic')
        $ done_flag["oncePerRun"].add('tuto_deployment')
        $ done_flag["oncePerRun"].add('tuto_loyalty')
        $ rogue = False

    before testcase:
        $ rogue = False
        $ chess = Chess_control((6, 5))
        $ gp = GenericPilot()
        $ TEAM = [gp]
        $ pawn_1 = Robot_Piece('p', color=0)
        $ pawn_2 = Robot_Piece('p', color=0)
        $ ROBOTS = [pawn_1, pawn_2]
        $ chess.drop(Robot_Piece('k', color=1), chess.TO_POS('d5'))
        $ game = Game('l_map_rogue')
        run Jump('l_deployment')
        pause until screen 's_battlefield'

    testcase pilot_cannot_drop_on_empty_back_row:
        description "A pilot can't be dropped alone on an empty back-row square (no infantry)"

        $ f_select(gp)
        $ renpy.restart_interaction()
        assert eval (chess.ui['moves'].get(chess.TO_POS('e1')) is None) timeout 1.0
        assert eval (chess.ui['moves'].get(chess.TO_POS('e2')) is not None) timeout 1.0

        # even if called directly, nothing is deployed
        $ f_deploy_drop_piece(gp, chess.TO_POS('e1'))
        assert eval (chess.board[chess.TO_POS('e1')] is c.EMPTY) timeout 1.0
        assert eval (not gp.deployed) timeout 1.0
        $ f_dismiss()

    testcase pawn_cannot_move_to_back_row:
        description "A deployed pawn can't be moved to the back row"

        $ f_deploy_drop_piece(gp, chess.TO_POS('e2'))
        assert eval (chess.board[chess.TO_POS('e2')] is pawn_1) timeout 1.0
        assert eval (len(story_pawns()) == 1) timeout 1.0

        $ f_select(pawn_1)
        $ renpy.restart_interaction()
        assert eval (chess.ui['moves'].get(chess.TO_POS('e1')) is None) timeout 1.0
        assert eval (chess.ui['moves'].get(chess.TO_POS('d2')) is not None) timeout 1.0
        $ f_dismiss()

    testcase pawn_move_along_pawn_row_keeps_its_robot:
        description "Moving a deployed pawn e2 -> d2 keeps the same PAWN robot (no pawn used up)"

        $ f_deploy_drop_piece(gp, chess.TO_POS('e2'))
        assert eval (len(story_pawns()) == 1) timeout 1.0

        $ f_select(pawn_1)
        $ renpy.restart_interaction()
        pause 0.3
        $ f_click_on_move_sq(get_drags('battle', child=chess.TO_POS('d2')))
        pause 0.3

        assert eval (chess.board[chess.TO_POS('d2')] is pawn_1) timeout 1.0
        assert eval (chess.board[chess.TO_POS('e2')] is c.EMPTY) timeout 1.0
        assert eval (pawn_1.pilot is gp) timeout 1.0
        assert eval (pawn_1.deployed and gp.deployed) timeout 1.0
        assert eval (len(story_pawns()) == 1) timeout 1.0

        # undeploying it gives the pawn back
        $ f_undeploy(pawn_1)
        assert eval (len(story_pawns()) == 2) timeout 1.0
        assert eval (not gp.deployed) timeout 1.0

    # A deployed KNIGHT dragged onto a deployed QUEEN swaps them. The board was right, but the QUEEN
    # was drawn on top of the KNIGHT: its drag (same loop index, same square) kept the drop position.
    testcase drag_swap_draws_both_pieces_on_their_squares:
        description "Drag KNIGHT b1 onto QUEEN a1: they swap on the board AND on screen"

        $ knight = Robot_Piece('n', color=0)
        $ queen = Robot_Piece('q', color=0)
        $ chess.drop(knight, chess.TO_POS('b1'))
        $ chess.drop(queen, chess.TO_POS('a1'))
        $ renpy.restart_interaction()
        pause 0.3

        drag id "piece_b1" to id "piece_a1"
        pause 0.5

        assert eval (chess.board[chess.TO_POS('a1')] is knight and chess.board[chess.TO_POS('b1')] is queen) timeout 1.0
        assert eval (drag_xy(knight) == square_xy('a1')) timeout 1.0
        assert eval (drag_xy(queen) == square_xy('b1')) timeout 1.0

    testcase click_swap_draws_both_pieces_on_their_squares:
        description "Click KNIGHT b1 then QUEEN a1: same result as the drag"

        $ knight = Robot_Piece('n', color=0)
        $ queen = Robot_Piece('q', color=0)
        $ chess.drop(knight, chess.TO_POS('b1'))
        $ chess.drop(queen, chess.TO_POS('a1'))
        $ renpy.restart_interaction()
        pause 0.3

        click id "piece_b1"
        pause 0.3
        click until id "move_a1"
        click id "move_a1" # the move square is drawn over the QUEEN
        pause 0.5

        assert eval (chess.board[chess.TO_POS('a1')] is knight and chess.board[chess.TO_POS('b1')] is queen) timeout 1.0
        assert eval (drag_xy(knight) == square_xy('a1')) timeout 1.0
        assert eval (drag_xy(queen) == square_xy('b1')) timeout 1.0

    # A piloted PAWN dropped on an empty robot of the back row: its pilot gets in (if they can drive it)
    # and the PAWN goes back to the reserve (f_deploy_pawn_pilot_out in src/CHESS/s_deployment.rpy)
    testcase pawn_pilot_cannot_enter_robot_they_cant_drive:
        description "PAWN e2 selected: the empty BISHOP c1 is greyed if its pilot can't drive a BISHOP"

        $ bishop = Robot_Piece('b', color=0)
        $ f_deploy_drop_piece(bishop, chess.TO_POS('c1'))
        $ f_deploy_drop_piece(gp, chess.TO_POS('e2'))
        $ f_select(pawn_1)
        $ renpy.restart_interaction()
        assert eval (chess.TO_POS('c1') in chess.ui['moves'] and chess.ui['moves'][chess.TO_POS('c1')] is None) timeout 1.0
        $ f_dismiss()

    testcase drag_pawn_pilot_into_empty_robot:
        description "Drag PAWN e2 onto the empty BISHOP c1: its pilot drives the BISHOP, the PAWN is back in the reserve"

        $ gp.can_drive = {'^':'p', 'x':'b'}
        $ bishop = Robot_Piece('b', color=0)
        $ f_deploy_drop_piece(bishop, chess.TO_POS('c1'))
        $ f_deploy_drop_piece(gp, chess.TO_POS('e2'))
        $ f_dismiss()
        $ renpy.restart_interaction()
        assert eval (bishop.pilot is None and pawn_1.pilot is gp and len(story_pawns()) == 1) timeout 1.0
        pause 0.3

        click id "piece_e2"
        pause 0.3
        drag id "piece_e2" to id "move_c1"
        pause 0.5

        assert eval (chess.board[chess.TO_POS('e2')] is c.EMPTY) timeout 1.0
        assert eval (chess.board[chess.TO_POS('c1')] is bishop and bishop.pilot is gp) timeout 1.0
        assert eval (bishop.color == chess.player and gp.deployed) timeout 1.0
        assert eval (not pawn_1.deployed and pawn_1.pilot is None and len(story_pawns()) == 2) timeout 1.0

    testcase click_pawn_pilot_into_empty_robot:
        description "Click PAWN e2 then the empty BISHOP c1: same result as the drag"

        $ gp.can_drive = {'^':'p', 'x':'b'}
        $ bishop = Robot_Piece('b', color=0)
        $ f_deploy_drop_piece(bishop, chess.TO_POS('c1'))
        $ f_deploy_drop_piece(gp, chess.TO_POS('e2'))
        $ f_dismiss()
        $ renpy.restart_interaction()
        pause 0.3

        click id "piece_e2"
        pause 0.3
        click until id "move_c1"
        click id "move_c1" # the move square is drawn over the BISHOP
        pause 0.5

        assert eval (chess.board[chess.TO_POS('e2')] is c.EMPTY) timeout 1.0
        assert eval (chess.board[chess.TO_POS('c1')] is bishop and bishop.pilot is gp) timeout 1.0
        assert eval (not pawn_1.deployed and len(story_pawns()) == 2) timeout 1.0

    # A piece is selected: its move squares cover the 2 deployment rows, drawn over the pieces.
    # A press on another piece and a drag selects that piece and drags it (drag_joined in src/CHESS/s_chess_viewport.rpy)
    testcase drag_another_piece_while_one_is_selected:
        description "KNIGHT b1 selected, then drag QUEEN a1 to c1: the QUEEN moves, the KNIGHT stays"

        $ knight = Robot_Piece('n', color=0)
        $ queen = Robot_Piece('q', color=0)
        $ chess.drop(knight, chess.TO_POS('b1'))
        $ chess.drop(queen, chess.TO_POS('a1'))
        $ renpy.restart_interaction()
        pause 0.3

        click id "piece_b1"
        pause until eval (chess.ui['selected'] is knight)
        pause 0.3
        drag id "piece_a1" pos (0.5, 0.5) to id "move_c1" # the center: the square covers the whole piece, the test would press its corner
        pause 0.5

        assert eval (chess.board[chess.TO_POS('c1')] is queen and chess.board[chess.TO_POS('b1')] is knight) timeout 1.0
        assert eval (chess.board[chess.TO_POS('a1')] is c.EMPTY) timeout 1.0
        assert eval (chess.ui['selected'] is queen) timeout 1.0
        assert eval (drag_xy(queen) == square_xy('c1') and drag_xy(knight) == square_xy('b1')) timeout 1.0

    testcase drag_the_selected_piece:
        description "KNIGHT b1 selected, then dragged to c1 from its own square: it moves"

        $ knight = Robot_Piece('n', color=0)
        $ chess.drop(knight, chess.TO_POS('b1'))
        $ renpy.restart_interaction()
        pause 0.3

        click id "piece_b1"
        pause until eval (chess.ui['selected'] is knight)
        pause 0.3
        drag id "piece_b1" pos (0.5, 0.5) to id "move_c1"
        pause 0.5

        assert eval (chess.board[chess.TO_POS('c1')] is knight and chess.board[chess.TO_POS('b1')] is c.EMPTY) timeout 1.0
        assert eval (knight.deployed and drag_xy(knight) == square_xy('c1')) timeout 1.0

    testcase drag_another_piece_back_or_on_a_greyed_square:
        description "PAWN e2 selected: QUEEN a1 dropped back on a1, then on the pawn row (greyed for her): she snaps back to a1"

        $ queen = Robot_Piece('q', color=0)
        $ chess.drop(queen, chess.TO_POS('a1'))
        $ f_deploy_drop_piece(gp, chess.TO_POS('e2'))
        $ f_dismiss()
        $ renpy.restart_interaction()
        pause 0.3

        click id "piece_e2"
        pause until eval (chess.ui['selected'] is pawn_1)
        pause 0.3
        drag id "piece_a1" pos (0.5, 0.5) to id "piece_a1" pos (0.9, 0.9) # still on a1
        pause 0.5
        assert eval (chess.board[chess.TO_POS('a1')] is queen and chess.ui['selected'] is queen) timeout 1.0
        assert eval (drag_xy(queen) == square_xy('a1')) timeout 1.0

        $ f_dismiss() # the QUEEN's squares cover the PAWN: a click on it would be one on her greyed square
        $ renpy.restart_interaction()
        pause 0.3
        click id "piece_e2"
        pause until eval (chess.ui['selected'] is pawn_1)
        pause 0.3
        drag id "piece_a1" pos (0.5, 0.5) to id "move_b2" # a QUEEN can't be on the pawn row
        pause 0.5
        assert eval (chess.board[chess.TO_POS('a1')] is queen and chess.board[chess.TO_POS('b2')] is c.EMPTY) timeout 1.0
        assert eval (chess.board[chess.TO_POS('e2')] is pawn_1 and pawn_1.pilot is gp) timeout 1.0
        assert eval (drag_xy(queen) == square_xy('a1')) timeout 1.0

    testcase drag_another_piece_off_the_board:
        description "KNIGHT b1 selected, QUEEN a1 dragged off the board: she goes back to the reserve, like from an idle board"

        $ knight = Robot_Piece('n', color=0)
        $ queen = Robot_Piece('q', color=0)
        $ f_deploy_drop_piece(knight, chess.TO_POS('b1'))
        $ f_deploy_drop_piece(queen, chess.TO_POS('a1'))
        $ f_dismiss()
        $ renpy.restart_interaction()
        pause 0.3

        click id "piece_b1"
        pause until eval (chess.ui['selected'] is knight)
        pause 0.3
        drag id "piece_a1" pos (0.5, 0.5) to id "piece_a1" pos (-1.5, 0.5) # left of the board
        pause 0.5
        assert eval (chess.board[chess.TO_POS('a1')] is c.EMPTY and not queen.deployed) timeout 1.0
        assert eval (chess.board[chess.TO_POS('b1')] is knight and knight.deployed) timeout 1.0
