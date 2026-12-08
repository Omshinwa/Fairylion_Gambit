# # boilerplate:
# # skip until screen "s_start_battle" # clicks until the show start battle
# # click until eval ('battle' in g.state) # starts the battle
# # now it's waiting for command inputs

testsuite battle_maps:

    testcase map_1_0:
        description "Move g3 to f3 and wait for enemy reply"

        $ _preferences.skip_unseen = True # a fresh savedir has no seen dialogue to skip
        run Jump("l_map_1_0")
        skip until screen "s_start_battle"
        click until eval ('battle' in g.state)
        # check if the button piece_f3 exists
        assert eval (renpy.get_widget("s_battlefield", "piece_f3") is not None)
        click until id "piece_f3"
        click id "piece_f3"
        pause until id "move_f4"
        click id "move_f4"
        pause until eval (not chess.wait_for_enemy) timeout 10.0

    testcase map_1_0_bis:
        description "Move d4 infantry: click/unclick, then e4 > e5 > d5 to enter rook (win)"

        $ _preferences.skip_unseen = True # a fresh savedir has no seen dialogue to skip
        run Jump("l_map_1_0_bis")
        skip until screen "s_start_battle"
        click until eval ('battle' in g.state)
        # click d4 to select, then click again to deselect
        click until id "piece_d4"
        click id "piece_d4"
        # move to e4
        pause until id "move_e4"
        click id "move_e4"
        pause until eval (not chess.wait_for_enemy) timeout 10.0
        # move to e5
        click until id "piece_e4"
        click id "piece_e4"
        pause until id "move_e5"
        click id "move_e5"
        pause until eval (not chess.wait_for_enemy) timeout 10.0
        # move to d5, entering the rook (win)
        click until id "piece_e5"
        click id "piece_e5"
        pause until id "move_d5"
        click id "move_d5"

    testcase map_1_0_drag:
        description "Drag g3 to f4 instead of clicking: same move, and the piece is drawn on f4"

        $ _preferences.skip_unseen = True # a fresh savedir has no seen dialogue to skip
        run Jump("l_map_1_0")
        skip until screen "s_start_battle"
        click until eval ('battle' in g.state)
        $ mover = chess.board[chess.TO_POS('f3')]
        click until id "piece_f3"
        click id "piece_f3"
        pause until id "move_f4"
        drag id "piece_f3" to id "move_f4"
        # the moving piece has no drag while its move is animated
        pause until eval (not chess.wait_for_enemy and not chess.ui['animation_move']) timeout 10.0

        assert eval (chess.board[chess.TO_POS('f4')] is mover) timeout 1.0
        assert eval (drag_xy(mover) == square_xy('f4')) timeout 1.0
