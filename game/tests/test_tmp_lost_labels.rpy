testsuite tmp_lost_labels:

    testcase map_0_3_lost:
        $ _preferences.skip_unseen = True
        run Jump("l_map_0_3")
        skip until screen "s_start_battle"
        click until screen "s_tutorialPause" timeout 20.0
        assert eval (renpy.get_screen('s_tutorialPause').scope['which'] == 'story_promotion')
        assert eval (renpy.has_image('tutorial story_promotion'))
        pause 1.0
        $ renpy.screenshot("/private/tmp/claude-501/s/550559894175/scratchpad/ingame_card.png")
        click until eval ('battle' in g.state) timeout 20.0
        $ g.items['undo'] = 0
        $ game.lose_con = "True"
        click until id "piece_a2" timeout 20.0
        click id "piece_a2"
        pause until id "move_a3"
        click id "move_a3"
        click until "So trade your pieces" timeout 60.0
        assert eval (game.is_over == 'loss')
        click until "failed to load the checkpoint" timeout 20.0

    testcase map_0_4_lost:
        $ _preferences.skip_unseen = True
        run Jump("l_map_0_4")
        skip until screen "s_start_battle"
        click until eval ('battle' in g.state) timeout 20.0
        $ g.items['undo'] = 0
        $ game.lose_con = "True"
        pause 1.0
        $ print("DBG pieces", [(chess.POS_TO_A8(p.pos), p.fen, p.color) for p in chess.get_pieces()], "side", chess.side, "player", chess.player, "state", g.state, "mode", renpy.get_mode(), "f1 widget", renpy.get_widget("s_battlefield", "piece_f1"), "wait", chess.wait_for_enemy)
        $ renpy.screenshot("/private/tmp/claude-501/s/550559894175/scratchpad/ingame_04.png")
        click until id "piece_f1" timeout 20.0
        click id "piece_f1"
        pause until id "move_d2"
        click id "move_d2"
        click until "We will force them!" timeout 60.0
        assert eval (game.is_over == 'loss')
        assert eval (jagen not in DEAD_OR_DESERT)
        click until "failed to load the checkpoint" timeout 20.0
