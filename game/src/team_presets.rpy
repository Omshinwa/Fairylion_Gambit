# TEAM PRESETS (story mode): the PREPARATION menu of the world map. See World map and Deployment in ai_prompt/SPECS.md.
#   - The PREPARATION button shows on the world map with the SHIP one, once the ship is unlocked (after map 1-4).
#   - TEAM_PRESET_SLOTS presets. Each one is a formation for the 2 rows of a deployment, always 8 wide (TEAM_PRESET_WIDTH).
#     On a 6-wide board (BOARD_WIDTHS) it stays centered on the KING, and its 2 edge columns are left out.
#   - The PRESET screen (s_team_presets) shows the presets, with a preview of each, TEAM_PRESET_PER_PAGE on a page (PAGE 1, PAGE 2).
#     LOAD puts one on the board, SAVE keeps the board's formation in one, RENAME (or a click on the selected one) names it.
#     Both the deployment and the PREPARATION menu open it with their PRESET button (s_preparation_overlay in src/CHESS/s_preparation.rpy).
#   - The PREPARATION menu is a deployment on a board 2 rows high (l_team_presets), so robots and pilots are placed like before
#     a battle. Its board is a draft, kept between visits (team_preset_draft), and SAVE puts it in a preset.
#     Placing a pilot there doesn't take them out of their ship room, and loyalty doesn't stop anyone (the deployment checks it).
#     The WIDE button toggles the board's width. 6 WIDE shows the draft as a 6-wide battle would: the edge columns' robots
#     and pilots are back in the reserve, but the draft keeps them, and 8 WIDE puts them back (unless they were placed somewhere else meanwhile).
#   - A preset remembers the exact robots, by their uid (robot_uid: robots are made again before every battle), and who sits in them.
#     The pawn row only remembers the pilots: any PAWN robot left will do, like in the deployment.
#   - In the deployment, LOAD skips whatever can't be placed: a robot that's gone, a pilot who died or left, or won't risk their
#     last heart (src/loyalty.rpy), a square under RUBBLE. Pilots in a ship room leave it to fight.
#     SAVE keeps what's on the board: from a 6-wide board, the preset's edge columns are empty.

define TEAM_PRESET_SLOTS = 12
define TEAM_PRESET_PER_PAGE = 6 # the PRESET screen's pages: 2 rows of 3
define TEAM_PRESET_WIDTH = max(BOARD_WIDTHS)
define TEAM_PRESET_NAME_LENGTH = 14
define TEAM_PRESET_CELL = 50 # a square of the PRESET screen's previews
# a slot: None (empty), or {'back': {x: (robot uid, robot type, [pilots])}, 'pawns': {x: pilot}}, x on an 8-wide board
default team_presets = [None] * TEAM_PRESET_SLOTS
default team_preset_names = [None] * TEAM_PRESET_SLOTS # None: 'PRESET 1', 'PRESET 2'... (team_preset_name)
default robot_next_uid = 1
default team_preset_editing = False # the PREPARATION menu is open
default team_preset_draft = None # the formation on the PREPARATION menu's board, a preset
default team_preset_return = None # (g.state, game) of the world map, given back when the menu closes

init python:
    def robot_uid(robot):
        """The robot's permanent id. It survives story_robots_refresh (src/story_battles.rpy), which makes every robot again before a battle."""
        uid = getattr(robot, 'uid', None)
        if uid is None:
            uid = robot.uid = store.robot_next_uid
            store.robot_next_uid += 1
        return uid

    def team_preset_empty(preset):
        return preset is None or not (preset['back'] or preset['pawns'])

    def team_preset_after_load():
        """A save from when there were fewer presets (6): the new ones are empty."""
        for slots in (store.team_presets, store.team_preset_names):
            slots.extend([None] * (TEAM_PRESET_SLOTS - len(slots)))

    def team_preset_shift(width):
        """Columns from a preset to a board this wide: both centered on the KING (-1 for a 6-wide board)."""
        return width // 2 - TEAM_PRESET_WIDTH // 2

    def team_preset_name(slot):
        return team_preset_names[slot] or __("PRESET {}").format(slot + 1)

    def team_preset_is_king(piece):
        return isinstance(piece, Robot_Piece) and piece.fen != c.RUBBLE and piece.type == '#'

    def team_preset_read(old=None):
        """The formation on the board's 2 deployment rows, as a preset. A board narrower than the preset doesn't show its edge columns:
        they're kept from old, the preset shown, but not the robots and pilots that were put on the board since."""
        width = chess.size[0]
        shift = team_preset_shift(width)
        back, pawns = {}, {}
        for x in range(width):
            piece = chess.board[chess.XY_TO_POS[x][0]]
            if (isinstance(piece, Robot_Piece) and piece.fen != c.RUBBLE and piece.color != 1
                    and (piece.pilots or not team_preset_is_king(piece))):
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

    def team_preset_unprepare():
        """Empties the 2 deployment rows: robots back in the reserve, the KING stays without its pilot. RUBBLE stays."""
        for pos in list(chess.POS_TO_XY):
            piece = chess.board[pos]
            if chess.POS_TO_XY_POV(pos)[1] <= 1 and isinstance(piece, Robot_Piece) and piece.fen != c.RUBBLE and piece.color != 1:
                f_unprepare(piece)

    def team_preset_robot(uid):
        """The robot of ROBOTS with this uid, if it's not on the board yet."""
        for robot in ROBOTS:
            if robot_uid(robot) == uid and not robot.deployed:
                return robot
        return None

    def team_preset_pilot_free(pilot):
        """Not if they died, left the group, or are already on the board."""
        return pilot in TEAM and pilot.health > 0 and not pilot.deployed

    def team_preset_put(preset):
        """Puts the preset on the deployment rows, emptied first, centered on the KING.
        Returns the names of what couldn't be placed (not what a narrower board leaves out)."""
        team_preset_unprepare()
        missing = []
        shift = team_preset_shift(chess.size[0])
        for x, (uid, robot_type, pilots) in sorted(preset['back'].items()):
            names = [pilot.name for pilot in pilots]
            if not 0 <= x + shift < chess.size[0]:
                continue # an edge column: the board is narrower than the preset
            pos = chess.XY_TO_POS[x + shift][0]
            robot = chess.board[pos]
            if not team_preset_is_king(robot): # the KING is already on its square
                robot = team_preset_robot(uid)
                if robot is None or not chess.prep_can_drop_here(robot, pos):
                    missing += [c.FEN_TO_PIECE[DEFAULT_ROBOT[robot_type]].upper()] + names
                    continue
                f_prep_drop_piece(robot, pos)
            for pilot in pilots:
                if team_preset_pilot_free(pilot) and chess.prep_can_drop_here(pilot, pos):
                    f_prep_drop_piece(pilot, pos)
                else:
                    missing.append(pilot.name)
        for x, pilot in sorted(preset['pawns'].items()):
            if not 0 <= x + shift < chess.size[0]:
                continue
            pos = chess.XY_TO_POS[x + shift][1]
            if team_preset_pilot_free(pilot) and chess.prep_can_drop_here(pilot, pos):
                f_prep_drop_piece(pilot, pos)
            else:
                missing.append(pilot.name)
        f_dismiss(True)
        return missing

    def team_preset_load(slot):
        """LOAD: the preset replaces what's on the 2 deployment rows (a 6-wide board leaves out its edge columns)."""
        preset = team_presets[slot]
        missing = team_preset_put(preset)
        if team_preset_editing: # the PREPARATION menu's draft keeps the edge columns
            store.team_preset_draft = team_preset_read(preset)
        renpy.hide_screen('s_team_presets')
        renpy.play("sound/board/select.wav")
        if missing:
            renpy.notify(__("Not placed: ") + ", ".join(missing))
        renpy.restart_interaction()

    def team_preset_save(slot):
        """SAVE: the formation on the board goes in the preset. In the PREPARATION menu it's the draft, so a 6-wide board
        keeps the edge columns it doesn't show; in the deployment it's what's on the board."""
        preset = team_preset_read(team_preset_draft if team_preset_editing else None)
        if team_preset_editing:
            store.team_preset_draft = preset
        team_presets[slot] = None if team_preset_empty(preset) else preset
        renpy.play("sound/board/select.wav")
        renpy.restart_interaction()

    class TeamPresetName(InputValue):
        """RENAME: the preset's name, typed on its card in the PRESET screen. It's kept as it's typed; Enter closes the field.
        An empty name gives the default one back ('PRESET 1')."""
        def __init__(self, slot):
            self.slot = slot
            self.text = team_preset_names[slot] or ''
            self.done = False

        def get_text(self):
            return self.text

        def set_text(self, s):
            self.text = s
            team_preset_names[self.slot] = s.strip() or None
            renpy.restart_interaction()

        def enter(self):
            self.done = True
            renpy.restart_interaction()
            return None

    def team_preset_cells(preset):
        """The PRESET screen's preview of a preset: its 2 rows, the pawn row on top like on the board.
        Each square: (robot image or None, its pilots, light square)."""
        cells = []
        for y in (1, 0):
            for x in range(TEAM_PRESET_WIDTH):
                fen, pilots = None, []
                if preset and y == 1 and x in preset['pawns']:
                    fen, pilots = 'p', [preset['pawns'][x]]
                elif preset and y == 0 and x in preset['back']:
                    fen, pilots = DEFAULT_ROBOT[preset['back'][x][1]], preset['back'][x][2]
                elif y == 0 and x == TEAM_PRESET_WIDTH // 2:
                    fen = 'k' # the KING is always there
                robot = "white {} merida".format(c.FEN_TO_PIECE[fen]) if fen else None
                cells.append((robot, pilots, (x + y) % 2 == 1))
        return cells

    def team_preset_face(pilot):
        """A pilot's face, like their icon in the reserve (s_pilot_icon in src/PILOT_screen.rpy)."""
        if pilot.id in ('kallen', 'lelouch'):
            return "head " + pilot.id
        return pilot.img_side()

    ### THE PREPARATION MENU

    def team_preset_board(width):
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
        game = Game('l_team_presets')
        renpy.show_screen('s_battlefield', chess) # its argument is the board

    def team_preset_open(width=None):
        """Shows the draft on the menu's board, this wide (8 if None): a 6-wide one leaves out the draft's edge columns."""
        team_preset_board(width or TEAM_PRESET_WIDTH)
        if not team_preset_empty(team_preset_draft):
            team_preset_put(team_preset_draft)
        team_preset_keep()

    def team_preset_keep():
        """The board, into the draft (it keeps the edge columns a 6-wide board doesn't show)."""
        store.team_preset_draft = team_preset_read(team_preset_draft)

    def team_preset_set_width(width):
        if width == chess.size[0]:
            return
        team_preset_keep()
        team_preset_open(width)
        renpy.restart_interaction()

    def team_preset_toggle_width():
        """The WIDE button: the board goes to the next width of BOARD_WIDTHS (6 <-> 8)."""
        widths = sorted(BOARD_WIDTHS)
        team_preset_set_width(widths[(widths.index(chess.size[0]) + 1) % len(widths)])

    def team_preset_clear():
        """Empties the whole draft, the edge columns a 6-wide board doesn't show too."""
        team_preset_unprepare()
        store.team_preset_draft = team_preset_read()
        renpy.restart_interaction()

    def team_preset_close():
        team_preset_keep()
        store.team_preset_editing = False
        for pilot in TEAM:
            pilot.deployed = False
        reset_board() # maps/s_map_select.rpy

init 1 python: # after the define of config.after_load_callbacks (src/debug.rpy)
    config.after_load_callbacks.append(team_preset_after_load)

label l_team_presets:
    $ team_preset_return = (g.state, getattr(store, 'game', None)) # no game yet if no battle was played since the game started
    $ g.state = {'preparation'}
    $ team_preset_editing = True
    $ team_preset_open()
    hide screen s_map_select
    with dissolve
    label .loop:
        call screen s_pauseScreen(hard_stop=True)
    jump .loop

label l_team_presets_close:
    $ team_preset_close()
    $ g.state, game = team_preset_return
    hide screen s_team_presets
    hide screen s_battlefield
    show screen s_map_select
    with dissolve
    return

screen s_team_preset_menu(): # the PREPARATION menu's buttons, in s_preparation_overlay where the deployment has START
    vbox:
        align (0.99, 0.05)
        text _("PREPARATION") style 'style_3d_big_txt' size 50 xalign 1.0
        null height 10
        button at t_interactive:
            style_prefix 'sty_btn'
            xalign 1.0
            action Function(f_dismiss), Show('s_team_presets')
            text _("PRESET") size 60
        null height 20
        button at t_interactive: # toggles how wide a battle shows the draft: 6 leaves out its edge columns
            id 'team_preset_width'
            style_prefix 'sty_btn'
            xalign 1.0
            padding (30, 15)
            action Function(team_preset_toggle_width)
            text _("{} WIDE").format(chess.size[0]) size 35
        button at t_interactive:
            style_prefix 'sty_btn'
            xalign 1.0
            padding (30, 15)
            action Function(team_preset_clear)
            text _("CLEAR") size 40
        null height 20
        button at t_interactive:
            style_prefix 'sty_btn'
            xalign 1.0
            action Jump('l_team_presets_close')
            text _("BACK") size 60

# The PRESET screen, over the board: the presets and their previews. Pick one, then LOAD, SAVE or RENAME it.
screen s_team_presets():
    modal True
    zorder 50
    default selected = None
    default renaming = None # a TeamPresetName while its name is typed
    default page = 0
    $ pages = (TEAM_PRESET_SLOTS + TEAM_PRESET_PER_PAGE - 1) // TEAM_PRESET_PER_PAGE
    $ selected_empty = selected is None or team_preset_empty(team_presets[selected])
    $ renamed = renaming.slot if renaming is not None and not renaming.done else None

    # the board behind is blurred, like the map behind the PILOTS list (src/pilot_list.rpy)
    on 'show' action Function(renpy.layer_at_list, [t_blur], layer='master')
    on 'hide' action Function(remove_blur_master)
    add "#000b"
    key 'game_menu' action Hide('s_team_presets')

    frame:
        align (0.5, 0.5)
        background Solid("#000a")
        padding (50, 30)
        has vbox spacing 20
        text _("TEAM PRESETS") style 'style_3d_big_txt' size 70 xalign 0.5
        hbox: # the pages: changing page drops the selection, LOAD and SAVE only act on a preset that's shown
            xalign 0.5
            spacing 10
            for p in range(pages):
                button at t_interactive:
                    style_prefix 'sty_btn'
                    padding (30, 10)
                    action SetScreenVariable('page', p), SetScreenVariable('selected', None), SetScreenVariable('renaming', None)
                    text _("PAGE {}").format(p + 1) size 35 color ("#ff0" if p == page else "#fff")
        $ rows = (TEAM_PRESET_PER_PAGE + 2) // 3
        grid 3 rows:
            allow_underfull True
            spacing 10
            xalign 0.5
            for slot in range(page * TEAM_PRESET_PER_PAGE, min((page + 1) * TEAM_PRESET_PER_PAGE, TEAM_PRESET_SLOTS)):
                button at t_interactive:
                    style_prefix 'sty_btn'
                    padding (30, 20)
                    if slot == renamed: # Enter selects the card too, when the mouse is on it: it closes the field
                        action Function(renaming.enter)
                    elif slot == selected: # a click on the selected one names it
                        action SetScreenVariable('renaming', TeamPresetName(slot))
                    else:
                        action SetScreenVariable('selected', slot), SetScreenVariable('renaming', None)
                    vbox:
                        spacing 10
                        if slot == renamed:
                            input value renaming length TEAM_PRESET_NAME_LENGTH exclude "{}[]" style 'sty_btn_text' size 40 xalign 0.5 color "#ff0" # brackets: the text would read them as tags and variables
                        else:
                            text team_preset_name(slot) size 40 xalign 0.5 color ("#ff0" if slot == selected else "#999" if team_preset_empty(team_presets[slot]) else "#fff")
                        use s_team_preset_preview(team_presets[slot])
        hbox:
            xalign 0.5
            button at t_interactive:
                style_prefix 'sty_btn'
                padding (40, 15)
                sensitive not selected_empty
                action Function(team_preset_load, selected)
                text _("LOAD") size 50
            button at t_interactive:
                style_prefix 'sty_btn'
                padding (40, 15)
                sensitive selected is not None
                action If(selected_empty, Function(team_preset_save, selected),
                    Confirm(_("Replace this preset?"), Function(team_preset_save, selected)))
                text _("SAVE") size 50
            button at t_interactive:
                style_prefix 'sty_btn'
                padding (40, 15)
                sensitive selected is not None
                if renamed is not None: # Enter selects it too, when the mouse is on it: it closes the field
                    action Function(renaming.enter)
                elif selected is not None:
                    action SetScreenVariable('renaming', TeamPresetName(selected))
                text _("RENAME") size 50
            null width 40
            button at t_interactive:
                style_prefix 'sty_btn'
                padding (40, 15)
                action Hide('s_team_presets')
                text _("BACK") size 50

# a preset's 2 rows, the pawn row on top like on the board; the faces of the pilots on their robot
screen s_team_preset_preview(preset):
    grid TEAM_PRESET_WIDTH 2:
        for robot, pilots, light in team_preset_cells(preset):
            fixed:
                xysize (TEAM_PRESET_CELL, TEAM_PRESET_CELL)
                add Solid("#e8d0a8" if light else "#b08860")
                if robot:
                    add robot xysize (1.0, 1.0) alpha (1.0 if pilots else 0.5) # faded: an empty robot, or the KING without its pilot
                for i, pilot in enumerate(pilots[:2]): # a QUEEN can hold 2
                    add team_preset_face(pilot) xysize (32, 32) align (1.0 - i, 1.0)
