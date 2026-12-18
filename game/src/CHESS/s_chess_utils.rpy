
#  █████ ██████   ██████   █████████    
# ░░███ ░░██████ ██████   ███░░░░░███   
#  ░███  ░███░█████░███  ███     ░░░    
#  ░███  ░███░░███ ░███ ░███            
#  ░███  ░███ ░░░  ░███ ░███    █████   
#  ░███  ░███      ░███ ░░███  ░░███    
#  █████ █████     █████ ░░█████████  ██
# ░░░░░ ░░░░░     ░░░░░   ░░░░░░░░░  ░░ 

image i_arrow drawing = Frame("arrow line drawing",left=80,right=125,bottom=128)
image i_arrow drawn = Frame("arrow line drawn",left=80,right=125,bottom=128)

#  ███████████ ███████████     █████████   ██████   █████  █████████    
# ░█░░░███░░░█░░███░░░░░███   ███░░░░░███ ░░██████ ░░███  ███░░░░░███   
# ░   ░███  ░  ░███    ░███  ░███    ░███  ░███░███ ░███ ░███    ░░░    
#     ░███     ░██████████   ░███████████  ░███░░███░███ ░░█████████    
#     ░███     ░███░░░░░███  ░███░░░░░███  ░███ ░░██████  ░░░░░░░░███   
#     ░███     ░███    ░███  ░███    ░███  ░███  ░░█████  ███    ░███   
#     █████    █████   █████ █████   █████ █████  ░░█████░░█████████  ██
#    ░░░░░    ░░░░░   ░░░░░ ░░░░░   ░░░░░ ░░░░░    ░░░░░  ░░░░░░░░░  ░░ 

transform t_blend_top:
    blend "max"
    matrixcolor ColorizeMatrix(COLOR_HIGHLIGHT(2),COLOR_HIGHLIGHT(2))
    # blur 10

transform t_blend_bottom:
    blend 'multiply'
    matrixcolor ColorizeMatrix(COLOR_HIGHLIGHT(1),COLOR_HIGHLIGHT(1))
    # blur 10

transform t_text_scroll(up=1):
    block:
        ypos -2000 + 1000*up
        linear 2 ypos -2000
        pause 1
        linear 2 ypos -2000 + 1000*up*-1
        pause 1
        repeat

transform t_eval_anim(old_score):
    on show:
        ysize 0.5 - old_score/2500 
        linear abs(old_score-chess.get_advantage())/2000 ysize 0.5 - chess.get_advantage()/2500

#  ███████████ █████  █████ ██████   █████   █████████    
# ░░███░░░░░░█░░███  ░░███ ░░██████ ░░███   ███░░░░░███   
#  ░███   █ ░  ░███   ░███  ░███░███ ░███  ███     ░░░    
#  ░███████    ░███   ░███  ░███░░███░███ ░███            
#  ░███░░░█    ░███   ░███  ░███ ░░██████ ░███            
#  ░███  ░     ░███   ░███  ░███  ░░█████ ░░███     ███   
#  █████       ░░████████   █████  ░░█████ ░░█████████  ██
# ░░░░░         ░░░░░░░░   ░░░░░    ░░░░░   ░░░░░░░░░  ░░ 


default IF_ACTIVATED = False

init python:
    def f_set_arrow(pos):
        if chess.ui["drawing"] and pos is not None:
            if (chess.ui["drawing"], pos) in chess.ui["arrows"]:
                chess.ui["arrows"].remove((chess.ui["drawing"], pos))
            else:
                chess.ui["arrows"].add((chess.ui["drawing"], pos))
        chess.ui["drawing"] = None
        if chess.state == 'selecting':
            f_dismiss(skip_sound=True)
        chess.state = "idle"
        return

    def draw_arrow(pos):
        if pos == None:
            return
        if chess.state == 'selecting':
            f_dismiss(skip_sound=True)
        chess.ui['selected'] = None
        chess.ui["drawing"] = pos
        chess.state = "drawing"
        return

    def f_inspect(piece):
        if chess.ui['selected'] != piece and chess.ui['inspected'] != piece:
            renpy.play("sound/board/cursor.wav", 'sound')
            chess.ui['inspected'] = piece
            if isinstance(piece, Robot_Piece) and 'deployment' in g.state and piece.deployed and chess.state == 'idle':
                chess.ui["moves"] = piece.get_range()
        return

    def f_uninspect():
        chess.ui['inspected'] = None
        if 'deployment' in g.state and chess.state == 'idle':
            chess.clean_moves()
        return

    def f_select(piece):
        if not isinstance(piece, Simple_Piece) and not isinstance(piece, Pilot):
            return
        if chess.state == 'selecting' and piece == chess.ui['selected']:
            return
        if chess.ui['animation_move']:
            return
            # engine.copy(chess)
        if chess.ui['selected']!=piece: # not renpy.music.is_playing('sound') and 
            renpy.play("sound/board/select.wav", 'audio')
        chess.state = "selecting"
        
        # click on the piece: inspect the piece and show the range
        chess.clean_moves()
        chess.ui['selected'] = piece

        if 'battle' in g.state:
            squares = piece.get_range()
        
            if piece.color != 2:
                for i in squares:
                    if chess.is_move_legal_ui(squares[i][0]):
                        chess.undo()
                        chess.ui["moves"][i] = squares[i]
                    else:
                        chess.ui["moves"][i] = None
            
            elif piece.color == 2:
                for i in squares:
                    chess.ui["moves"][i] = None
                    
        elif 'deployment' in g.state:
            
            # select a piece on your side
            if isinstance(piece, Robot_Piece) and piece.deployed and chess.POS_TO_XY_POV(piece.pos)[1] >= 2:
                return
            if isinstance(piece, Pilot) and not piece.deployed and not loyalty_can_deploy(piece):
                loyalty_refuse_notify(piece)
            for x in range(chess.size[0]):
                for y in range(chess.size[1]):
                    pos = chess.XY_TO_POS[x][y]

                    if chess.POS_TO_XY_POV(pos)[1] < 2:
                        if chess.deploy_can_drop_here(piece, pos):
                            chess.ui["moves"][pos] = [Move(piece, fr=chess.XY_TO_POS[0][0], to=pos, color=chess.player)]
                        else:
                            chess.ui["moves"][pos] = None
        return
    
    def f_dismiss(skip_sound = False):
        if chess.state == 'selecting' and 'cutscene' not in g.state and not skip_sound:
            # if not renpy.music.is_playing(channel='sound'):
            renpy.play("sound/board/cancel.wav", channel='audio')
        chess.state = "idle"
        chess.ui['animation_move'] = None
        chess.ui['inspected'] = None
        chess.ui['selected'] = None
        chess.clean_arrows()
        chess.clean_moves()

#  ██████████                                    █████                             
# ░░███░░░░███                                  ░░███                              
#  ░███   ░░███ ████████   ██████    ███████  ███████  ████████   ██████  ████████ 
#  ░███    ░███░░███░░███ ░░░░░███  ███░░███ ███░░███ ░░███░░███ ███░░███░░███░░███
#  ░███    ░███ ░███ ░░░   ███████ ░███ ░███░███ ░███  ░███ ░░░ ░███ ░███ ░███ ░███
#  ░███    ███  ░███      ███░░███ ░███ ░███░███ ░███  ░███     ░███ ░███ ░███ ░███
#  ██████████   █████    ░░████████░░███████░░████████ █████    ░░██████  ░███████ 
# ░░░░░░░░░░   ░░░░░      ░░░░░░░░  ░░░░░███ ░░░░░░░░ ░░░░░      ░░░░░░   ░███░░░  
#                                   ███ ░███                              ░███     
#                                  ░░██████                               █████    
#                                   ░░░░░░                               ░░░░░     
    def f_click_on_move_sq(drag):
        if 'battle' in g.state:
            renpy.call('l_player_move', chess.ui['moves'][drag.drag_name])
        elif 'deployment' in g.state:
            if chess.state == 'selecting':
                if chess.ui['selected'].deployed:
                    # if we reclick on the same piece, it undeploys it
                    if drag.drag_name == chess.ui['selected'].pos:
                        f_undeploy(chess.ui['selected'])
                        return
                drags = [ get_drags(child=chess.ui['selected']) ]
                f_chessboard_dragged(drags, drag)

    def f_chessboard_activated(drags):
        global IF_ACTIVATED
        IF_ACTIVATED = False
        if 'battle' in g.state:
            if chess.state == 'selecting' and drags[0].drag_name == chess.ui['selected']:
                IF_ACTIVATED = True
            f_select(drags[0].drag_name)
            renpy.restart_interaction()
        elif 'deployment' in g.state:
            if chess.state == 'idle':
                f_select(drags[0].drag_name)
                IF_ACTIVATED = True
                renpy.restart_interaction()
            elif chess.state == 'selecting':
                if not drags[0].draggable:
                    dismiss()

    def f_chessboard_dragging(drags):
        drags[0].grab_x = SQUARESIZE/2
        drags[0].grab_y = SQUARESIZE/2
        drags[0].child.xysize = (1.2,1.2)
        if 'deployment' in g.state:
            global IF_ACTIVATED
            if not IF_ACTIVATED:
                f_select(drags[0].drag_name)
                renpy.restart_interaction()

    def f_deploy_square_joined(square):
        """Deployment, a piece selected: its move squares are drawn over the 2 deployment rows, so a press on a piece
        lands on a square. The square drags the piece under it instead (drag_joined, s_chessboard_viewport): the piece
        follows the mouse and its own callbacks run, so f_chessboard_dragging selects it and f_chessboard_dragged drops it.
        A click without a drag is still the square's (f_click_on_move_sq)."""
        piece = chess.board[square.drag_name]
        drag = square.drag_group.get_child_by_name(piece) if square.drag_group is not None else None
        if drag is None: # no drag (the piece is moving): the press does nothing
            return []
        drag.start_x, drag.start_y = chess.POS_TO_SXY(piece.pos) # where f_chessboard_dragged snaps it back
        if square.grab_x is None:
            return [(drag, 0, 0)]
        # centered on the mouse, like a piece dragged from its own square (f_chessboard_dragging)
        return [(drag, square.grab_x - SQUARESIZE / 2, square.grab_y - SQUARESIZE / 2)]

    def f_chessboard_clicked(drag):
        # Click is a callback after activated.
        # DISMISS when ACTIVATED was called when we already selected the same piece
        global IF_ACTIVATED
        if 'battle' in g.state:
            if IF_ACTIVATED:
                f_dismiss()
                del IF_ACTIVATED
            renpy.call('l_gameLoop_everyInteraction') # maybe only on battle
        else:
            if not drag.draggable or not IF_ACTIVATED: #if we're doing only a click (a piece that can't be dragged is never activated)
                pos = drag.drag_name.pos
                if pos in chess.ui['moves'] and chess.ui['moves'][pos]:
                    f_click_on_move_sq(get_drags('battle', child=drag.drag_name.pos))
                else:
                    if isinstance(chess.board[pos], Robot_Piece):
                        f_select(chess.board[pos])
                IF_ACTIVATED = False
            renpy.restart_interaction()
        return
    
    def f_chessboard_dragged(drags, drop):
        drags[0].child.xysize = (1.0,1.0)
        drag = drags[0]
        piece = drags[0].drag_name
        
        if 'battle' in g.state:
            if drop is None or drop.drag_name is None: # invalid target, removed chess.ui['moves'][drop.drag_name] is None
            # now we just snapback on anywhere on the board
                x = chess.POS_TO_SXY(piece.pos)[0]
                y = chess.POS_TO_SXY(piece.pos)[1]
                drag.snap(x, y, delay=0.1, warper=None)
                renpy.call('l_gameLoop_everyInteraction') # maybe only on battle
            else:
                renpy.call('l_player_move', chess.ui['moves'][drop.drag_name])
        
        elif 'deployment' in g.state:
            # offboard: remove it (if movable)
            if (isinstance(piece, Robot_Piece) and not piece.unmovable) and drop is None:
                print(f"REMOVE moving {drag.drag_name}")
                drag.snap(absolute(drag.start_x), absolute(drag.start_y), delay=0, warper=None)
                f_undeploy(piece)
            # greyed square
            elif drop is None or drop.drag_name is None: # normal snap back
                print(f"NONE moving {drag.drag_name}")
                drag.snap(absolute(drag.start_x), absolute(drag.start_y), delay=0.1, warper=None)
            else: # valid move
                print(f"VALID moving {drag.drag_name}")

                dest = chess.ui['moves'][drop.drag_name][0].to

                # a piloted PAWN on an empty robot: its pilot gets in, the PAWN goes back to the reserve
                if chess.deploy_pawn_pilot_out(piece, dest):
                    f_deploy_pawn_pilot_out(piece, dest)
                    renpy.restart_interaction()
                    return

                if isinstance(piece, Robot_Piece) and piece.deployed and isinstance(chess.board[dest], Robot_Piece):
                    if piece.pos == dest:
                        f_chessboard_dragged(drags, DotDict(drag_name=None))
                        return
                    # the two pieces swap places
                    f_deploy_click_sq_swap(piece.pos, dest)
                    renpy.restart_interaction()
                    return

                if piece.deployed: # didnt select inventory
                    x, y = chess.POS_TO_SXY(drop.drag_name)
                    drag.snap(x, y, delay=0.1, warper=None)

                renpy.invoke_in_new_context(renpy.pause, 0.1, modal=False)

                if piece.deployed: # didnt select inventory
                    chess.board[piece.pos] = c.EMPTY
                    chess._remove_piece(piece)

                f_deploy_drop_piece(piece, dest)

            renpy.restart_interaction()

#              ███ █████  █████ ███████████ █████ █████        █████████ 
#            ███░ ░░███  ░░███ ░█░░░███░░░█░░███ ░░███        ███░░░░░███
#          ███░    ░███   ░███ ░   ░███  ░  ░███  ░███       ░███    ░░░ 
#        ███░      ░███   ░███     ░███     ░███  ░███       ░░█████████ 
#      ███░        ░███   ░███     ░███     ░███  ░███        ░░░░░░░░███
#    ███░          ░███   ░███     ░███     ░███  ░███      █ ███    ░███
#  ███░            ░░████████      █████    █████ ███████████░░█████████ 
# ░░░               ░░░░░░░░      ░░░░░    ░░░░░ ░░░░░░░░░░░  ░░░░░░░░░  
init python:
    import math

    # doing this whole cache thing because it was kinda laggy when you select the moves
    # with 32 pieces, debug mode F2 on and 'grass'
    def get_board_color(x=0,y=0) -> Color:
        if chess.bg_board:
            cached = getattr(chess, '_bg_board_color_cache', None)
            key = (chess.bg_board, chess.bg_board_pixel_coord)
            if cached is None or cached[0] != key:
                color = Color(renpy.load_surface("skin/square/bg_board "+chess.bg_board+".webp").get_at(chess.bg_board_pixel_coord))
                chess._bg_board_color_cache = (key, color)
                chess._bg_board_derived_cache = None
                return color
            return cached[1]
        return None

    def get_board_colors():
        # Returns (lightness, color_black, color_white) for chess.bg_board, cached.
        base = get_board_color()
        if base is None:
            return None
        cached = getattr(chess, '_bg_board_derived_cache', None)
        if cached is None:
            lightness = base.hls[1]
            color_black = base.replace_lightness(0.05)
            color_white = base.replace_lightness(0.95)
            cached = (lightness, color_black, color_white)
            chess._bg_board_derived_cache = cached
        return cached

    # return the color highlight
    def COLOR_HIGHLIGHT(index:int = None) -> Color:
        index = index or -2
        if chess and chess.bg_board:
            color = get_board_color().replace_lightness(0.65) 
        else:
            color =  Color(persistent.style_colors[index])
        return color.rotate_hue(0.5).replace_hls_saturation(1.0)

    # apply diverse transform properties
    def img_square(piece, str, **kwargs):
        size_ratio = 1
        xzoom = -1 if prefs.style.pieces == 'robot' and piece.fen in {'p', 'n', 'k'} and piece.color == 0 else 1
        recolor = IdentityMatrix()

        if 'size_ratio' in kwargs:
            size_ratio = kwargs['size_ratio']
            del kwargs['size_ratio']

        if piece.color == 2:
            recolor = ColorizeMatrix("#555", "#aaa")
        elif piece.movement == None and piece.fen != 'k':
            if piece.color:
                recolor = ColorizeMatrix("#0c157a", "#dcfffe")
            else:
                recolor = ColorizeMatrix("#01d", "#dcfffe")

        return Transform(str, align=piece.alignement(), xzoom=xzoom, xysize=(int(SQUARESIZE*size_ratio), int(SQUARESIZE*size_ratio)), matrixcolor=recolor, **kwargs)

    # find which displayable to use
    def img_piece(piece):
        if piece.fen == c.RUBBLE: # one picture for every style, made grey by img_square (color 2)
            return img_square(piece, Image("/skin/pieces/merida/white rubble merida.svg", dpi=288))
        if piece.fen == "i": #inside a robot
            if piece._pilot[0] and piece._pilot[0].id in {'kallen', 'lelouch'} :
                return img_square(piece, Composite(
                        (1.0, 1.0),
                        (25, 33), Transform(f'body {piece._pilot[0].id}', zoom=.15),
                        (35, 12), Transform(f'head {piece._pilot[0].id}', zoom=.15)))
            return img_square(piece, Composite(
                    (SQUARESIZE, SQUARESIZE),
                    (40, 40), Transform('body', zoom=2, nearest=True)))

        if prefs.style.pieces in {'merida'}:
            extension = '.svg'
        elif prefs.style.pieces == 'robot':
            if piece.fen in {'p', 'n', 'k', 'q'}:
                if piece.color == 0:
                    return img_square(piece, GradientMap(f'robot {piece.fen}', 'pale god'), size_ratio=1.4)
                else:
                    return img_square(piece, GradientMap(f'robot {piece.fen}', 'collant'), size_ratio=1.4)
            if renpy.has_live2d():
                return img_square(piece, 'img_rig_piece idle', size_ratio=1.5)
            # No Live2D on this platform: use a static rook (the rig is a rook too, and
            # the 'internet' skin has no images for the fairy pieces).
            color = 'white' if piece.color == 2 else c.COLOR_TO_STR[piece.color]
            return img_square(piece, Image(f"/skin/pieces/internet/{color} rook internet.webp", dpi=288))
        else:
            extension = '.webp'
        
        color = 'white' if piece.color == 2 else c.COLOR_TO_STR[piece.color]
    
        return img_square(piece, Image(f"/skin/pieces/{prefs.style.pieces}/{color} {c.FEN_TO_PIECE[piece.fen]} {prefs.style.pieces}{extension}", dpi=288))

