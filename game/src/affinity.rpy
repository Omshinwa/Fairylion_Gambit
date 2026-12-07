# TODO the relationship tab also has unused code that displays it like a table (redundant), remove it if you keep the pyramid display

# AFFINITY
# Every pair of characters has an affinity. Lelouch's affinity with a pilot is that pilot's
# Trust (pilot.trust, see src/loyalty.rpy), so both go through the same functions here.
# Story mode only: roguelite has no social side.
# Every pair starts at AFFINITY_DEFAULT (a C), Trust included, unless AFFINITY_START says otherwise.
#
#   +1  for every pair of pilots who fought on a won day (with the day's EXP, see src/battle_rewards.rpy)
#   +3  more if they shared a CHESSMAN (two-seat robot) when one of the day's battles was won
#
# Talks unlocked by high affinity: src/talks.rpy
# Not done yet: +3 for sharing a room on the ship, also allows to drive a Queen


default MAIN_CHARACTER = 'lelouch' # the pilot whose affinities are Trust (pilot.trust) instead of AFFINITY
default AFFINITY = {} # (id_a, id_b) sorted -> int, MAIN_CHARACTER pairs are stored as Trust instead

# Affinities a new story starts with (the pair's order doesn't matter), applied by affinity_reset()
define AFFINITY_START = {
    # kallen (see Characters in ai_prompt/SPECS.md)
    ('kallen', 'stanley'): -2,
    ('kallen', 'china'): -2,
    ('kallen', 'cc'): -2,
    ('kallen', 'kaworu'): 2,
}

# a pair that isn't in AFFINITY, and a new pilot's Trust (Pilot in src/PILOT.rpy).
# Init -2: script.rpy creates the pilots at init 0, before this file's defines.
define -2 AFFINITY_DEFAULT = 1
define AFFINITY_FIGHT = 1
define AFFINITY_SEAT = 3

init python:
    def affinity_counts(pilot):
        """Only named characters get affinity (generic pilots have no identity)."""
        return isinstance(pilot, Pilot) and pilot.id != 'generic' and pilot.id in character.PILOTLIST

    def _affinity_key(a, b):
        return tuple(sorted((a.id, b.id)))

    def affinity_reset():
        """A new story starts (l_intro): every affinity goes back to AFFINITY_START, and no talk was had."""
        AFFINITY.clear()
        for pair, value in AFFINITY_START.items():
            AFFINITY[tuple(sorted(pair))] = value
        TALKS_DONE.clear() # see src/talks.rpy

    def get_affinity(a, b):
        if a is b:
            return 0
        if a.id == MAIN_CHARACTER:
            return b.trust
        if b.id == MAIN_CHARACTER:
            return a.trust
        return AFFINITY.get(_affinity_key(a, b), AFFINITY_DEFAULT)

    def add_affinity(a, b, amount):
        if a is b or not (affinity_counts(a) and affinity_counts(b)):
            return
        if a.id == MAIN_CHARACTER:
            gain_trust(b, amount)
        elif b.id == MAIN_CHARACTER:
            gain_trust(a, amount)
        else:
            key = _affinity_key(a, b)
            AFFINITY[key] = AFFINITY.get(key, AFFINITY_DEFAULT) + amount

    def affinity_seat_pairs():
        """Pairs of named pilots sitting in the same CHESSMAN, on the player's side of the board."""
        seats = set()
        for piece in chess.get_pieces(chess.player):
            crew = [p for p in piece.pilots if affinity_counts(p)]
            for i in range(len(crew)):
                for j in range(i + 1, len(crew)):
                    seats.add(_affinity_key(crew[i], crew[j]))
        return seats

    def affinity_day_won(fought, seats):
        """The day's battles were won (l_story_day_rewards): +1 for every pair who fought, +3 more for seat pairs."""
        team = [p for p in fought if affinity_counts(p)]
        for i in range(len(team)):
            for j in range(i + 1, len(team)):
                add_affinity(team[i], team[j], AFFINITY_FIGHT)
                if _affinity_key(team[i], team[j]) in seats:
                    add_affinity(team[i], team[j], AFFINITY_SEAT)

    def affinity_report():
        """Console helper: every affinity that isn't AFFINITY_DEFAULT, and every Trust, e.g. affinity_report()"""
        report = {}
        for (a, b), value in sorted(AFFINITY.items()):
            if value != AFFINITY_DEFAULT:
                report[a + " - " + b] = value
        for pid in sorted(character.PILOTLIST):
            pilot = globals().get(pid)
            if isinstance(pilot, Pilot) and pid != MAIN_CHARACTER:
                report[MAIN_CHARACTER + " - " + pid + " (TRUST)"] = pilot.trust
        return report

    def affinity_table_members(pilot):
        """Who appears in the Relationships table: named pilots in TEAM (Lelouch first), plus the pilot being viewed."""
        members = [p for p in TEAM if affinity_counts(p)]
        if pilot not in members and affinity_counts(pilot):
            members.append(pilot)
        members.sort(key=lambda p: p.id != MAIN_CHARACTER) # stable: MAIN_CHARACTER first, then TEAM order
        return members

    def affinity_debug_edit(a, b):
        """Debug (show_debug_menu): clicking a RELATIONSHIPS cell asks for the pair's new affinity (Trust for MAIN_CHARACTER's pairs)."""
        typed = renpy.invoke_in_new_context(renpy.input, prompt="{} - {}: affinity".format(a.name, b.name),
            default=str(get_affinity(a, b)), allow="-0123456789", length=4)
        try:
            value = int(typed)
        except ValueError: # empty, or a lone '-'
            return
        add_affinity(a, b, value - get_affinity(a, b))
        renpy.restart_interaction()

# RELATIONSHIPS: each cell is the affinity between two pilots, as a letter graded and colored like loyalty
# (TRUST_TO_LOYALTY, LOYALTY_LETTERS). C, where every pair starts, and B have smaller letters (AFFINITY_LETTER_SCALE).
# Lelouch's row and column are Trust.
# Debug (show_debug_menu): clicking a cell types its affinity (affinity_debug_edit), and TALKs can't be played.
#   s_relationships_table():       every pilot in TEAM (RELATIONSHIPS tab of the PILOTS list, src/pilot_list.rpy),
#                                  drawn as an LD plot (s_relationships_ld_plot) or, with RELATIONSHIPS_LD_PLOT = False,
#                                  as the old square table (s_relationships_table_grid)
#   s_pilot_relationships(pilot):  only that pilot's row: the affinity numbers, each with its letter below
#                                  (RELATIONSHIPS tab of their profile, s_character_info in src/PILOT_screen.rpy)

define RELATIONSHIPS_LD_PLOT = True # False: back to the old square table, s_relationships_table_grid

screen s_affinity_face(member, cell, highlight=False):
    fixed:
        xysize (cell, cell)
        if highlight:
            add Solid(COLOR_HIGHLIGHT())
        add member.img_side() xysize (cell - 8, cell - 8) fit 'cover' align (0.5, 0.5)

define AFFINITY_CELL_COLOR = "#4a4a4a"
define AFFINITY_LETTER_SCALE = [1.0, 0.7, 0.55, 0.7, 1.0] # per level, E D C B A: C (where every pair starts) small, B a bit smaller

screen s_affinity_value(a, b, cell, talk=False, number=False): # talk: show (and play) the talk the pair can have, src/talks.rpy
    # a grade on a grey square, A to E, in the loyalty's color, sized by AFFINITY_LETTER_SCALE.
    # number: the affinity itself, with its grade on a smaller line below (a pilot's own row, s_pilot_relationships)
    $ affinity = get_affinity(a, b)
    $ level = TRUST_TO_LOYALTY(affinity)
    $ letter = LOYALTY_LETTERS[level]
    $ color = LOYALTY_COLORS[level][0]
    $ can_talk = talk and talk_available(a, b)
    $ debug_edit = Function(affinity_debug_edit, a, b) if show_debug_menu else None
    button:
        style 'empty'
        xysize (cell, cell)
        add Solid(AFFINITY_CELL_COLOR)
        if number:
            text str(affinity) style 'style_3d_big_txt' size max(18, int(cell * 0.42)) align (0.5, 0.36) color color
            text letter style 'style_3d_big_txt' size max(14, int(cell * 0.22)) align (0.5, 0.92) color color
        else:
            text letter style 'style_3d_big_txt' size max(14, int(cell * 0.55 * AFFINITY_LETTER_SCALE[level])) align (0.5, 0.5) color color

        if can_talk:
            text _("TALK") style 'style_3d_big_txt' size max(16, int(cell * 0.28)) xalign 0.5 yalign 0.9 at t_talk_pulse
        if debug_edit: # debug: a click edits the affinity, even on a TALK (turn debug off to play it)
            at t_interactive
            action debug_edit
        elif can_talk:
            at t_interactive
            action Return(('talk', a, b)) # l_pilot_list plays it


screen s_relationships_table():
    if RELATIONSHIPS_LD_PLOT:
        use s_relationships_ld_plot()
    else:
        use s_relationships_table_grid()

# LD PLOT, like Haploview's but standing up: a pyramid of diamonds whose bottom row is the faces, one diamond
# each. The diamond of pilots i and j is where the diagonal going up-right from face i meets the one going
# up-left from face j, so each pair shows once (an affinity is the same both ways).
# Hovering a diamond lights up its two faces and the two diagonals that cross on it.

define AFFINITY_DIAMOND = "images/misc/affinity_diamond.svg" # white to grey, tinted with the grade's colors

init python:
    class AffinityDiamondMask(object):
        """focus_mask of an LD plot diamond: only the diamond, not the corners of its square box,
        which overlap the neighbor diamonds."""
        def __init__(self, size):
            self.size = size

        def __call__(self, x, y):
            half = self.size / 2.0
            return abs(x - half) + abs(y - half) <= half

        def __eq__(self, other): # an equal mask keeps the screen from remaking the button (and its TALK pulse)
            return isinstance(other, AffinityDiamondMask) and other.size == self.size

        def __hash__(self):
            return hash(self.size)

screen s_relationships_ld_plot():
    $ members = affinity_table_members(None)
    if len(members) < 2:
        text _("No relationships yet.") style 'style_3d_big_txt' xalign 0.5 ypos 100
    else:
        $ n = len(members)
        $ cell = int(max(50, min(150, 1260 / n, 1720 / (n + 1.0)))) # a diamond's width and height, faces included
        $ bottom = (n - 1) * cell // 2 # y of the faces' row; every row above is half a diamond higher
        $ hovered_pair = GetTooltip() # (i, j) of the diamond under the mouse
        $ hovered_pair = hovered_pair if isinstance(hovered_pair, tuple) else ()
        $ hi, hj = hovered_pair or (-1, -1)
        fixed:
            xysize (n * cell, bottom + cell)
            xalign 0.5
            for i, member in enumerate(members):
                fixed:
                    xysize (cell, cell)
                    pos (i * cell, bottom)
                    use s_affinity_face_diamond(member, cell, highlight=i in hovered_pair)
            for i in range(n):
                for j in range(i + 1, n):
                    fixed:
                        xysize (cell, cell)
                        pos ((i + j) * cell // 2, bottom - (j - i) * cell // 2)
                        # lit up on face hi's up-right diagonal (i == hi) and face hj's up-left one (j == hj)
                        use s_affinity_diamond(members[i], members[j], cell, (i, j), highlight=(i == hi or j == hj))

screen s_affinity_face_diamond(member, cell, highlight=False):
    # a face cut to a diamond, on a diamond frame that lights up when a pair it is in is hovered
    $ frame_color = (COLOR_HIGHLIGHT(), COLOR_HIGHLIGHT()) if highlight else ("#2a2a2a", "#6a6a6a")
    $ face = cell - 16
    fixed:
        xysize (cell, cell)
        add AFFINITY_DIAMOND xysize (cell - 6, cell - 6) align (0.5, 0.5) matrixcolor ColorizeMatrix(*frame_color)
        add AlphaMask(Transform(member.img_side(), xysize=(face, face)), Transform(AFFINITY_DIAMOND, xysize=(face, face))) align (0.5, 0.5)

screen s_affinity_diamond(a, b, cell, pair, highlight=False): # pair: (i, j), the tooltip telling s_relationships_ld_plot what to light up
    # the grade's letter in the loyalty's color on a grey diamond, like the squares of s_affinity_value;
    # highlight: in a frame of the highlight color, like the faces' (s_affinity_face_diamond)
    # C (where every pair starts) and B have smaller letters (AFFINITY_LETTER_SCALE)
    $ level = TRUST_TO_LOYALTY(get_affinity(a, b))
    $ talk = talk_available(a, b)
    $ debug_edit = Function(affinity_debug_edit, a, b) if show_debug_menu else None
    button:
        style 'empty'
        xysize (cell, cell)
        focus_mask AffinityDiamondMask(cell)
        tooltip pair
        if debug_edit: # debug: a click edits the affinity, even on a TALK (turn debug off to play it)
            at t_interactive
            action debug_edit
        elif talk:
            at t_interactive
            action Return(('talk', a, b)) # l_pilot_list plays it
        else:
            action NullAction() # still hoverable, to light up the two faces
        if highlight:
            add AFFINITY_DIAMOND xysize (cell - 6, cell - 6) align (0.5, 0.5) matrixcolor ColorizeMatrix(COLOR_HIGHLIGHT(), COLOR_HIGHLIGHT())
        $ inner = cell - 16 if highlight else cell - 6
        add AFFINITY_DIAMOND xysize (inner, inner) align (0.5, 0.5) matrixcolor ColorizeMatrix(AFFINITY_CELL_COLOR, AFFINITY_CELL_COLOR)
        text LOYALTY_LETTERS[level] style 'style_3d_big_txt' size max(14, int(cell * 0.36 * AFFINITY_LETTER_SCALE[level])) align (0.5, 0.42 if talk else 0.5) color LOYALTY_COLORS[level][0]
        if talk:
            text _("TALK") style 'style_3d_big_txt' size max(14, int(cell * 0.16)) xalign 0.5 yalign 0.75 at t_talk_pulse

# THE OLD SQUARE TABLE (backup, shown when RELATIONSHIPS_LD_PLOT = False): every pilot as a row and a column
screen s_relationships_table_grid():
    $ members = affinity_table_members(None)
    if len(members) < 2:
        text _("No relationships yet.") style 'style_3d_big_txt' xalign 0.5 ypos 100
    else:
        $ side = len(members) + 1 # one extra row and column for the faces
        $ cell = max(36, min(100, int(860 / side)))
        grid side side:
            spacing 3
            xalign 0.5
            null width cell height cell
            for member in members: # column heads
                use s_affinity_face(member, cell)
            for row in members:
                use s_affinity_face(row, cell) # row head
                for col in members:
                    if row is col:
                        add Solid("#0006") xysize (cell, cell)
                    else:
                        use s_affinity_value(row, col, cell, talk=True)

screen s_pilot_relationships(pilot):
    $ others = [member for member in affinity_table_members(pilot) if member is not pilot]
    if not others:
        text _("No relationships yet.") style 'style_3d_big_txt' xalign 0.5 ypos 100
    else:
        $ side = len(others) + 1 # one extra column for the pilot's face
        $ cell = max(36, min(110, int(1000 / side)))
        grid side 2:
            spacing 3
            xalign 0.5
            ypos 10
            null width cell height cell
            for member in others: # column heads
                use s_affinity_face(member, cell)
            use s_affinity_face(pilot, cell, highlight=True) # the row
            for member in others:
                use s_affinity_value(pilot, member, cell, number=True)
