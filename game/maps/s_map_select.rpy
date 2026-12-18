init python:
    def reset_board(fen=None, **kwargs):
        """A new board (kwargs go to Chess_control), with TEAM and ROBOTS all back in the reserve, sorted."""
        global chess
        chess = Chess_control(**kwargs)
        if fen:
            chess.set_fen(fen)
        board_unlink_pilots()
        for pilot in TEAM:
            pilot.deployed = False
        for robot in ROBOTS:
            robot.engine = chess # this battle's board, not the last one's: a robot's moves depend on the board's width
            robot.pilot = None
            robot.deployed = False
            robot.pos = None
            robot.fen = DEFAULT_ROBOT[robot.type]
            robot.color = 2 if robot.type == '#' else 0 # like in story_new_robot
            robot.setup_piece()
        Pilot.sort(TEAM, 'default')
        ROBOTS.sort(key=lambda element: (-element.value, element.fen == 'n'))

    def board_unlink_pilots():
        """The say screen shows the cockpit mugshot of a character still linked to a piece: on the map, nobody is.
        The deployment's WORLDMAP shows the map over its board and unlinks them, its flag links them back (s_map_over_battle)."""
        for pilot_id in character.PILOTLIST:
            char = getattr(character, pilot_id, None)
            if hasattr(char, 'char_on_battlefield'):
                del char.char_on_battlefield

label l_map_select:
    $ g.items['undo'] += 3
    $ chess = Chess_control() # not reset_board(): the day's rewards need to know who fought (pilot.deployed)
    $ board_unlink_pilots()
    if story_random_part(): # the written maps are over: random battles (src/story_battles.rpy) and the ship
        $ ship_unlocked = True
    scene onlayer screens
    scene
    $ world_map_open() # the camera starts on the cleared map's spot, see src/world_map.rpy
    show screen s_map_select
    if rewards_pending: # the day's rewards come first: show them with the map, so the map doesn't flash before them
        show screen s_result_screen
    with dissolve_fast
    call l_new_day # see src/day.rpy
    $ world_map_move_camera() # then it pans to the next map's spot

    label .loop:
    call screen s_pauseScreen(hard_stop=True)
    jump .loop

label l_set_level:
    $ g.progress = int(renpy.input(prompt='g.progress (in base 100), current: [g.progress]'))
    $ world_map_camera_at = g.progress # no pan, see src/world_map.rpy
    $ renpy.set_screen_variable('current_chapter', str(g.progress//100), screen='s_map_select', layer='master')
    $ renpy.set_screen_variable('current_mission',  str(g.progress%100), screen='s_map_select', layer='master')
    return

# The deployment's WORLDMAP (s_formation_menu in src/formations.rpy) shows the world map over its battlefield, which waits
# under it: its board, robots and pilots as they were. The flag hides the map, the battle doesn't start again.
# No PREPARATION meanwhile: its menu makes its own board (the deployment's FORMATIONS does what it does).
screen s_map_over_battle():
    layer 'master'
    modal True # the battlefield under it can't be clicked
    add Solid('#000') # the map may not fill the screen
    use s_map_select(over_battle=True)

screen s_map_select(over_battle=False):
    layer 'master'
    # check team / robots

    default current_chapter = str(g.progress//100)
    default current_mission = str(g.progress%100)

    # the map, zoomed in on the route of the story maps, or the whole world (src/world_map.rpy)
    $ zoom = world_map_zoom()
    $ progress = int(current_chapter) * 100 + int(current_mission)
    $ random_battle = story_random_part(progress) # the written maps are over (src/story_battles.rpy)
    $ spot = world_map_spot(progress)
    $ route = [] if random_battle else world_map_route(progress) # the cleared spots of the chapter, then this one
    fixed at t_world_map_camera:
        xysize (int(WORLD_MAP_SIZE[0] * zoom), int(WORLD_MAP_SIZE[1] * zoom))
        add Transform('map', zoom=zoom)
        for x, y in world_map_road(route, zoom):
            add 'images/overworld/path_dot.svg' pos (x, y) anchor (0.5, 0.5)
        for x, y in route[:-1]:
            add 'images/overworld/spot.svg' pos (int(x * zoom), int(y * zoom)) anchor (0.5, 0.5)

        button at t_interactive: # the next map
            id 'world_map_flag'
            pos (int(spot[0] * zoom), int(spot[1] * zoom))
            xysize 200,200
            anchor 0.5,0.5
            if zoom > 1:
                add 'images/overworld/spot_ring.svg' at t_world_spot_pulse
                add 'images/overworld/spot_current.svg' align (0.5, 0.5)
            add 'flag' at t_world_map_flag # pops up once the camera is on the spot
            if over_battle: # the battle under it, as it was; the pilots get their cockpit back (src/debug.rpy)
                action Play('audio', 'sound/UI/enter_142.wav'), Function(set_char_on_battlefield), Hide('s_map_over_battle', dissolve)
            else:
                action Function(update_local_checkpoint_and_autosave), Play('audio', 'sound/UI/enter_142.wav'), Jump(STORY_BATTLE_LABEL if random_battle else 'l_map_'+current_chapter+'_'+current_mission)

        if un_shop_open(): # the United Nations sell CHESSMEN and upgrades, see src/un_shop.rpy
            button at t_interactive:
                pos (int(490 * zoom), int(600 * zoom)) # on their country, the big blue one
                anchor (0.5, 0.5)
                action Call('l_un_shop')
                vbox:
                    text name('The united nations').upper() style 'style_3d_big_txt' size 40 xalign 0.5
                    fixed:
                        xalign 0.5
                        fit_first True
                        use s_money(30)

    button at t_interactive:
        if random_battle:
            text _('RANDOM BATTLE') style 'style_3d_big_txt' pos 20,20
        else:
            text 'MISSION [current_chapter]-[current_mission]' style 'style_3d_big_txt' pos 20,20
        if config.developer:
            action Call('l_set_level')

    if TEAM:
        vbox:
            align (1.0, 0.0)
            offset (-20, 20)
            spacing 10
            button at t_interactive: # the RESERVE: the pilots and their HP, see src/reserve.rpy
                xalign 1.0
                action Call('l_reserve')
                text _('RESERVE') style 'style_3d_big_txt'
            if talks_available(): # two pilots can talk, see src/talks.rpy
                button at t_interactive:
                    xalign 1.0
                    action Call('l_reserve', 'relationships')
                    text _('TALK') style 'style_3d_big_txt' size 40 at t_talk_pulse
            if ship_unlocked: # rooms and TECH, see src/ship.rpy
                button at t_interactive:
                    xalign 1.0
                    action Call('l_ship')
                    text _('SHIP') style 'style_3d_big_txt'
                if not over_battle:
                    button at t_interactive: # the formations, quick-loaded in the deployment, see src/formations.rpy
                        id 'world_map_preparation'
                        xalign 1.0
                        action Call('l_formations')
                        text _('PREPARATION') style 'style_3d_big_txt'


    add 'i_clouds_loop'

    if zoom > 1: # click and drag the zoomed map to look around (the whole world map fits the screen)
        add world_map_dragger


image i_clouds_loop:
    Transform("overworld/cloud.webp", zoom=2)
    blend "add"
    xpan 0.0 ypan 0.0
    linear 60.0 xpan -1080.0 ypan 360.0
    repeat

image flag:
    "flag_1"
    pause 0.15
    "flag_2"
    pause 0.15
    "flag_3"
    pause 0.15
    "flag_4"
    pause 0.15
    repeat