# FORMATIONS (story mode): the PREPARATION menu of the world map. See World map and Deployment in ai_prompt/SPECS.md.
#   - The PREPARATION button shows on the world map with the SHIP one, once the ship is unlocked (after map 1-4).
#   - FORMATION_SLOTS formations. Each one fills the 2 rows of a deployment, centered on the KING. The first FORMATION_SLOTS_8_WIDE
#     are 8 wide (FORMATION_WIDTH), the others 6 wide (formation_width): SAVE leaves out their 2 edge columns, and so does their preview.
#     On a 6-wide board (BOARD_WIDTHS) an 8-wide formation's 2 edge columns are left out.
#   - The FORMATION screen (s_formations) shows the formations, with a preview of each, FORMATION_PER_PAGE on a page (P1 to P4).
#     LOAD puts one on the board, SAVE keeps what's on the board in one, RENAME (or a click on the selected one) names it.
#     The deployment and the PREPARATION menu share their top buttons (s_formation_menu): WORLDMAP, and FORMATIONS, which opens it
#     as a panel a third of the screen wide, under that button. Its title or a click beside it closes it.
#     The deployment's WORLDMAP shows the world map over the battlefield, which waits under it; the map's flag hides it again
#     (s_map_over_battle, maps/s_map_select.rpy).
#   - The PREPARATION menu is a deployment on a board 2 rows high (l_formations), so robots and pilots are placed like before
#     a battle. Its board is a draft, kept between visits (formation_draft), and SAVE puts it in a formation.
#     Placing a pilot there doesn't take them out of their ship room, and loyalty doesn't stop anyone (the deployment checks it).
#     The WIDE button toggles the board's width. 6 WIDE shows the draft as a 6-wide battle would: the edge columns' robots
#     and pilots are back in the reserve, but the draft keeps them, and 8 WIDE puts them back (unless they were placed somewhere else meanwhile).
#     LOAD switches it to the formation's width.
#   - A formation remembers the exact robots, by their uid (robot_uid: robots are made again before every battle), and who sits in them.
#     The pawn row only remembers the pilots: any PAWN robot left will do, like in the deployment.
#   - In the deployment, LOAD skips whatever can't be placed: a robot that's gone, a pilot who died or left, or won't risk their
#     last heart (src/loyalty.rpy), a square under RUBBLE. Pilots in a ship room leave it to fight.
#     SAVE keeps what's on the board: from a 6-wide board, the formation's edge columns are empty.

define FORMATION_SLOTS = 20
define FORMATION_SLOTS_8_WIDE = 10 # the first 10 formations are 8 wide, the last 10 are 6 wide (formation_width)
define FORMATION_PER_PAGE = 5 # the FORMATION screen's pages, the formations one under the other: 6 don't fit in its height
define FORMATION_WIDTH = max(BOARD_WIDTHS) # the widest formation: the columns of every formation are counted on it
define FORMATION_NAME_LENGTH = 20
define FORMATION_CELL = 44 # a square of the FORMATION screen's previews: 5 cards fit in its panel's height
# the FORMATION panel: the bubble of the buttons, dark and see-through. Its image is only about 60% opaque:
# OpacityMatrix above 1 makes it about 80% (the matrix scales the premultiplied color too, which keeps it dark)
define FORMATION_PANEL_BACKGROUND = Frame(Transform('gui/bubble_frame.webp', matrixcolor=TintMatrix('#303848') * OpacityMatrix(1.3)), 55, 55, 40, 40)
# a slot: None (empty), or {'back': {x: (robot uid, robot type, [pilots])}, 'pawns': {x: pilot}}, x on an 8-wide board
# (a 6-wide formation only has x from 1 to 6)
default formations = [None] * FORMATION_SLOTS
default formation_names = [None] * FORMATION_SLOTS # None: 'FORMATION 1', 'FORMATION 2'... (formation_name)
default robot_next_uid = 1
default formation_editing = False # the PREPARATION menu is open
default formation_draft = None # what's on the PREPARATION menu's board, as a formation
default formation_return = None # (g.state, game) of the world map, given back when the menu closes

init python:
    def robot_uid(robot):
        """The robot's permanent id. It survives story_robots_refresh (src/story_battles.rpy), which makes every robot again before a battle."""
        uid = getattr(robot, 'uid', None)
        if uid is None:
            uid = robot.uid = store.robot_next_uid
            store.robot_next_uid += 1
        return uid

    def formation_empty(formation):
        return formation is None or not (formation['back'] or formation['pawns'])

    def formation_after_load():
        """A save from when formations were called team presets: they get the new names.
        A save from when there were fewer formations: the new ones are empty.
        A save from when they were all 8 wide: the 6-wide ones lose their edge columns."""
        for old, new in (('team_presets', 'formations'), ('team_preset_names', 'formation_names'), ('team_preset_draft', 'formation_draft')):
            if hasattr(store, old):
                setattr(store, new, getattr(store, old))
                delattr(store, old)
        for slots in (store.formations, store.formation_names):
            slots.extend([None] * (FORMATION_SLOTS - len(slots)))
        for slot, formation in enumerate(store.formations):
            store.formations[slot] = formation_crop(formation, formation_width(slot))

    def formation_shift(width):
        """Columns from a formation to a board this wide: both centered on the KING (-1 for a 6-wide board)."""
        return width // 2 - FORMATION_WIDTH // 2

    def formation_width(slot):
        """8 for the first FORMATION_SLOTS_8_WIDE formations, 6 for the others."""
        return FORMATION_WIDTH if slot < FORMATION_SLOTS_8_WIDE else min(BOARD_WIDTHS)

    def formation_columns(width):
        """The columns of a formation that a board this wide shows: 0 to 7 for 8 wide, 1 to 6 for 6 wide."""
        return range(-formation_shift(width), width - formation_shift(width))

    def formation_crop(formation, width):
        """The formation without the columns a board this wide doesn't show. None if nothing is left."""
        if formation is None:
            return None
        columns = formation_columns(width)
        formation = {'back': {x: square for x, square in formation['back'].items() if x in columns},
            'pawns': {x: pilot for x, pilot in formation['pawns'].items() if x in columns}}
        return None if formation_empty(formation) else formation

    def formation_name(slot):
        return formation_names[slot] or __("Formation {}").format(slot + 1)

    def formation_is_king(piece):
        return isinstance(piece, Robot_Piece) and piece.fen != c.RUBBLE and piece.type == '#'

    def formation_read(old=None):
        """What's on the board's 2 deployment rows, as a formation. A board narrower than the formation doesn't show its edge columns:
        they're kept from old, the formation shown, but not the robots and pilots that were put on the board since."""
        width = chess.size[0]
        shift = formation_shift(width)
        back, pawns = {}, {}
        for x in range(width):
            piece = chess.board[chess.XY_TO_POS[x][0]]
            if (isinstance(piece, Robot_Piece) and piece.fen != c.RUBBLE and piece.color != 1
                    and (piece.pilots or not formation_is_king(piece))):
                back[x - shift] = (robot_uid(piece), piece.type, list(piece.pilots))
            piece = chess.board[chess.XY_TO_POS[x][1]]
            if isinstance(piece, Robot_Piece) and piece.color != 1 and piece.type == '^' and piece.pilot:
                pawns[x - shift] = piece.pilot
        if old:
            robots_on_board = [uid for uid, robot_type, pilots in back.values()]
            pilots_on_board = [pilot for uid, robot_type, pilots in back.values() for pilot in pilots] + list(pawns.values())
            for x, (uid, robot_type, pilots) in old['back'].items():
                if not 0 <= x + shift < width and uid not in robots_on_board:
                    back[x] = (uid, robot_type, [pilot for pilot in pilots if pilot not in pilots_on_board])
            for x, pilot in old['pawns'].items():
                if not 0 <= x + shift < width and pilot not in pilots_on_board:
                    pawns[x] = pilot
        return {'back': back, 'pawns': pawns}

    def formation_undeploy():
        """Empties the 2 deployment rows: robots back in the reserve, the KING stays without its pilot. RUBBLE stays."""
        for pos in list(chess.POS_TO_XY):
            piece = chess.board[pos]
            if chess.POS_TO_XY_POV(pos)[1] <= 1 and isinstance(piece, Robot_Piece) and piece.fen != c.RUBBLE and piece.color != 1:
                f_undeploy(piece)

    def formation_robot(uid):
        """The robot of ROBOTS with this uid, if it's not on the board yet."""
        for robot in ROBOTS:
            if robot_uid(robot) == uid and not robot.deployed:
                return robot
        return None

    def formation_pilot_free(pilot):
        """Not if they died, left the group, or are already on the board."""
        return pilot in TEAM and pilot.health > 0 and not pilot.deployed

    def formation_put(formation):
        """Puts the formation on the deployment rows, emptied first, centered on the KING.
        Returns the names of what couldn't be placed (not what a narrower board leaves out)."""
        formation_undeploy()
        missing = []
        shift = formation_shift(chess.size[0])
        for x, (uid, robot_type, pilots) in sorted(formation['back'].items()):
            names = [pilot.name for pilot in pilots]
            if not 0 <= x + shift < chess.size[0]:
                continue # an edge column: the board is narrower than the formation
            pos = chess.XY_TO_POS[x + shift][0]
            robot = chess.board[pos]
            if not formation_is_king(robot): # the KING is already on its square
                robot = formation_robot(uid)
                if robot is None or not chess.deploy_can_drop_here(robot, pos):
                    missing += [c.FEN_TO_PIECE[DEFAULT_ROBOT[robot_type]].upper()] + names
                    continue
                f_deploy_drop_piece(robot, pos)
            for pilot in pilots:
                if formation_pilot_free(pilot) and chess.deploy_can_drop_here(pilot, pos):
                    f_deploy_drop_piece(pilot, pos)
                else:
                    missing.append(pilot.name)
        for x, pilot in sorted(formation['pawns'].items()):
            if not 0 <= x + shift < chess.size[0]:
                continue
            pos = chess.XY_TO_POS[x + shift][1]
            if formation_pilot_free(pilot) and chess.deploy_can_drop_here(pilot, pos):
                f_deploy_drop_piece(pilot, pos)
            else:
                missing.append(pilot.name)
        f_dismiss(True)
        return missing

    def formation_load(slot):
        """LOAD: the formation replaces what's on the 2 deployment rows (a 6-wide board leaves out its edge columns).
        The PREPARATION menu's board takes the formation's width first (6 <-> 8): the deployment's can't."""
        formation = formations[slot]
        if formation_editing:
            formation_set_width(formation_width(slot))
        missing = formation_put(formation)
        if formation_editing: # the PREPARATION menu's draft keeps the edge columns
            store.formation_draft = formation_read(formation)
        renpy.hide_screen('s_formations')
        renpy.play("sound/board/select.wav")
        if missing:
            renpy.notify(__("Not placed: ") + ", ".join(missing))
        renpy.restart_interaction()

    def formation_save(slot):
        """SAVE: what's on the board goes in the slot. In the PREPARATION menu it's the draft, so a 6-wide board
        keeps the edge columns it doesn't show; in the deployment it's what's on the board.
        A 6-wide formation (formation_width) leaves out the edge columns of an 8-wide board."""
        formation = formation_read(formation_draft if formation_editing else None)
        if formation_editing:
            store.formation_draft = formation
        formations[slot] = formation_crop(formation, formation_width(slot))
        renpy.play("sound/board/select.wav")
        renpy.restart_interaction()

    class FormationName(InputValue):
        """RENAME: the formation's name, typed on its card in the FORMATION screen. It's kept as it's typed; Enter closes the field.
        An empty name gives the default one back ('FORMATION 1')."""
        def __init__(self, slot):
            self.slot = slot
            self.text = formation_names[slot] or ''
            self.done = False

        def get_text(self):
            return self.text

        def set_text(self, s):
            self.text = s
            formation_names[self.slot] = s.strip() or None
            renpy.restart_interaction()

        def enter(self):
            self.done = True
            renpy.restart_interaction()
            return None

    def formation_cells(formation, width=FORMATION_WIDTH):
        """The FORMATION screen's preview of a formation: its 2 rows, the pawn row on top like on the board, this wide.
        Each square: (robot image or None, its pilots, light square)."""
        cells = []
        for y in (1, 0):
            for x in formation_columns(width):
                fen, pilots = None, []
                if formation and y == 1 and x in formation['pawns']:
                    fen, pilots = 'p', [formation['pawns'][x]]
                elif formation and y == 0 and x in formation['back']:
                    fen, pilots = DEFAULT_ROBOT[formation['back'][x][1]], formation['back'][x][2]
                elif y == 0 and x == FORMATION_WIDTH // 2:
                    fen = 'k' # the KING is always there
                robot = "white {} merida".format(c.FEN_TO_PIECE[fen]) if fen else None
                cells.append((robot, pilots, (x + formation_shift(width) + y) % 2 == 1)) # colored like the board: a1 is dark
        return cells

    def formation_face(pilot):
        """A pilot's face, like their icon in the reserve (s_pilot_icon in src/PILOT_screen.rpy)."""
        if pilot.id in ('kallen', 'lelouch'):
            return "head " + pilot.id
        return pilot.img_side()

    ### THE PREPARATION MENU

    def formation_board(width):
        """The menu's board: the 2 rows of a deployment, with the player's KING in the middle of the back row (like story_map_setup)."""
        global chess, game
        chess = Chess_control((width, 2))
        chess.side = 'move_first'
        chess.ui['moves'] = {}
        # the robots are made after the board: a robot computes its moves on the board it was made for
        story_robots_refresh()
        for pilot in TEAM:
            pilot.deployed = False
        king = story_king()
        if king:
            chess.drop(king, chess.XY_TO_POS[width // 2][0])
        Pilot.sort(TEAM, 'default')
        ROBOTS.sort(key=lambda element: (-element.value, element.fen == 'n'))
        game = Game('l_formations')
        renpy.show_screen('s_battlefield', chess) # its argument is the board

    def formation_open(width=None):
        """Shows the draft on the menu's board, this wide (8 if None): a 6-wide one leaves out the draft's edge columns."""
        formation_board(width or FORMATION_WIDTH)
        if not formation_empty(formation_draft):
            formation_put(formation_draft)
        formation_keep()

    def formation_keep():
        """The board, into the draft (it keeps the edge columns a 6-wide board doesn't show)."""
        store.formation_draft = formation_read(formation_draft)

    def formation_set_width(width):
        if width == chess.size[0]:
            return
        formation_keep()
        formation_open(width)
        renpy.restart_interaction()

    def formation_toggle_width():
        """The WIDE button: the board goes to the next width of BOARD_WIDTHS (6 <-> 8)."""
        widths = sorted(BOARD_WIDTHS)
        formation_set_width(widths[(widths.index(chess.size[0]) + 1) % len(widths)])

    def formation_clear():
        """Empties the whole draft, the edge columns a 6-wide board doesn't show too."""
        formation_undeploy()
        store.formation_draft = formation_read()
        renpy.restart_interaction()

    def formation_close():
        formation_keep()
        store.formation_editing = False
        for pilot in TEAM:
            pilot.deployed = False
        reset_board() # maps/s_map_select.rpy

init 1 python: # after the define of config.after_load_callbacks (src/debug.rpy)
    config.after_load_callbacks.append(formation_after_load)

label l_formations:
    $ formation_return = (g.state, getattr(store, 'game', None)) # no game yet if no battle was played since the game started
    $ g.state = {'deployment'}
    $ formation_editing = True
    $ formation_open()
    hide screen s_map_select
    with dissolve
    label .loop:
        call screen s_pauseScreen(hard_stop=True)
    jump .loop

label l_formations_close:
    $ formation_close()
    $ g.state, game = formation_return
    hide screen s_formations
    hide screen s_battlefield
    show screen s_map_select
    with dissolve
    return

# The buttons of both the deployment and the PREPARATION menu, in s_deployment_overlay (src/CHESS/s_deployment.rpy), story mode only:
# WORLDMAP in the top right corner, FORMATIONS in the middle of the top. The PREPARATION menu adds 6 <-> 8 and CLEAR under FORMATIONS;
# the deployment has START under WORLDMAP, and SHIP (s_deployment_overlay).
screen s_formation_menu():
    button at t_interactive:
        id 'worldmap_button'
        align (0.99, 0.02)
        if formation_editing:
            action Jump('l_formations_close')
        else: # the world map over the battlefield, which waits under it: its flag hides the map (maps/s_map_select.rpy)
            action Function(f_dismiss), Function(board_unlink_pilots), Show('s_map_over_battle', dissolve)
        text _("WORLDMAP") style 'style_3d_big_txt' size 50
    vbox:
        spacing -10
        xalign 0.5
        ypos FORMATIONS_BUTTON_Y
        use s_formations_button('formations_button', [Function(f_dismiss), Show('s_formations')])
        if formation_editing:
            showif not renpy.get_screen('s_formations'): # not while a formation is loaded or saved: the FORMATION panel is over them
                hbox at t_formation_menu_buttons:
                    xalign 0.5
                    button at t_interactive: # toggles how wide a battle shows the draft: 6 leaves out its edge columns
                        id 'formation_width'
                        style_prefix 'sty_btn'
                        padding (30, 15)
                        action Function(formation_toggle_width)
                        if chess.size[0] == 6:
                            text _("{size=+10}6{/size} <-> 8") size 35
                        else:
                            text _("6 <-> {size=+10}8") size 35
                    button at t_interactive:
                        style_prefix 'sty_btn'
                        padding (30, 15)
                        action Function(formation_clear)
                        text _("CLEAR") size 40

# FORMATIONS: the button that opens the FORMATION panel (s_formation_menu), and the panel's title that closes it (s_formations),
# at the same place: the panel opens under the button.
define FORMATIONS_BUTTON_Y = 5
screen s_formations_button(button_id, action):
    button at t_interactive:
        id button_id
        style_prefix 'sty_btn'
        xalign 0.5
        padding (30, 12)
        action action
        text _("FORMATIONS") size 40

transform t_formation_menu_buttons: # 6 <-> 8 and CLEAR: gone at once when the FORMATION panel opens, back once it has shrunk
    on show:
        alpha 0.0
        pause 0.25
        linear 0.1 alpha 1.0
    on hide:
        alpha 0.0

# The FORMATION screen: a panel a third of the screen wide, full height, in the middle, under the FORMATIONS button that opens it
# (s_formation_menu). Its title, FORMATIONS, closes it, and so does a click beside it. Pick a formation, then LOAD, SAVE or RENAME it.
screen s_formations():
    modal True
    zorder 50
    default selected = None
    default renaming = None # a FormationName while its name is typed
    default page = 0
    $ pages = (FORMATION_SLOTS + FORMATION_PER_PAGE - 1) // FORMATION_PER_PAGE
    $ selected_empty = selected is None or formation_empty(formations[selected])
    $ renamed = renaming.slot if renaming is not None and not renaming.done else None

    key 'game_menu' action Hide('s_formations')
    button: # DISMISS: a click beside the panel closes it, even while a name is typed (the name is kept as it's typed)
        id 'formations_dismiss'
        style 'empty'
        xysize (1.0, 1.0)
        action Hide('s_formations')

    # The panel's background and its buttons are directly in the screen, not in a container: only there do their transforms get
    # the show and hide events. The background grows from the panel's button, like the deployment's reserve bubbles
    # (t_show_deploy_screen, src/CHESS/s_deployment.rpy); a click between the buttons doesn't reach the DISMISS.
    $ panel_size = (config.screen_width // 3, config.screen_height)
    button at t_show_deploy_screen(panel_size):
        style 'empty'
        xysize panel_size
        xalign 0.5
        background FORMATION_PANEL_BACKGROUND
        action NullAction()

    fixed at t_formations_content:
        xsize panel_size[0]
        xalign 0.5
        vbox:
            ypos FORMATIONS_BUTTON_Y
            xalign 0.5
            spacing -5
            use s_formations_button('formations_title', Hide('s_formations')) # the title, on the button that opened the panel
            hbox: # the pages: changing page drops the selection, LOAD and SAVE only act on a formation that's shown
                xalign 0.5
                spacing 10
                for p in range(pages):
                    button at t_interactive:
                        id 'formations_page_{}'.format(p + 1)
                        style_prefix 'sty_btn'
                        padding (30, 14)
                        action SetScreenVariable('page', p), SetScreenVariable('selected', None), SetScreenVariable('renaming', None)
                        text _("P{}").format(p + 1) size 28 color ("#ff0" if p == page else "#fff")
            vbox: # the formations, one under the other
                xalign 0.5
                spacing -10
                for slot in range(page * FORMATION_PER_PAGE, min((page + 1) * FORMATION_PER_PAGE, FORMATION_SLOTS)):
                    button at t_interactive:
                        style_prefix 'sty_btn'
                        padding (80, 14)
                        if slot == renamed: # Enter selects the card too, when the mouse is on it: it closes the field
                            action Function(renaming.enter)
                        else:
                            action SetScreenVariable('selected', slot), SetScreenVariable('renaming', FormationName(slot))
                        vbox:
                            spacing 4
                            use s_formation_preview(formations[slot], formation_width(slot)) # as wide as the formation, in the middle of the card
                            fixed: # the name, under the preview
                                xysize (FORMATION_CELL * FORMATION_WIDTH, 30)
                                if slot == renamed:
                                    input value renaming length FORMATION_NAME_LENGTH exclude "{}[]" style 'formation_name_text' color "#ff0" # brackets: the text would read them as tags and variables
                                else:
                                    text formation_name(slot) style 'formation_name_text' color ("#ff0" if slot == selected else "#bbb" if formation_empty(formations[slot]) else "#fff")
            hbox:
                xalign 0.5
                button at t_interactive:
                    style_prefix 'sty_btn'
                    padding (30, 12)
                    sensitive not selected_empty
                    action Function(formation_load, selected)
                    text _("LOAD") size 35
                button at t_interactive:
                    style_prefix 'sty_btn'
                    padding (30, 12)
                    sensitive selected is not None
                    action If(selected_empty, Function(formation_save, selected),
                        Confirm(_("Replace this formation?"), Function(formation_save, selected)))
                    text _("SAVE") size 35
                button at t_interactive:
                    style_prefix 'sty_btn'
                    padding (30, 12)
                    sensitive selected is not None
                    if renamed is not None: # Enter selects it too, when the mouse is on it: it closes the field
                        action Function(renaming.enter)
                    elif selected is not None:
                        action SetScreenVariable('renaming', FormationName(selected))
                    text _("RENAME") size 35

transform t_formations_content: # the FORMATION panel's buttons show once its background has grown, and go before it shrinks
    on show:
        alpha 0.0
        pause 0.15
        linear 0.1 alpha 1.0
    on hide:
        linear 0.1 alpha 0.0

style formation_name_text: # a formation's name on its card, under its preview
    font "FONT_bold"
    size 26
    color "#fff"
    outlines [ (2, "#000000", 0, 1) ]
    align (0.5, 1.0)

# a formation's 2 rows, the pawn row on top like on the board; the faces of the pilots on their robot
screen s_formation_preview(formation, width=FORMATION_WIDTH):
    grid width 2:
        xalign 0.5
        for robot, pilots, light in formation_cells(formation, width):
            fixed:
                xysize (FORMATION_CELL, FORMATION_CELL)
                add Solid("#e8d0a8" if light else "#b08860")
                if robot:
                    add robot xysize (1.0, 1.0) alpha (1.0 if pilots else 0.5) # faded: an empty robot, or the KING without its pilot
                for i, pilot in enumerate(pilots[:2]): # a QUEEN can hold 2
                    add formation_face(pilot) xysize (FORMATION_CELL * 2 // 3, FORMATION_CELL * 2 // 3) align (1.0 - i, 1.0)
