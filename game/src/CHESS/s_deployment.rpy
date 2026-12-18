###########################################################
#
#            UX RULES ABOUT THE CLICK AND DRAG
#
#   Usually, we deploy by clicking first in the reserve, then on the board where it goes
#   Clicking on the board, then in reserve -> doesnt deploy the unit
#           EXCEPT: if the piece on board is empty and the unit is a pilot that can pilot it, then deploy it.
#           Clicking with another piece on the board swap them (maybe should just select the 2nd?)
#           Self click again undeploy the unit
#   A piloted PAWN dragged on an empty robot of the back row: its pilot gets in (if they can drive it),
#   the PAWN goes back to the reserve (f_deploy_pawn_pilot_out)

label l_deployment():
    # the objective first, over the board without the deployment's panels
    $ renpy.stop_skipping()
    $ g.state = {'cutscene'}
    show screen s_battlefield(chess)
    call l_objective

    label .deploy: # l_chess_undo_start comes back here: the objective isn't shown again
    $ g.state = {'deployment'}
    $ chess.side = 'move_first'
    $ chess.ui['moves'] = {}

    # a written story map: the player's KING only comes now, in the middle of the back row, not during the dialogue before
    $ new_king = story_king() # src/story_battles.rpy
    if new_king:
        $ chess.drop(new_king, chess.XY_TO_POS[chess.size[0] // 2][0])

    show screen s_battlefield(chess) with dissolve

    if not_done('tuto_deployment'):
        pause
        call l_tutorial('deployment' if rogue else 'story_deployment')
    if game.level != 'l_map_1_1' and not_done('tuto_loyalty'): # see src/loyalty.rpy. Map 1-1 already has the deployment's and HEALTH
        call l_tutorial('loyalty')

    play music "music/deployment.mp3"

    label .loop:
        call screen s_pauseScreen(hard_stop=True)
    jump .loop
    return

label l_start_battle():
    $ autosave('battle')
    $ renpy.stop_skipping()

    if 'deployment' in g.state: # FOR NON PREDEPLOYED
        if not chess.PIECELIST[chess.player]['K']:
            "You need a King to lead your army."
            return
        $ empty_robots = [piece for piece in chess.get_pieces(2) if piece.fen != c.RUBBLE] # RUBBLE has no seat, it's not a robot
        if empty_robots:
            "The [c.FEN_TO_PIECE[empty_robots[0].fen].capitalize()] on [chess.POS_TO_A8(empty_robots[0].pos).upper()] doesn't have any pilot. You won't be able to move it. Double click to store it."
            menu:
                "Start Deployment anyway?"
                "Yes":
                    pass
                "No":
                    return
        $ ship_warning = ship_idle_warning() # an empty ship room and idle pilots (src/ship.rpy)
        if ship_warning:
            menu:
                "[ship_warning]"
                "Yes":
                    pass
                "No":
                    return

    # START BATTLE ANIMATION
    $ f_dismiss()
    scene onlayer characters
    $ chess_camera.reset_dezoom_view(2.0)
    if 'deployment' in g.state: # the objective was shown before the deployment
        $ g.state = {'cutscene'}
        with dissolve
    else:
        $ g.state = {'cutscene'} # allow the zoomin in at the beginning of the screen
        call l_objective
    $ chess.start()
    $ character_rules_battle_start() # see src/character_rules.rpy
    $ done_flag["onceEveryFight"] = Set()

    # _START LABEL HAPPENS AFTER CHESS.START AND THE BATTLE SCREEN
    if renpy.has_label(game.level + '_start'):
        pause 0.5
        call expression game.level + '_start'

    $ engine.copy(chess)
    jump l_gameLoop

# before the deployment, or at the start of a battle that has none
label l_objective():
    show screen s_start_battle(optional=game.optional_objective)
    with dissolve
    pause
    hide screen s_start_battle with Dissolve(.2) # already hidden by a click, not by the auto-forward
    $ remove_blur_master()
    return

screen s_start_battle(optional=None): # optional: the text of an optional mission, see map 1-1
    on "show" action Function(renpy.layer_at_list, [t_blur], layer="master")
    dismiss:
        action Hide(None, Dissolve(.2)),Function(remove_blur_master), Return()
    vbox:
        align 0.5,0.4
        # add 'i_start'
        null height 20
        if game.primary_objective:
            text "Objective:\n\n" + game.primary_objective size 100 style 'style_3d_txt' xalign 0.5 xsize 1000
        elif chess.goal == None:
            text "Objective:\n\n Checkmate the KING" size 100 style 'style_3d_txt' xalign 0.5 xsize 1000
        elif chess.goal == 'kill':
            text "Objective:\n\n Eliminate the enemy." size 100 style 'style_3d_txt' xalign 0.5 xsize 1000
        if optional:
            null height 60
            text "OPTIONAL: " + optional size 70 style 'style_3d_txt' xalign 0.5 xsize 1500

screen s_deployment_overlay():
    use s_inventories()

    # story mode: WORLDMAP and FORMATIONS, the same in the deployment and in the PREPARATION menu of the world map,
    # which adds its own buttons (src/formations.rpy). The roguelite has no world map and no formations.
    if not rogue:
        use s_formation_menu()

    # the deployment only, not the PREPARATION menu: SHIP and START
    if ship_unlocked and not rogue and not formation_editing: # who doesn't fight spends the day in a room of the ship (src/ship.rpy)
        # under the pilot reserve: with 16 pilots (4 rows) the grid ends at y=505, the pilot panel at y=575.
        # Drawn here, after s_inventories, so the robot panel (starts at y=555) doesn't cover it.
        button at t_interactive:
            style_prefix 'sty_btn'
            xcenter 190 + 200 # middle of the pilot grid (s_inventory xpos + 4*100/2)
            ypos 505 + 5
            ysize 65
            padding (40, 0)
            text _("SHIP") size 40
            action Function(f_dismiss), Call('l_ship')

    if not formation_editing:
        button at t_interactive:
            style_prefix 'sty_btn'
            xalign 0.99
            ypos (30 if rogue else 90) # story mode: under WORLDMAP
            text _("START") size 80
            action Call('l_start_battle')

    if renpy.get_mode() == 'pause' or renpy.get_mode() == 'say':
        button: # DISMISS
            xysize 1.0,1.0
            if config.developer:
                text "RETURN" color "#0f0"
            action Return()

screen s_inventories():
    use s_inventory('pilot', *deploy_panels()['pilot'])
    use s_inventory('robot', *deploy_panels()['robot'])

define DEPLOY_MARGIN = 15
define DEPLOY_PER_ROW = 3
define PILOT_PANEL_YSIZE = 625

init python:
    def deploy_panels():
        """(size, offset) of the pilot and robot panels of s_inventories. deploy_blur_rects draws from it too."""
        xsize = DEPLOY_PER_ROW * 100 + DEPLOY_MARGIN * 2
        x = 180 - DEPLOY_MARGIN
        return {
            'pilot': ((xsize, PILOT_PANEL_YSIZE), (x, -5)),
            'robot': ((xsize, 1110 - PILOT_PANEL_YSIZE), (x, PILOT_PANEL_YSIZE - 25)),
            }

    def deploy_blur_rects():
        """
        Where the deployment's bubbles draw their frame, for the blur behind them (bubble_mask, s_battlefield):
        the pilot and robot panels and the SORT BUTTON of s_inventory, inside sty_btn_button's margin.
        """
        m = style.sty_btn_button.left_margin
        panels = deploy_panels()
        rects = [(offset, size) for size, offset in panels.values()]
        pilot_x, pilot_y = panels['pilot'][1]
        rects.append(((pilot_x + DEPLOY_PER_ROW * 100 + 10, pilot_y), (90, 150))) # s_inventory's SORT BUTTON
        return [((x + m, y + m), (w - 2 * m, h - 2 * m)) for (x, y), (w, h) in rects]

screen s_inventory(pilot_or_robot, size=(1.0, 1.0), offset=(0,0)):

    $ v_select = chess.ui['selected'] or chess.ui['inspected']

    if pilot_or_robot == 'pilot':
        $ inventory = ship_deployment_reserve()
    else:
        $ inventory = ROBOTS if rogue else [robot for robot in ROBOTS if robot.type != '^']

    fixed:
        pos offset

        button:
            style_prefix 'sty_btn'
            at t_show_deploy_screen(size)
            xysize size
        
        if pilot_or_robot == 'pilot':
            # SORT BUTTON
            button at t_interactive:
                action Function(Pilot.sort, TEAM)
                style_prefix 'sty_btn'
                xysize(90,150)
                pos (DEPLOY_PER_ROW * 100 + 10, 0)
                padding (0, 0) # sty_btn's 30 would leave the icon 10 px

                $ sort_label = '' if Pilot.sort_method == 'default' else Pilot.sort_method # the default sort shows as '-'
                add "images/misc/sort.svg" align (0.5, 0.5)
                text sort_label style 'style_3d_big_txt_vertical' size 32 align (0.5, 0.5) at t_ship_vertical_text # top to bottom, as the ship's RETURN (src/ship.rpy)
        else:
            fixed: # PAWN counter
                xysize size
                hbox:
                    align (0.5,1.0)
                    yoffset (-60 if rogue else -5)
                    add "white pawn merida" xysize(80,80) yalign 0.0
                    text "=" size 60 style "style_3d_big_txt" ypos 15 xpos -5
                    if rogue: # unlimited pawns
                        text "∞" size 100 style "style_3d_big_txt"
                    else:
                        text str(len(story_pawns())) size 70 style "style_3d_big_txt" ypos 15

    draggroup:
        if pilot_or_robot == 'pilot':
            id 'deploy_draggroup_pilot'
        else:
            id 'deploy_draggroup_robot'

        #
        #           PILOT OR ROBOT
        #        
        $ i = -1
        for element in inventory:
            if not element.deployed:
                $ i += 1
            # what the selected one can't go with: greyed and not draggable (below)
            $ greyed = ((pilot_or_robot == 'pilot' and type(v_select) == Robot_Piece and v_select.fen != 'p' and not pilot_fits_robot(element, v_select.type))
                or (pilot_or_robot == 'robot' and isinstance(v_select, Pilot) and element.fen != 'p' and not pilot_fits_robot(v_select, element.type)))
            drag:
                drag_name element
                xysize (100, 100)
                if element.deployed: # offscreen
                    xpos -250 + offset[0]
                else:
                    xpos i%DEPLOY_PER_ROW*100 + offset[0] + DEPLOY_MARGIN

                if pilot_or_robot == 'pilot':
                    id getattr(element, 'id', element)
                    ypos offset[1] + 100*int(i/DEPLOY_PER_ROW) + DEPLOY_MARGIN
                    if type(v_select) == Robot_Piece:
                        if v_select.fen != 'p':
                            if not pilot_fits_robot(element, v_select.type):
                                draggable False
                                hovered NullAction()
                else:
                    ypos offset[1] + 100*int(i/DEPLOY_PER_ROW) + DEPLOY_MARGIN
                    if isinstance(v_select, Pilot):
                        if element.fen != 'p':
                            if not pilot_fits_robot(v_select, element.type):
                                draggable False
                                hovered NullAction()
                                
                fixed: # sprite. Selected: yellow. Under the mouse (inspected, see hovered below): lit like a button,
                    # unless greyed. A drag gets no hover event for t_interactive, so it's t_interactive_hovered (src/styles.rpy)
                    if chess.ui['selected'] == element:
                        at transform:
                            matrixcolor ColorizeMatrix("#7e0000","#ff0")
                    elif chess.ui['inspected'] == element and not greyed:
                        at t_interactive_hovered

                    if pilot_or_robot == 'pilot': # greyed: can't drive the selected robot. SHIP: in a ship room. see src/PILOT_screen.rpy
                        use s_pilot_icon(element, greyed=(type(v_select) == Robot_Piece and v_select.fen != 'p' and not pilot_fits_robot(element, v_select.type)), ship=(ship_room_of(element) is not None))

                    elif pilot_or_robot == 'robot':

                        if isinstance(v_select, Pilot):
                            if not pilot_fits_robot(v_select, element.type):
                                at t_greyed # the pilots' grey, see src/PILOT_screen.rpy

                        add f"white {c.FEN_TO_PIECE[element.fen]} merida" xysize (1.0, 1.0)

                activated f_chessboard_activated 
                dragged f_deploy_dragged
                dragging f_chessboard_dragging
                clicked f_deploy_clicked
                droppable False
                hovered Function(f_inspect, element)
                unhovered SetDict(chess.ui, 'inspected', None)

        #
        #           MOVING BUTTONS, annoying because i gotta reproduce the chess_camera behavior, also annoying because all drag groups need to be on the same layer
        #
        if chess.ui['selected'] and not v_select.deployed:
            if (pilot_or_robot == 'pilot' and isinstance(v_select, Pilot)) or (pilot_or_robot == 'robot' and isinstance(v_select, Robot_Piece)):
                for pos, move in chess.ui['moves'].items():
                    $ x = chess.POS_TO_SXY(pos)[0]
                    $ y = chess.POS_TO_SXY(pos)[1]
                    $ _zoom = chess_camera.zoom
                    $ _boc = chess_camera.board_offset_center()
                    $ _drag_x = _boc[0] + 960 + (x - SQUARESIZE * chess.size[0] / 2.0) * _zoom
                    $ _drag_y = _boc[1] + 540 + (y - SQUARESIZE * chess.size[1] / 2.0) * _zoom
                    $ _sq_size = SQUARESIZE * _zoom
                    drag:
                        draggable False
                        droppable True
                        style 'empty'
                        drag_name pos
                        xysize(absolute(_sq_size), absolute(_sq_size))
                        pos (absolute(_drag_x), absolute(_drag_y))
                        hovered NullAction()
                        if move is None:
                            droppable False
                            if chess.board[pos] is c.EMPTY:
                                idle_child Transform("skin/square/square default movePiece.webp", matrixcolor=SaturationMatrix(0), zoom=_zoom)
                            else:
                                idle_child Transform("skin/square/square default eatPiece.webp", matrixcolor=SaturationMatrix(0), zoom=_zoom)
                        else:
                            clicked f_click_on_move_sq
                            # prevent player from moving enemy pieces
                            if move[0].color != chess.player:
                                droppable False

                            if chess.board[pos] is c.EMPTY:
                                idle_child Transform("skin/square/square default movePiece.webp", zoom=_zoom)
                            else:
                                idle_child Transform("skin/square/square default eatPiece.webp", zoom=_zoom)
                            selected_idle_child Transform("square default highlight", zoom=_zoom)
                            hover_child Transform("square default highlight", zoom=_zoom)


init python:
    def deployment_after_load():
        """A save from when the deployment was called the preparation: its g.state and its tutorial flag get the new names."""
        if 'preparation' in g.state:
            g.state = (g.state - {'preparation'}) | {'deployment'}
        if 'tuto_preparation' in done_flag['oncePerRun']:
            done_flag['oncePerRun'].add('tuto_deployment')

init 1 python: # after the define of config.after_load_callbacks (src/debug.rpy)
    config.after_load_callbacks.append(deployment_after_load)

init python:
    def f_undeploy_all():
        for sq in chess.POS_TO_XY:
            if chess.POS_TO_XY[sq][1] <= 1 and isinstance(chess.board[sq], Robot_Piece):
                f_undeploy(chess.board[sq])

    def f_undeploy(target:Robot_Piece, pilot_only = False):
        # pilot_only: only remove pilot or remove the whole robot?
        if target is c.EMPTY:
            return False

        for pilot in target.pilots:
            pilot.deployed = False
        target.pilot = None

        target.check_for_pilot()
        target.setup_piece()
        if pilot_only:
            return True

        # remove the whole robot
        if not target.unmovable:
            chess.board[target.pos] = c.EMPTY
            target.deployed = False
            target.pos = None
            target.fen = DEFAULT_ROBOT[target.type]
            chess._remove_piece(target)

        if not renpy.music.is_playing(channel='sound'):
            renpy.play("sound/board/cancel.wav", channel='sound')
        # chess.ui['inspected'] = None
        f_dismiss()
        renpy.restart_interaction()

    def f_deploy_drop_piece(element, pos):
        # D and E loyalty: won't be deployed if they can die (see src/loyalty.rpy)
        if isinstance(element, Pilot) and not element.deployed and not loyalty_can_deploy(element):
            loyalty_refuse_notify(element)
            return
        # story mode: no PAWN robot left for the pawn row (src/story_battles.rpy)
        if isinstance(element, Pilot) and chess.POS_TO_XY[pos][1] == 1 and not story_pawn_free(pos):
            renpy.notify(_("No PAWN left. More CHESSMEN can be bought from the United Nations."))
            return
        # no lone pilot (INFANTRY) in the deployment phase: on the back row, a pilot needs a robot
        if isinstance(element, Pilot) and chess.POS_TO_XY[pos][1] == 0 and type(chess.board[pos]) != Robot_Piece:
            return
        if not renpy.music.is_playing(channel='sound'):
            renpy.play("sound/board/tank.wav", channel='sound')
        element.deployed = True
        target = chess.board[pos]
        if isinstance(element, Pilot):
            if not formation_editing: # not in the PREPARATION menu, which only makes a formation (src/formations.rpy)
                ship_leave_to_fight(element) # a pilot in a ship room leaves it to fight (src/ship.rpy)
            # PILOT
            if chess.POS_TO_XY[pos][1] == 1: # pawn line, must be a pawn PILOT
                f_undeploy(target)
                if rogue: # unlimited pawns
                    new_piece = Robot_Piece('p', pilot=element, color=chess.player, pos=pos)
                else: # story mode: one of the player's PAWN robots (src/story_battles.rpy)
                    new_piece = story_pawns()[0]
                    new_piece.pilot = element
                    new_piece.color = chess.player
                    new_piece.deployed = True
                chess.drop(new_piece, pos)
            elif target.type == '*' and target.pilots and target.has_pilot_room() and element not in target.pilots:
                # a Queen with a free seat: sit next to the first pilot, to co-drive it (src/queen_co_drive.rpy)
                seats = list(target._pilot)
                seats[seats.index(None)] = element
                target.pilot = seats
            else:
                if target.pilots:
                    f_undeploy(target, True)
                target.pilot = element

        elif type(element) == Robot_Piece:
            # ROBOT. A pawn moved along the pawn row keeps its own robot, so no PAWN is used up
            if type(target) == Robot_Piece: # is there already a robot here?
                f_undeploy(target)

            chess.drop(element, pos)

        target = chess.board[pos]
        target.check_for_pilot()
        target.setup_piece()
        chess.ui['selected'] = None
        f_select(target)

    def f_deploy_pawn_pilot_out(pawn, pos):
        """A piloted PAWN dropped on an empty robot of the back row (chess.deploy_pawn_pilot_out in src/CHESS/CHESS_ui.rpy):
        the pilot gets in the robot, like when the pilot is picked in the reserve, and the PAWN goes back to the reserve."""
        pilot = pawn.pilot
        f_undeploy(pawn) # the PAWN and its pilot back in the reserve
        f_deploy_drop_piece(pilot, pos)
        renpy.play("sound/board/tank.wav", channel='sound') # over the cancel sound of f_undeploy

    def f_deploy_click_sq(pos):
        # is it the same piece we just selected? then remove it
        if chess.POS_TO_XY[pos][1] <= 1 and chess.ui['selected'] == pos:
            f_undeploy(chess.board[pos])
            chess.ui['selected'] = None
            chess.state = 'idle'
            return

        chess.state = 'selecting'
        # we dont have anything selected
        if chess.ui['selected'] == None or type(chess.ui['selected']) == int:
            renpy.play("sound/board/select.wav")
            chess.ui['selected'] = pos

    def f_deploy_click_sq_swap(pos1, pos2):
        print("SWAP")
        chess.ui['selected'] = None
        chess.state = 'idle'
        target1 = chess.board[pos1]
        target2 = chess.board[pos2]
        renpy.play('sound/misc/flip.ogg', channel='sound')
        chess.board[pos2] = target1
        chess.board[pos1] = target2
        if type(chess.board[pos1]) == Robot_Piece:
            chess.board[pos1].pos = pos1
        if type(chess.board[pos2]) == Robot_Piece:
            chess.board[pos2].pos = pos2
        f_select(chess.board[pos2])
        return
        
    def f_deploy_dragged(drags, drop):
        drags[0].child.xysize = (1.0,1.0)
        drag = drags[0]
        piece = drags[0].drag_name
        if drop is None:
            drag.snap(int(drag.start_x), int(drag.start_y), delay=0.1, warper=None)
        elif chess.ui['moves'][drop.drag_name] is None: # normal snap back
            drag.snap(int(drag.start_x), int(drag.start_y), delay=0.1, warper=None)
        else: # valid move
            f_deploy_drop_piece(piece, chess.ui['moves'][drop.drag_name][0].to)
            renpy.restart_interaction()
            drag.snap(int(drag.start_x), int(drag.start_y), delay=0, warper=None)

    def f_deploy_clicked(drag):
        print(f"f_deploy_clicked is draggable? {drag.drag_name} {drag.draggable}")
        ## if we have selected a piece on board, then we click on a pilot in reserve, put the pilot in
        selected = chess.ui['selected']
        piece = drag.drag_name
        if selected and selected.deployed:
            if isinstance(piece, Pilot) and not selected.pilots and chess.deploy_can_drop_here(piece, selected.pos):
                IF_ACTIVATED = True
                f_deploy_drop_piece(piece, selected.pos)
                renpy.restart_interaction()
            else:
                f_select(drag.drag_name)
                renpy.restart_interaction()
        else:
            f_select(drag.drag_name)
            renpy.restart_interaction()

transform t_show_deploy_screen(size):
    on show:
        xysize (0,0)
        linear 0.25 xysize (size)
    on hide:
        linear 0.25 xysize (0,0)