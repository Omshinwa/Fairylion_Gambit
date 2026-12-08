# SHIP (story mode), parts 1 and 2. See The ship in ai_prompt/SPECS.md.
#   - The SHIP button of the world map opens it, once ship_unlocked is True. So does the SHIP button of the
#     deployment (story mode): the deployment picks who fights, the ship where the others spend the day.
#   - Rooms are built (the "+" in their place), then extended to 2 pilots (the "+" of the built room), with TECH points.
#     Every purchase is a "+" that asks first (l_ship_buy). The pilots in the room stay in it.
#   - The ship is a cutaway: a side view of a hull that's always the same size and fills the screen.
#     Every room has its place on one of the two decks, built or not (dark: nothing is installed yet), and together
#     they fill both decks (ship_room_places): a room is as wide as its seats, so an extended room grows and its neighbors shrink.
#   - Pilots are moved like in the deployment: drag them to a room (or back to the rest space),
#     or click them, then click the room.
#   - Pilots put in a room don't fight: the deployment (s_inventory in src/CHESS/s_deployment.rpy) shows them
#     with SHIP on their icon in its reserve, last in the default sort (ship_deployment_reserve). Deploying one takes them out of
#     their room (ship_leave_to_fight); the deployment's WORLDMAP keeps them on the board, the battle waits.
#     Otherwise they stay in their room from day to day until the player moves them.
#   - Starting a battle with an empty room while some pilots neither fight nor sit in a room asks first
#     (ship_idle_warning, in l_start_battle).
#   - Each room's effect replaces the pilot's rest on the rewards screen (its RESERVE column, see ship_room_rest).
#     Then at the new day (l_new_day in src/day.rpy), roommates get +3 affinity, the ship gives 10 TECH,
#     and every robot with a RESEARCH LAB that didn't fight gives 2 more (src/robot_upgrades.rpy).
#   - Rooms: the GYM (training), the LOUNGE (rest: two pilots there may share a coffee), heavy gravity,
#     healing tank (costs more) and classroom (2 seats: a pilot who learned every skill gives all their EXP to the other).
#   - The RADAR, in the compartment under the antenna: no seat, and it does nothing yet, but once it's built
#     the radar on top of the tower lights up (ship_radar_on).
#   - The HANGAR, at the stern, holds the player's robots (ROBOTS): 6 at first, upgraded with TECH to 12, then no limit
#     (SHIP_HANGAR_CAPACITY); its picture grows with it. The United Nations sell no robot while it's full (src/un_shop.rpy).
# Not done yet: days without a battle.

default ship_unlocked = False
default TECH = 0
default SHIP_ROOMS = {} # kind -> ShipRoom
default ship_hangar_level = 0 # how many times the hangar was upgraded (SHIP_HANGAR_CAPACITY)

define SHIP_ROOM_KINDS = ['training', 'rest', 'gravity', 'healing', 'classroom', 'radar']
define SHIP_DECK_ROOMS = ['training', 'rest', 'gravity', 'healing', 'classroom'] # their order on the decks (the radar is under the antenna)
define SHIP_ROOM_NAME = {
    'training': _("GYM"),
    'rest': _("LOUNGE"),
    'gravity': _("GRAVITY ROOM"),
    'healing': _("HEALING TANK"),
    'classroom': _("CLASSROOM"),
    'radar': _("RADAR"),
}
define SHIP_ROOM_DESC = { # short: a narrow room has about 240 pixels for it
    'training': _("+1 EXP"),
    'rest': _("+2 HP instead of 1"),
    'gravity': _("+2 EXP, no rest"),
    'healing': _("Restores all HP"),
    'classroom': _("A MAX pilot teaches the other"), # MAX: learned every skill, like in the deployment's EXP sort
    'radar': _("Foresee the next fight"),
}
define SHIP_BUILD_COST = 2 # also the cost to extend a room
define SHIP_ROOM_COST = {'healing': 6, 'radar': 4} # to build or extend the rooms that cost more
define SHIP_ROOM_MAX_SIZE = 2
define SHIP_ROOM_START_SIZE = {'classroom': 2, 'radar': 0} # seats when built (otherwise 1). No seat: it can't be extended
define SHIP_HANGAR_CAPACITY = [6, 12, None] # robots the hangar holds, at each level (None: no limit)
define SHIP_HANGAR_UPGRADE_COST = [5, 10] # TECH, to go to the next level
define SHIP_HANGAR_ART = ["ship hangar small", "ship hangar medium", None] # at each level, drawn over the hull (None: the hull's own, full size)
define SHIP_COFFEE_CHANCE = 0.5 # two pilots in the lounge share a coffee (the day's report, l_ship_day)
define AFFINITY_ROOM = 3
define SHIP_TECH_PER_DAY = 10 # every new day, once the ship is unlocked

# the ship screen's layout (pixels). The hull is a side view, its stern on the left, its bow on the right:
# the picture images/ship/ship hull.webp (1536x1024), shown at SHIP_ART_ZOOM, its top-left corner at SHIP_ART_POS:
# as wide as the screen, the radar dish at its top, the ground cut off below the tracks. Everything else is drawn over it.
# A spot of the picture (x, y) is at SHIP_ART_POS + SHIP_ART_ZOOM * (x, y). In the picture, the upper deck is
# y 236-506, the lower deck 510-794, both x 320-1300; the hangar x 84-292, y 240-800; the radar dish x 770-840, y 14-95;
# the compartment under the antenna x 642-963 at its floor (y 236), 677-913 at its ceiling (y 180): its walls slant.
define SHIP_ART_ZOOM = 1.25
define SHIP_ART_POS = (0, -10)
define SHIP_DECKS = [ # x, y, width, height: where the rooms go. The lower deck stops above the rest space
    (400, 287, 1225, 333), # upper deck
    (400, 628, 1225, 333), # lower deck
]
define SHIP_ROOM_GAP = 8 # between two rooms of a deck
define SHIP_ROOM_COLOR = "#1d3a66" # a room without its picture
define SHIP_ROOM_ART_SIZE = (1100, 336) # pixels of a room's picture: the whole room box (images/ship/ship room <kind>.webp,
# and ship room empty.webp for a room not built yet). A room shows its left part, then its right edge so its frame closes:
define SHIP_ROOM_ART_EDGE = 50 # pixels of the picture
define SHIP_SEAT_BOTTOM = 34 # pixels from a room's bottom to its seats' (over its floor)
define SHIP_HANGAR_RECT = (105, 290, 260, 700) # x, y, width, height: the stern, as high as both decks
define SHIP_RADAR_RECT = (802, 217, 402, 68) # x, y, width, height: the compartment under the antenna. Its slanted walls cut
# the room's picture (images/ship/ship radar mask.png, made for this size):
define SHIP_RADAR_ART_CROP = (0, 78, 870, 152) # the part of a room's picture it shows (the radar's screen and its map table)
# the rest space, at the bottom: as tall as its rows of pilots (ship_rest_rect). Their icons are smaller than in the rooms.
define SHIP_REST_X = (160, 1600) # x, width
define SHIP_REST_BOTTOM = 1052 # above the quick menu
define SHIP_REST_ICON = 80 # pixels
define SHIP_REST_PITCH = 92 # from one pilot to the next
define SHIP_REST_PADDING = 5
define SHIP_REST_PER_ROW = 17
define SHIP_SLIDE_TIME = 0.4 # seconds the ship screen takes to slide in or out (t_ship_push)

default ship_selected = None # the pilot picked in the ship screen, before clicking where they go
default ship_coffee = None # the two pilots of the day's coffee break (ship_new_day)

init python:
    class ShipRoom(object):
        def __init__(self, kind):
            self.kind = kind
            self.size = SHIP_ROOM_START_SIZE.get(kind, 1) # how many pilots it holds
            self.pilots = []

        def has_room(self):
            return len(self.pilots) < self.size

    def ship_room_of(pilot):
        """The room the pilot is in, or None."""
        for room in SHIP_ROOMS.values():
            if pilot in room.pilots:
                return room
        return None

    def ship_build_cost(kind):
        """To build the room, or to extend it."""
        return SHIP_ROOM_COST.get(kind, SHIP_BUILD_COST)

    def ship_can_build(kind):
        """Can the player build this room now, or extend it if it's built? (enough TECH, and not at its max size yet)"""
        return TECH >= ship_build_cost(kind) and ship_next_purchase(kind) is not None

    def ship_build(kind):
        """Build a room, or build it again to extend it: one more seat."""
        global TECH
        if not ship_can_build(kind):
            return
        room = SHIP_ROOMS.get(kind)
        if room is None:
            SHIP_ROOMS[kind] = ShipRoom(kind)
        else:
            room.size += 1
        TECH -= ship_build_cost(kind)

    def ship_next_purchase(kind):
        """What the player can buy next for this room: 'build', 'extend', or None once it's at its max size
        (or if it has no seat, like the radar)."""
        room = SHIP_ROOMS.get(kind)
        if room is None:
            return 'build'
        if 0 < room.size < SHIP_ROOM_MAX_SIZE:
            return 'extend'
        return None

    def ship_assign(pilot, room):
        if not room.has_room():
            return
        ship_unassign(pilot)
        room.pilots.append(pilot)

    def ship_unassign(pilot):
        room = ship_room_of(pilot)
        if room is not None:
            room.pilots.remove(pilot)

    def ship_leave_to_fight(pilot):
        """The deployment: a pilot in a room leaves it to fight."""
        ship_unassign(pilot)

    ### MOVING PILOTS: drag them, or click them then click the room (like the deployment, src/CHESS/s_deployment.rpy)
    # Targets are drags named ('room', kind) for a room, SHIP_REST_SPACE for the rest space.
    SHIP_REST_SPACE = 'ship_rest_space'

    def ship_rest_pilots():
        """Pilots in the rest space: not in a room and not fighting today (deployed, when it's opened from the deployment)."""
        return [pilot for pilot in TEAM if not pilot.deployed and ship_room_of(pilot) is None]

    def ship_deployment_reserve():
        """The deployment's reserve (s_inventory in src/CHESS/s_deployment.rpy): every pilot, in TEAM's order
        (Pilot.sort). Pilots in a room have SHIP on their icon there, and in the default sort they come last."""
        if Pilot.sort_method == 'default':
            return sorted(TEAM, key=lambda pilot: ship_room_of(pilot) is not None) # stable: TEAM's order otherwise
        return list(TEAM)

    def ship_list_names(names):
        """'A', 'A and B', 'A, B and C'."""
        if len(names) == 1:
            return names[0]
        return __("{} and {}").format(", ".join(names[:-1]), names[-1])

    def ship_idle_warning():
        """The question l_start_battle asks before a battle, if a room that's open is empty while some pilots
        neither fight nor sit in a room. None if there's nothing to ask (or no ship: roguelite, not unlocked)."""
        if rogue or not ship_unlocked:
            return None
        empty_rooms = [room for room in SHIP_ROOMS.values() if room.has_room() and not room.pilots]
        idle_pilots = ship_rest_pilots()
        if not empty_rooms or not idle_pilots:
            return None
        rooms_text = __("{} is empty") if len(empty_rooms) == 1 else __("{} are empty")
        pilots_text = __("{} is idle") if len(idle_pilots) == 1 else __("{} are idle")
        return __("{}, start anyway?").format(__("{} and {}").format(
            rooms_text.format(ship_list_names([__(SHIP_ROOM_NAME[room.kind]) for room in empty_rooms])),
            pilots_text.format(ship_list_names([pilot.name for pilot in idle_pilots]))))

    def ship_target(drag_name):
        """The ShipRoom a target drag stands for, or None for the rest space."""
        if drag_name == SHIP_REST_SPACE:
            return None
        return SHIP_ROOMS[drag_name[1]]

    def ship_can_move(pilot, room):
        """Can the pilot go to this room (None: the rest space)?"""
        if room is None:
            return ship_room_of(pilot) is not None
        return ship_room_of(pilot) is not room and room.has_room()

    def ship_move(pilot, room):
        """Move the pilot to the room (None: the rest space). True if they moved."""
        if not ship_can_move(pilot, room):
            return False
        if room is None:
            ship_unassign(pilot)
        else:
            ship_assign(pilot, room)
        renpy.play("sound/board/tank.wav", channel='sound')
        return True

    def ship_drop_allowable(drop, drags):
        # only the rooms the dragged pilot can go to light up and take the drop
        return ship_can_move(drags[0].drag_name, ship_target(drop.drag_name))

    def ship_pilot_clicked(drag):
        """Click a pilot to pick them (again to drop them)."""
        global ship_selected
        pilot = drag.drag_name
        if ship_selected is pilot:
            ship_selected = None
            renpy.play("sound/board/cancel.wav", channel='audio')
        else:
            ship_selected = pilot
            renpy.play("sound/board/select.wav", channel='audio')
        renpy.restart_interaction()

    def ship_target_clicked(drag):
        """Click a room (or the rest space) after picking a pilot: they go there."""
        global ship_selected
        if ship_selected is None:
            return
        room = ship_target(drag.drag_name)
        if ship_move(ship_selected, room) or room is None: # a click in the rest space also drops the pick
            ship_selected = None
        renpy.restart_interaction()

    def ship_pilot_dragging(drags):
        global ship_selected
        if ship_selected is not drags[0].drag_name: # picked while dragged: the rooms they can go to light up
            ship_selected = drags[0].drag_name
            renpy.restart_interaction()

    def ship_pilot_dragged(drags, drop):
        global ship_selected
        drag = drags[0]
        moved = drop is not None and ship_move(drag.drag_name, ship_target(drop.drag_name))
        if moved:
            ship_selected = None
        # back to its place: if it moved, the screen places it in its new seat
        drag.snap(int(drag.start_x), int(drag.start_y), delay=0 if moved else 0.1)
        renpy.restart_interaction()

    ### LAYOUT
    def ship_room_cells(kind):
        """How much of its deck a room takes: its seats, or the seats it'll have once built."""
        room = SHIP_ROOMS.get(kind)
        return room.size if room is not None else SHIP_ROOM_START_SIZE.get(kind, 1)

    def ship_room_places():
        """Every room of the decks, built or not, and where the screen draws it: [(kind, (x, y), (width, height))].
        The first half of SHIP_DECK_ROOMS (the odd one too) is on the upper deck, the others on the lower one,
        in this order from the stern. They fill their deck, each as wide as its cells (ship_room_cells)."""
        upper = (len(SHIP_DECK_ROOMS) + 1) // 2
        places = []
        for (x, y, width, height), kinds in zip(SHIP_DECKS, (SHIP_DECK_ROOMS[:upper], SHIP_DECK_ROOMS[upper:])):
            cells = [ship_room_cells(kind) for kind in kinds]
            free = width - SHIP_ROOM_GAP * (len(kinds) - 1) # the rooms share what the gaps leave
            done = 0
            for k, kind in enumerate(kinds):
                left = x + free * done // sum(cells) + k * SHIP_ROOM_GAP
                done += cells[k]
                right = x + free * done // sum(cells) + k * SHIP_ROOM_GAP
                places.append((kind, (left, y), (right - left, height)))
        return places

    def ship_seat_offset(seat, room, size):
        """Top-left corner of a room's seat `seat` (110 pixels, a pilot's 100 and a margin), from the room's corner:
        the room drawn at this size is cut into one part per seat, each seat at the bottom of its part, in its middle."""
        return (size[0] * (2 * seat + 1) // (2 * room.size) - 55, size[1] - SHIP_SEAT_BOTTOM - 110)

    def ship_seat_pos(xy, seat, room, size):
        """Top-left corner of a pilot sitting in seat `seat` of the room drawn at xy."""
        x, y = ship_seat_offset(seat, room, size)
        return (xy[0] + x + 5, xy[1] + y + 5)

    def ship_rest_pos(index, count):
        """Top-left corner of the pilot number `index` of the rest space, which holds `count` pilots."""
        row, column = index // SHIP_REST_PER_ROW, index % SHIP_REST_PER_ROW
        in_row = min(SHIP_REST_PER_ROW, count - row * SHIP_REST_PER_ROW)
        x, y, width, height = ship_rest_rect(count)
        x0 = x + (width - (in_row * SHIP_REST_PITCH - (SHIP_REST_PITCH - SHIP_REST_ICON))) // 2 # the row, centered
        return (x0 + column * SHIP_REST_PITCH, y + SHIP_REST_PADDING + row * SHIP_REST_PITCH)

    def ship_rest_rect(count):
        """The rest space, for `count` pilots: (x, y, width, height). One row at least, so there's a place to drop them."""
        rows = max(1, (count + SHIP_REST_PER_ROW - 1) // SHIP_REST_PER_ROW)
        height = rows * SHIP_REST_PITCH - (SHIP_REST_PITCH - SHIP_REST_ICON) + 2 * SHIP_REST_PADDING
        return (SHIP_REST_X[0], SHIP_REST_BOTTOM - height, SHIP_REST_X[1], height)

    def ship_room_art(name, size):
        """A room's picture (the whole room box, SHIP_ROOM_ART_SIZE) for its place in the hull: as tall as it,
        its left part, then its right edge (SHIP_ROOM_ART_EDGE) so its frame closes. Stretched if the place is wider
        than the whole picture. Plain SHIP_ROOM_COLOR if there's no such picture."""
        if not renpy.has_image(name):
            return Solid(SHIP_ROOM_COLOR, xysize=size)
        art_width, art_height = SHIP_ROOM_ART_SIZE
        zoom = float(size[1]) / art_height
        if size[0] >= art_width * zoom:
            return Transform(name, xysize=size)
        left = int(size[0] / zoom) + 1 # under the edge too: it fades in over its left part (ship edge fade.png), no seam
        edge = Crop((art_width - SHIP_ROOM_ART_EDGE, 0, SHIP_ROOM_ART_EDGE, art_height), name)
        edge = AlphaMask(edge, Transform("ship edge fade", xysize=(SHIP_ROOM_ART_EDGE, art_height)))
        return Fixed(
            Transform(Crop((0, 0, left, art_height), name), zoom=zoom),
            Transform(edge, zoom=zoom, xpos=size[0], xanchor=1.0),
            xysize=size)

    def ship_room_child(room, color, size):
        """A room's picture and seats (the room is a drag the pilots are dropped on).
        A color other than SHIP_ROOM_COLOR (the picked pilot can go there, ...) tints it."""
        children = [ship_room_art("ship room " + room.kind, size)]
        if color != SHIP_ROOM_COLOR:
            children.append(Transform(Solid(color), alpha=0.45))
        for seat in range(room.size):
            x, y = ship_seat_offset(seat, room, size)
            children.append(Solid("#fff1", xysize=(110, 110), pos=(x, y)))
        return Fixed(*children, xysize=size)

    def ship_radar_on():
        """The radar on top of the tower turns on once the radar is built."""
        return 'radar' in SHIP_ROOMS

    def ship_radar_art(name):
        """A room's picture (SHIP_ROOM_ART_SIZE) in the compartment under the antenna: its part SHIP_RADAR_ART_CROP,
        cut by the compartment's slanted walls."""
        x, y, width, height = SHIP_RADAR_ART_CROP
        size = SHIP_RADAR_RECT[2:]
        art = Transform(Crop((x, y, width, height), name), xysize=size) if renpy.has_image(name) else Solid(SHIP_ROOM_COLOR, xysize=size)
        return AlphaMask(art, Transform("ship radar mask", xysize=size))

    ### THE HANGAR: it holds the player's robots
    def ship_hangar_capacity():
        """How many robots the hangar holds (None: no limit)."""
        return SHIP_HANGAR_CAPACITY[ship_hangar_level]

    def ship_hangar_full():
        """Story mode: no room for one more robot (the roguelite has no hangar)."""
        capacity = ship_hangar_capacity()
        return not rogue and capacity is not None and len(ROBOTS) >= capacity

    def ship_hangar_upgrade_cost():
        """TECH to upgrade the hangar, or None once it has no limit."""
        if ship_hangar_level >= len(SHIP_HANGAR_UPGRADE_COST):
            return None
        return SHIP_HANGAR_UPGRADE_COST[ship_hangar_level]

    def ship_can_upgrade_hangar():
        cost = ship_hangar_upgrade_cost()
        return cost is not None and TECH >= cost

    def ship_upgrade_hangar():
        global TECH, ship_hangar_level
        if not ship_can_upgrade_hangar():
            return
        TECH -= ship_hangar_upgrade_cost()
        ship_hangar_level += 1

    def ship_room_rest(pilot):
        """The day's rest of a pilot in a ship room, instead of pilot.rest(): given by the rewards screen
        (l_battle_rewards in src/battle_rewards.rpy), which shows them in its RESERVE column. True if they gained something."""
        room = ship_room_of(pilot)
        xp, health = pilot.xp, pilot.health
        if room.kind == 'training':
            pilot.increase_xp(1)
            pilot.rest()
        elif room.kind == 'rest':
            pilot.health = min(pilot.max_health, pilot.health + pilot.rest_gain() + 1)
        elif room.kind == 'gravity':
            pilot.increase_xp(2)
        elif room.kind == 'healing':
            pilot.health = pilot.max_health
        elif room.kind == 'classroom':
            pilot.rest()
            teacher = ship_classroom_teacher(room)
            if teacher is not None and teacher is not pilot: # the student gets all the teacher's EXP
                pilot.increase_xp(teacher.xp)
                teacher.xp = 0
        return pilot.xp != xp or pilot.health != health

    def ship_classroom_teacher(room):
        """The classroom's teacher: a pilot who learned every skill (MAX), with a student who still has skills to learn."""
        if len(room.pilots) != 2:
            return None
        for teacher, student in (room.pilots, room.pilots[::-1]):
            if not teacher.skills['can_learn'] and student.skills['can_learn'] and teacher.xp:
                return teacher
        return None

    def ship_coffee_label(a, b):
        """Write a label with this name for two pilots' coffee break in the lounge (ids in alphabetical order)."""
        return 'l_coffee_{}_{}'.format(*sorted((a.id, b.id)))

    def ship_new_day():
        """A new day (l_new_day), after the rewards gave the rooms' effects: roommates' affinity, TECH. Returns the report's lines."""
        global TECH, ship_coffee
        report = []
        ship_coffee = None
        for room in SHIP_ROOMS.values():
            room.pilots = [pilot for pilot in room.pilots if pilot in TEAM] # the dead and departed leave
            if room.kind == 'rest' and len(room.pilots) == 2 and renpy.random.random() < SHIP_COFFEE_CHANCE:
                ship_coffee = tuple(room.pilots) # l_ship_day plays their coffee break
                report.append(__("{} and {} shared a coffee in the lounge.").format(room.pilots[0].name, room.pilots[1].name))
            for i in range(len(room.pilots)):
                for j in range(i + 1, len(room.pilots)):
                    add_affinity(room.pilots[i], room.pilots[j], AFFINITY_ROOM) # see src/affinity.rpy
                    report.append(__("{} and {} shared a room: +{} affinity").format(room.pilots[i].name, room.pilots[j].name, AFFINITY_ROOM))
        # robots with a RESEARCH LAB that didn't fight (src/robot_upgrades.rpy)
        lab_tech = ROBOT_UPGRADE_TECH * len([robot for robot in ROBOTS if not robot.deployed and robot_has_upgrade(robot, 'tech')])
        TECH += SHIP_TECH_PER_DAY + lab_tech
        if lab_tech:
            report.append(__("+{} TECH: {} a day, {} from the RESEARCH LABS of robots that didn't fight. TECH: {}").format(SHIP_TECH_PER_DAY + lab_tech, SHIP_TECH_PER_DAY, lab_tech, TECH))
        else:
            report.append(__("+{} TECH. TECH: {}").format(SHIP_TECH_PER_DAY, TECH))
        for robot in ROBOTS:
            robot.deployed = False
        return report

label l_ship:
    play sound 'sound/misc/plop.wav'
    $ renpy.layer_at_list([t_blur], layer="master")
    $ renpy.retain_after_load() # a save made while the ship is open keeps the pilots moved in it
    $ ship_selected = None
    # the ship comes from the right and pushes the deployment (or the world map) out to the left
    call screen s_ship(_with_none=False) with t_ship_push(1)
    # a "+" returns ('build', kind), ('extend', kind) or ('hangar', None): asked and paid here, then the ship opens again.
    # Each call screen is a rollback checkpoint, so Back undoes the purchases one by one
    # (bought inside the screen, Back undid them all and left the ship)
    while isinstance(_return, tuple):
        call l_ship_buy(*_return)
        $ renpy.retain_after_load() # each checkpoint ends it
        call screen s_ship(_with_none=False)
    $ ship_selected = None
    $ remove_blur_master()
    # back: the deployment comes from the left and pushes the ship out to the right.
    # _with_none=False above keeps the ship's last frame as the scene this transition starts from.
    with t_ship_push(-1)
    return

# a "+": it asks first, like learning a pilot's skill (l_try_to_learn in src/PILOT_SKILLS.rpy). purchase: 'build' or
# 'extend' a room (kind), or upgrade the 'hangar'. The ship stays under the question (the say and choice screens are above it).
label l_ship_buy(purchase, kind=None):
    show screen s_ship_behind
    if purchase == 'hangar':
        $ ship_cost = ship_hangar_upgrade_cost()
        $ ship_capacity = SHIP_HANGAR_CAPACITY[ship_hangar_level + 1]
        if TECH < ship_cost:
            "Not enough TECH. The ship has [TECH] TECH, upgrading the HANGAR requires [ship_cost] TECH."
        elif ship_capacity is None:
            menu:
                "Upgrade the HANGAR for [ship_cost] TECH? It will hold any number of robots."
                "Yes":
                    $ ship_upgrade_hangar()
                "No":
                    pass
        else:
            menu:
                "Upgrade the HANGAR for [ship_cost] TECH? It will hold [ship_capacity] robots."
                "Yes":
                    $ ship_upgrade_hangar()
                "No":
                    pass
    else:
        $ ship_room_name = __(SHIP_ROOM_NAME[kind])
        $ ship_cost = ship_build_cost(kind)
        if purchase == 'extend':
            if TECH < ship_cost:
                "Not enough TECH. The ship has [TECH] TECH, extending the [ship_room_name] requires [ship_cost] TECH."
            else:
                menu:
                    "Extend the [ship_room_name] for [ship_cost] TECH? It will hold one more pilot."
                    "Yes":
                        $ ship_build(kind)
                    "No":
                        pass
        else:
            if TECH < ship_cost:
                "Not enough TECH. The ship has [TECH] TECH, building the [ship_room_name] requires [ship_cost] TECH."
            else:
                menu:
                    "Build the [ship_room_name] for [ship_cost] TECH?"
                    "Yes":
                        $ ship_build(kind)
                    "No":
                        pass
    hide screen s_ship_behind
    return

# the ship under l_ship_buy's question: seen, but nothing in it takes a click (a "+" clicked there ended the question),
# and nothing under it either (modal)
screen s_ship_behind():
    modal True
    zorder 1
    fixed at Transform(events=False):
        use s_ship

# a transition (ATL: Ren'Py gives the old and new scenes): the new scene comes from the right (direction 1)
# or from the left (-1), and pushes the old one out on the other side
transform t_ship_push(direction, old_widget=None, new_widget=None):
    delay SHIP_SLIDE_TIME
    contains:
        old_widget
        events False
        xoffset 0
        easein SHIP_SLIDE_TIME xoffset -direction * config.screen_width
    contains:
        new_widget
        xoffset direction * config.screen_width
        easein SHIP_SLIDE_TIME xoffset 0

transform t_ship_vertical_text: # read from top to bottom (style_3d_big_txt_vertical puts its shadow under it)
    rotate 90
    rotate_pad False

# called by l_new_day
label l_ship_day:
    $ ship_report = ship_new_day()
    call screen s_ship_report(ship_report) with Dissolve(0.2)
    if ship_coffee and renpy.has_label(ship_coffee_label(*ship_coffee)): # their talk over a coffee, if it's written
        call expression ship_coffee_label(*ship_coffee)
    return

screen s_ship_report(lines):
    modal True
    zorder 1
    add "#000b"
    frame:
        style 'empty'
        background Solid("#0a1830")
        padding (60, 40)
        align (0.5, 0.5)
        vbox:
            spacing 12
            text _("SHIP") style 'style_purple_text' font "Venus+Plomb.otf" kerning 25 xalign 0.5
            for line in lines:
                text line style 'style_big_white_text' size 34 textalign 0.0
    button: # click anywhere to continue
        action Return()

# THE SHIP: every room in its place on the decks (dark, with its "+" to build it, until it's built), and the rest space
# (pilots not in a room, not fighting), all drawn over the hull's picture, which fills the screen.
# The pilots are drags, like the deployment's reserve: drag one to a room (or back to the rest space),
# or click it, then click where it goes. The built rooms and the rest space are the drop targets.
screen s_ship():
    modal True
    zorder 1
    default hovered_pilot = None # the pilot under the mouse, lit like a button (s_ship_pilot)
    add Solid("#0a1830")
    button: # a click in the void drops the pick
        style 'empty'
        xysize (1.0, 1.0)
        action SetVariable('ship_selected', None)

    use s_ship_hull # its picture, under everything else
    use s_ship_hangar
    use s_ship_radar

    $ places = ship_room_places()
    $ rest_pilots = ship_rest_pilots()
    $ picked = ship_selected
    $ rest_x, rest_y, rest_w, rest_h = ship_rest_rect(len(rest_pilots))

    for kind, xy, size in places:
        if kind not in SHIP_ROOMS: # dark, nothing is installed yet. Under the pilots: one dragged over it stays in sight
            add ship_room_art("ship room empty", size) pos xy

    draggroup:
        # the drop targets: rooms (brighter when the picked pilot can go there) and the rest space
        for kind, xy, size index kind in places:
            if kind in SHIP_ROOMS:
                $ room = SHIP_ROOMS[kind]
                $ can_go = picked is not None and ship_can_move(picked, room)
                drag:
                    drag_name ('room', kind)
                    draggable False
                    droppable True
                    drop_allowable ship_drop_allowable
                    pos xy
                    clicked ship_target_clicked
                    idle_child ship_room_child(room, "#2b5596" if can_go else SHIP_ROOM_COLOR, size)
                    hover_child ship_room_child(room, "#3a6cb5" if can_go else SHIP_ROOM_COLOR, size)
                    selected_idle_child ship_room_child(room, COLOR_HIGHLIGHT(), size)
                    selected_hover_child ship_room_child(room, COLOR_HIGHLIGHT(), size)

        $ rest_size = (rest_w, rest_h)
        $ can_go = picked is not None and ship_can_move(picked, None)
        drag: # dark, so the pilots show over the hull
            drag_name SHIP_REST_SPACE
            draggable False
            droppable True
            drop_allowable ship_drop_allowable
            pos (rest_x, rest_y)
            clicked ship_target_clicked
            idle_child Solid("#1d3a66d0" if can_go else "#06101fb0", xysize=rest_size)
            hover_child Solid("#2b5596d0" if can_go else "#06101fb0", xysize=rest_size)
            selected_idle_child Solid(COLOR_HIGHLIGHT(), xysize=rest_size)
            selected_hover_child Solid(COLOR_HIGHLIGHT(), xysize=rest_size)

        # the pilots
        for kind, xy, size index kind in places:
            if kind in SHIP_ROOMS:
                for seat, pilot index pilot.id in enumerate(SHIP_ROOMS[kind].pilots):
                    use s_ship_pilot(pilot, ship_seat_pos(xy, seat, SHIP_ROOMS[kind], size), picked, hovered_pilot is pilot)
        for k, pilot index pilot.id in enumerate(rest_pilots):
            use s_ship_pilot(pilot, ship_rest_pos(k, len(rest_pilots)), picked, hovered_pilot is pilot, SHIP_REST_ICON)

    # names and "+" on top of the rooms (they're not drop targets: the room under them is)
    for kind, xy, size in places:
        use s_ship_room_text(kind, xy, size, kind in SHIP_ROOMS)

    text _("TECH: [TECH]") style 'style_3d_big_txt' pos (40, 25)
    text _("SHIP") style 'style_purple_text' font "Venus+Plomb.otf" kerning 25 xanchor 1.0 xpos 1880 ypos 20 # in the sky, right of the radar

    button at t_interactive: # RETURN: a column over the stern, as high as the decks
        pos (8, SHIP_DECKS[0][1])
        xysize (90, SHIP_DECKS[1][1] + SHIP_DECKS[1][3] - SHIP_DECKS[0][1])
        background Solid("#06101fa0")
        hover_background Solid("#1d3a66d0")
        action Return()
        text _("RETURN") style 'style_3d_big_txt_vertical' align (0.5, 0.5) at t_ship_vertical_text

    use s_ship_tooltip # last: on top of everything

# what the "+" of a room under the mouse does, next to it
screen s_ship_tooltip():
    $ tip = GetTooltip('s_ship') # its own only: the deployment under it has tooltips that aren't text (a square's number)
    if tip:
        nearrect:
            focus "tooltip"
            frame:
                style 'empty'
                xalign 0.5
                background Solid("#000d")
                padding (14, 8)
                text tip style 'style_big_white_text' size 26 color "#cde"

# lit: the mouse is over them. A drag gets no hover event (t_interactive), so the ship remembers who's under the mouse
screen s_ship_pilot(pilot, xy, picked, lit, icon=100): # icon: its size in pixels
    drag:
        drag_name pilot
        pos xy
        xysize (icon, icon)
        droppable False
        mouse_drop True # dropped on the room under the mouse
        clicked ship_pilot_clicked
        dragging ship_pilot_dragging
        dragged ship_pilot_dragged
        hovered SetScreenVariable('hovered_pilot', pilot) # s_ship's
        unhovered SetScreenVariable('hovered_pilot', None)
        fixed: # the deployment's icon (src/PILOT_screen.rpy), made for 100 pixels: scaled, its numbers too
            xysize (100, 100)
            at Transform(zoom=icon / 100.0)
            fixed:
                if lit:
                    at t_interactive_hovered # src/styles.rpy
                use s_pilot_icon(pilot, picked=(picked is pilot))

# the rooms' names and what they do, in the middle of the room's top: quieter than the buttons (FONT_title),
# the description in the dialogues' font
style ship_room_name is text:
    font "FONT_bold"
    size 30
    kerning 2
    color "#eef4ff"
    outlines [(3, "#000d", 0, 0)]
    xalign 0.5
    textalign 0.5
style ship_room_desc is ship_room_name:
    font "fonts/Compagnon-Medium.otf"
    size 25
    kerning 0
    color "#d2e4f8"

# a room's name and what it does, at its top, and its "+". Not built yet (its place is dark, s_ship draws it): dimmer,
# and the "+" in its middle builds it. Built: the "+" on its right extends it (one more seat), until its max size.
screen s_ship_room_text(kind, xy, size, built=True):
    vbox:
        spacing -10
        pos (xy[0] + 16, xy[1] + 25)
        xsize size[0] - 32
        text __(SHIP_ROOM_NAME[kind]) style 'ship_room_name' color ("#eef4ff" if built else "#8fa3bf")
        text __(SHIP_ROOM_DESC[kind]) style 'ship_room_desc' color ("#d2e4f8" if built else "#a9bcd6")
    if not built:
        use s_ship_plus('build', kind, (xy[0] + size[0] // 2, xy[1] + size[1] * 3 // 5), (0.5, 0.5))
    elif ship_next_purchase(kind) == 'extend':
        use s_ship_plus('extend', kind, (xy[0] + size[0] - 20, xy[1] + size[1] // 2 - 20), (1.0, 0.5))

# a "+": something to buy for the ship. It doesn't buy it: l_ship asks first (l_ship_buy), then pays.
# Its tooltip says what it gives and what it costs; its alt text names it (the tests click it by that name).
screen s_ship_plus(purchase, kind, xy, anchor, size=80):
    if purchase == 'hangar':
        $ next_capacity = SHIP_HANGAR_CAPACITY[ship_hangar_level + 1]
        $ tip = (_("UPGRADE: {} robots ({} TECH)").format(next_capacity, ship_hangar_upgrade_cost()) if next_capacity is not None
            else _("UPGRADE: no limit ({} TECH)").format(ship_hangar_upgrade_cost()))
        $ name = _("Upgrade the HANGAR")
    elif purchase == 'extend':
        $ tip = _("EXTEND: one more pilot ({} TECH)").format(ship_build_cost(kind))
        $ name = _("Extend the {}").format(__(SHIP_ROOM_NAME[kind]))
    else:
        $ tip = _("BUILD ({} TECH)").format(ship_build_cost(kind))
        $ name = _("Build the {}").format(__(SHIP_ROOM_NAME[kind]))
    textbutton "+" at t_interactive:
        style 'empty'
        xysize (size, size)
        anchor anchor
        pos xy
        background Solid("#06101fb0")
        hover_background Solid("#2b5596d0")
        text_style 'style_3d_big_txt'
        text_size size * 7 // 8
        text_xalign 0.5
        text_yalign 0.5
        alt name
        tooltip tip
        action Return((purchase, kind))

# THE HULL: its picture, as wide as the screen; the rooms are drawn over its decks. The hangar takes the stern.
screen s_ship_hull():
    add "ship hull" zoom SHIP_ART_ZOOM pos SHIP_ART_POS
    if ship_radar_on(): # the same picture, but only the radar on top of the tower: lit, scanning
        add "ship radar on" zoom SHIP_ART_ZOOM pos SHIP_ART_POS
    $ hangar_art = SHIP_HANGAR_ART[ship_hangar_level]
    if hangar_art is not None: # a smaller hangar, before its last upgrade: the same picture, only its stern (the top sealed)
        add hangar_art zoom SHIP_ART_ZOOM pos SHIP_ART_POS

# THE HANGAR, at the stern: how many robots it holds, and its "+" to upgrade it (asked and paid by l_ship, like the rooms)
screen s_ship_hangar():
    $ hx, hy, hw, hh = SHIP_HANGAR_RECT
    $ capacity = ship_hangar_capacity()
    $ cost = ship_hangar_upgrade_cost()
    vbox:
        pos (hx, hy + 14)
        xsize hw
        spacing 2
        text _("HANGAR") style 'ship_room_name'
        if capacity is None:
            text _("{} ROBOTS, no limit").format(len(ROBOTS)) style 'ship_room_desc'
        else:
            text _("ROBOTS: {}/{}").format(len(ROBOTS), capacity) style 'ship_room_desc' color ("#ffb4a0" if ship_hangar_full() else "#d2e4f8")
    if cost is not None:
        use s_ship_plus('hangar', None, (hx + hw // 2, hy + hh // 2), (0.5, 0.5))

# THE RADAR, in the compartment under the antenna: no seat, nothing to drop there. Built, the radar on top lights up
# (s_ship_hull); it does nothing else yet.
screen s_ship_radar():
    $ x, y, width, height = SHIP_RADAR_RECT
    $ built = 'radar' in SHIP_ROOMS
    fixed:
        pos (x, y)
        xysize (width, height)
        add ship_radar_art("ship room radar" if built else "ship room empty")
        if built:
            text __(SHIP_ROOM_NAME['radar']) style 'ship_room_name' size 26 ypos 4
        else: # dark, its name and a smaller "+" side by side: the compartment is low
            text __(SHIP_ROOM_NAME['radar']) style 'ship_room_name' size 26 color "#8fa3bf" xanchor 0.5 xpos width // 2 - 36 yalign 0.5
            use s_ship_plus('build', 'radar', (width // 2 + 50, height // 2 + 2), (0.0, 0.5), 54)

# the RESERVE column of the rewards screen (s_result_screen_mini in src/roguelike_events.rpy), for a pilot in a room
screen s_result_room_gains(pilot, room, state, original_health, original_xp):
    $ xp_gain = pilot.xp - original_xp.get(pilot, pilot.xp)
    $ health_gain = pilot.health - original_health.get(pilot, pilot.health)
    vbox: # compact: the card has 140 pixels for the room, the stat and up to two gains
        spacing -4
        text __(SHIP_ROOM_NAME[room.kind]) style 'style_big_white_text' size 22 color "#8cf"
        if room.kind in ('training', 'classroom'): # they change both (ship_room_rest)
            hbox:
                spacing 12
                text _("HP: [pilot.health]/[pilot.max_health]") style 'style_big_white_text' size 34 color ("#ffa" if health_gain else "#fff")
                text _("EXP: [pilot.xp]") style 'style_big_white_text' size 34 color ("#ffa" if xp_gain else "#fff")
        elif room.kind == 'gravity':
            text _("EXP: [pilot.xp]") xalign 0.0 style 'style_big_white_text' size 34 color ("#ffa" if xp_gain else "#fff")
        else:
            text _("HP: [pilot.health]/[pilot.max_health]") xalign 0.0 style 'style_big_white_text' size 34 color ("#ffa" if health_gain else "#fff")
        if state >= 1 and (xp_gain or health_gain): # one line: a second one would run under the next row
            $ gains = [__("{:+d} EXP").format(xp_gain)] if xp_gain else [] # a teacher of the classroom loses theirs
            $ gains += [__("{:+d} HP").format(health_gain)] if health_gain else []
            text "> " + ", ".join(gains) xalign 0.0 font "fonts/Compagnon-Medium.otf" style 'style_big_white_text' size 24 at t_emphazise_text
