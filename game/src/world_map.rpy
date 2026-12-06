# WORLD MAP ROUTE. See World map in ai_prompt/SPECS.md. The screen is s_map_select (maps/s_map_select.rpy).
#   - Every story map has a spot on the world map (WORLD_MAP_SPOTS, keyed by g.progress). The spots of a chapter go
#     from left to right, like the overworld of Fire Emblem or Advance Wars.
#   - While the written maps go on, the map is zoomed in (WORLD_MAP_ZOOM) and the camera is on the current spot.
#     The spots of the chapter cleared so far are linked by a road of dots. Back on the map after a won map,
#     the camera first stays on the cleared spot (under the day's rewards), then pans to the next one, and the
#     next map's flag pops up there. The player can click and drag the zoomed map to look around (WorldMapDrag).
#   - Once the random battles start (src/story_battles.rpy), the whole world shows (zoom 1): the full world map,
#     with the random battle's flag (WORLD_MAP_RANDOM_SPOT) and the United Nations' shop on their country.
#   - images/overworld/map.webp: the Middle Kingdom is the small white island around (1022, 752), the Holy Empire
#     the big red country north of it. The Prince hides in an oasis of the Holy Empire, the lake at (1262, 622).

define WORLD_MAP_SIZE = (1920, 1080) # images/overworld/map.webp; the spots are in its pixels
define WORLD_MAP_ZOOM = 3.0 # the zoom of the story maps' view: the screen shows 640x360 pixels of the map
define WORLD_MAP_PAN_TIME = 1.2 # seconds for the camera to go from a cleared spot to the next one
define WORLD_MAP_DOT_SPACING = 26 # screen pixels between two dots of the road
# The Middle Kingdom's island (white) is about 60x45 pixels of solid land, around (1022, 752):
# its spots are about 28 pixels apart, so the spots (56 screen pixels wide at WORLD_MAP_ZOOM) don't overlap.
define WORLD_MAP_SPOTS = {
    # chapter 0, the flashback: the Holy Empire takes the castle, and the Prince escapes
    0: (1000, 744), # 0-0: the battlefield
    2: (1014, 767), # 0-2: the castle gates
    3: (1030, 742), # 0-3: in the castle
    4: (1046, 765), # 0-4: the escape
    # chapter 1: kallen and lelouch cross the Middle Kingdom, then the bay, to the Prince's oasis in the Holy Empire (red)
    100: (1000, 752), # 1-0: kallen escapes oghi
    101: (1022, 770), # 1-1: kaworu
    102: (1042, 744), # 1-2: rendezvous point A
    103: (1185, 705), # 1-3: across the bay, on the Holy Empire's coast
    104: (1225, 662), # 1-4: inland, on the road to the oasis
}
define WORLD_MAP_RANDOM_SPOT = (1245, 645) # the random battles' flag, on the whole world map: near the oasis (the lake at 1262, 622)

define WORLD_MAP_FLAG_POP_TIME = 0.5 # seconds for the next map's flag to pop up once the camera is on its spot
define WORLD_MAP_FLAG_POLE = (14, 64) # the foot of the flag's pole in images/overworld/flag_*.webp (64x64): it grows from there

default world_map_camera_at = None # the g.progress whose spot the camera is on (it pans from there to the next one)
default world_map_pan = None # (g.progress it pans from, time it started), see world_map_move_camera
default world_map_drag = (0.0, 0.0) # how far the player dragged the camera from its spot, in screen pixels
default world_map_flag_at = 0.0 # when the next map's flag pops up (time.time()), None while it's hidden

init python:
    import time as _world_map_time
    import pygame

    def world_map_zoom():
        """Zoomed in on the route while the written maps go on, the whole world once the random battles start."""
        return 1.0 if story_random_part() else WORLD_MAP_ZOOM

    def world_map_spot(progress=None):
        """The spot (x, y on the map image) of the story map of g.progress (or of the given progress).
        A progress without a spot takes the last spot before it."""
        progress = g.progress if progress is None else progress
        if story_random_part(progress):
            return WORLD_MAP_RANDOM_SPOT
        before = [p for p in WORLD_MAP_SPOTS if p <= progress]
        return WORLD_MAP_SPOTS[max(before)] if before else WORLD_MAP_RANDOM_SPOT

    def world_map_route(progress=None):
        """The spots of the chapter, up to the current map: the cleared maps, then the current one."""
        progress = g.progress if progress is None else progress
        return [WORLD_MAP_SPOTS[p] for p in sorted(WORLD_MAP_SPOTS) if p // 100 == progress // 100 and p <= progress]

    def world_map_offset(spot, zoom):
        """Where the zoomed map goes so the spot is in the middle of the screen, without showing past the map's edges."""
        width, height = config.screen_width, config.screen_height
        x = min(max(spot[0] * zoom, width / 2.0), WORLD_MAP_SIZE[0] * zoom - width / 2.0)
        y = min(max(spot[1] * zoom, height / 2.0), WORLD_MAP_SIZE[1] * zoom - height / 2.0)
        return (width / 2.0 - x, height / 2.0 - y)

    def world_map_road(spots, zoom):
        """The dots of the road between the spots, in zoomed map pixels (none too close to a spot)."""
        dots = []
        for (x0, y0), (x1, y1) in zip(spots, spots[1:]):
            x0, y0, x1, y1 = x0 * zoom, y0 * zoom, x1 * zoom, y1 * zoom
            length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
            count = int(length // WORLD_MAP_DOT_SPACING)
            for i in range(1, count):
                k = i / float(count)
                if WORLD_MAP_DOT_SPACING < k * length < length - WORLD_MAP_DOT_SPACING:
                    dots.append((int(x0 + (x1 - x0) * k), int(y0 + (y1 - y0) * k)))
        return dots

    def world_map_open():
        """l_map_select, before the map shows: the camera stays on the spot it was on (the cleared map),
        unless it can't pan from there (a new game, a new chapter, or the whole world now)."""
        global world_map_camera_at, world_map_pan, world_map_drag, world_map_flag_at
        world_map_pan = None
        world_map_drag = (0.0, 0.0)
        world_map_flag_at = None # the flag waits for world_map_move_camera
        at = world_map_camera_at
        if at is None or at > g.progress or at // 100 != g.progress // 100 or story_random_part(at) != story_random_part():
            world_map_camera_at = g.progress

    def world_map_move_camera():
        """l_map_select, once the day's rewards are closed: the camera pans to the current spot,
        then the next map's flag pops up there."""
        global world_map_camera_at, world_map_pan, world_map_drag, world_map_flag_at
        now = _world_map_time.time()
        world_map_flag_at = now
        if world_map_camera_at != g.progress:
            world_map_drag = (0.0, 0.0)
            world_map_pan = (world_map_camera_at, now)
            world_map_camera_at = g.progress
            world_map_flag_at = now + WORLD_MAP_PAN_TIME
            renpy.restart_interaction()

    def world_map_camera_auto(zoom):
        """Where the camera puts the zoomed map on its own: on its spot, or on its way there."""
        target = world_map_offset(world_map_spot(world_map_camera_at), zoom)
        if world_map_pan:
            k = (_world_map_time.time() - world_map_pan[1]) / WORLD_MAP_PAN_TIME
            if 0 <= k < 1:
                k = k * k * (3 - 2 * k) # ease in and out
                start = world_map_offset(world_map_spot(world_map_pan[0]), zoom)
                return (start[0] + (target[0] - start[0]) * k, start[1] + (target[1] - start[1]) * k)
        return target

    def world_map_clamp(x, y, zoom):
        """An offset of the zoomed map that doesn't show past its edges."""
        x = min(0.0, max(config.screen_width - WORLD_MAP_SIZE[0] * zoom, x))
        y = min(0.0, max(config.screen_height - WORLD_MAP_SIZE[1] * zoom, y))
        return (x, y)

    def world_map_camera_update(trans, st, at):
        """The function of t_world_map_camera: the camera on its spot (or on its way there), moved by the player's drag."""
        zoom = world_map_zoom()
        x, y = world_map_camera_auto(zoom)
        trans.xoffset, trans.yoffset = world_map_clamp(x + world_map_drag[0], y + world_map_drag[1], zoom)
        return 0 # every frame: the pan and the drag move it

    # not an ATL transform: a new one would take the finished state of the old one, and stop calling the function
    t_world_map_camera = Transform(function=world_map_camera_update)

    def world_map_flag_update(trans, st, at):
        """The function of t_world_map_flag: the next map's flag stands on its spot. Hidden until world_map_flag_at,
        then it pops up from the foot of its pole: the pole rises, then the cloth unfurls (overshoots, then settles)."""
        big = world_map_zoom() > 1 # on the zoomed map the flag is twice as big, and pixelated
        scale = 2.0 if big else 1.0
        trans.nearest = big
        trans.xpos, trans.ypos = 0.5, 0.5 # the spot, in the middle of the button
        trans.xanchor, trans.yanchor = WORLD_MAP_FLAG_POLE[0] / 64.0, WORLD_MAP_FLAG_POLE[1] / 64.0
        trans.xoffset = (WORLD_MAP_FLAG_POLE[0] - 32) * scale
        trans.yoffset = 6 if big else 32 # the pole's foot a bit under the spot, on the zoomed map
        k = -1.0 if world_map_flag_at is None else (_world_map_time.time() - world_map_flag_at) / WORLD_MAP_FLAG_POP_TIME
        def back(t): # ease out with an overshoot, 0 to 1
            t = min(max(t, 0.0), 1.0) - 1
            return 1 + 2.7 * t ** 3 + 1.7 * t ** 2
        trans.alpha = min(1.0, max(0.0, k * 5))
        trans.yzoom = scale * back(k / 0.6)
        trans.xzoom = scale * (0.25 + 0.75 * back((k - 0.3) / 0.7))
        return 0 # every frame: world_map_flag_at can change while the screen shows

    t_world_map_flag = Transform(function=world_map_flag_update)

    def world_map_drag_to(dx, dy):
        """Drags the camera that far from its spot, but not past the map's edges."""
        global world_map_drag
        zoom = world_map_zoom()
        x, y = world_map_camera_auto(zoom)
        cx, cy = world_map_clamp(x + dx, y + dy, zoom)
        world_map_drag = (cx - x, cy - y)

    class WorldMapDrag(renpy.Displayable):
        """Over the zoomed map: click and drag to look around the world. Like Ren'Py's draggable viewports, a press
        only becomes a drag past config.viewport_drag_radius, and releasing a drag doesn't click the button under it."""

        def __init__(self, **kwargs):
            super(WorldMapDrag, self).__init__(**kwargs)
            self.press = None # (x, y) where the left button went down
            self.last = None # (x, y) of the mouse at the last step of the drag
            self.dragging = False

        def render(self, width, height, st, at):
            return renpy.Render(width, height)

        def event(self, ev, x, y, st):
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.press = self.last = (x, y)
                self.dragging = False
            elif ev.type == pygame.MOUSEMOTION and self.press:
                if not ev.buttons[0]: # released where we didn't see it (outside the window)
                    self.press = None
                    self.dragging = False
                    return None
                if not self.dragging and abs(x - self.press[0]) + abs(y - self.press[1]) >= config.viewport_drag_radius:
                    self.dragging = True
                if self.dragging: # step by step: past an edge, the map moves back as soon as the mouse does
                    world_map_drag_to(world_map_drag[0] + x - self.last[0], world_map_drag[1] + y - self.last[1])
                    self.last = (x, y)
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self.press:
                self.press = None
                if self.dragging:
                    self.dragging = False
                    raise renpy.IgnoreEvent()
            return None

    world_map_dragger = WorldMapDrag() # one for good: a new one each time the screen updates would forget the press

transform t_world_spot_pulse: # the ring around the next map's spot
    align (0.5, 0.5)
    alpha 0.0 zoom 0.4
    block:
        alpha 0.9 zoom 0.4
        easeout 1.2 alpha 0.0 zoom 1.0
        pause 0.3
        repeat
