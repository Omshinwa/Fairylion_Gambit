testsuite map_0_4_tests:

    testcase map_0_4_jagen_death_and_undo:
        description "Play rook f4xf7+ (sacrifice), enemy takes rook, jagen dies, then undo removes him from DEAD_OR_DESERT"

        $ _preferences.skip_unseen = True # a fresh savedir has no seen dialogue to skip
        run Jump("l_map_0_4")
        skip until screen "s_start_battle" timeout 6.0
        assert "Draw against the enemy"
        click until eval ('battle' in g.state)

        # The intro cutscene moves the rook f1 -> f4 (map_0_4.rpy).
        # Rook f4xf7 checks the KING on e7: every answer takes the rook back
        # (a quiet rook move would let the enemy play a3b3 mate instead)
        click until id "piece_f4"
        click id "piece_f4"
        pause until id "move_f7"
        click id "move_f7"

        # Enemy should capture the rook, killing jagen
        pause until "My Lord... I've fufilled my duty..." timeout 20.0

        # Jagen goes to DEAD_OR_DESERT once his line is dismissed
        click until eval (jagen in DEAD_OR_DESERT) timeout 5.0

        # He dies before the capture is played: wait for it to be in the history
        pause until eval (len(chess.history) == 2 and chess.ui['animation_move'] is None and renpy.get_screen('s_pauseScreen') is not None) timeout 10.0

        # Undo the capture; jagen should be revived (removed from DEAD_OR_DESERT)
        $ chess.undo_item()
        assert eval (jagen not in DEAD_OR_DESERT) timeout 2.0
