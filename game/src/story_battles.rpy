# STORY MODE'S RANDOM BATTLES. See The ship and Robots in ai_prompt/SPECS.md.
#   - From g.progress STORY_RANDOM_FROM on (after map 1-4, the last written map), the world map's
#     flag starts a random battle, made by the roguelite's generator (Roguelike in src/roguelike.rpy). Move
#     STORY_RANDOM_FROM when the next maps are written. The ship unlocks then (src/ship.rpy).
#   - Robots: the player gets a KING and a ROOK in map 1-1, the others in map 1-2. From map 1-1, the written maps
#     also use a deployment, like the random battles (story_map_setup).
#   - A random battle is a normal story day: deployment (with the SHIP button), battle, rewards on the map, new day.
#     It doesn't move g.progress.
#   - Losing reloads the checkpoint saved when the flag was clicked, like the story maps (l_after_failed_mission).
#   - Robots: ROBOTS is the player's robots and keeps them all, destroyed ones too (repairing them comes later).
#     The generator gives no free robots in story mode: more robots are bought from the United Nations (src/un_shop.rpy),
#     with the money of the won days (STORY_MONEY_PER_WIN).
#     The KING is the one the generator puts in the middle of the back row. PAWNS are limited to the PAWN robots
#     of ROBOTS (the roguelite has unlimited pawns): a pilot dropped on the pawn row takes one.

default story_battles = None # the generator of the random battles, a Roguelike (src/roguelike.rpy)
define STORY_BATTLE_LABEL = 'l_story_battle'
define STORY_RANDOM_FROM = 105 # g.progress of the first random battle: the written maps end there (after map 1-4)
define STORY_MONEY_PER_WIN = 7 # money of a won random battle, like the roguelite on normal (l_map_rogue_Win)

init python:
    def story_random_part(progress=None):
        """True once the written maps are over (g.progress, or the given progress, reached STORY_RANDOM_FROM)."""
        return (g.progress if progress is None else progress) >= STORY_RANDOM_FROM

    def story_new_robot(fen):
        """A robot of the player, made for the current board. The KING has no pilot yet and stays where the generator puts it."""
        if fen == 'k':
            return Robot_Piece('k', color=2, unmovable=True)
        return Robot_Piece(fen, color=0)

    def story_map_setup(level, fen, **kwargs):
        """A written story map with a deployment (map 1-1 and on), like a random battle (story_battle_setup):
        the enemies of the fen (always 6 or 8 wide, see BOARD_WIDTHS), and TEAM and ROBOTS in the reserve.
        kwargs go to Chess_control (bg, bg_board). Then jump to l_deployment, which puts the player's KING on the board."""
        global game
        reset_board(fen, **kwargs)
        game = Game(level)

    def story_king():
        """Story mode: the player's KING robot, to put on the board (None: it's already there, or the roguelite's generator makes one)."""
        if rogue:
            return None
        for robot in ROBOTS:
            if robot.type == '#' and not robot.deployed:
                robot.deployed = True
                return robot
        return None

    def story_pawns():
        """Story mode: the PAWN robots of ROBOTS that aren't on the board yet."""
        return [robot for robot in ROBOTS if robot.type == '^' and not robot.deployed]

    def story_pawn_free(pos):
        """Can a pilot be put on this square of the pawn row? The roguelite has unlimited pawns;
        story mode needs a PAWN robot left, or a pawn already on the square (the pilot takes its place)."""
        target = chess.board[pos]
        return bool(rogue) or bool(story_pawns()) or (isinstance(target, Robot_Piece) and target.type == '^')

    def story_battle_setup():
        global game, story_battles
        if story_battles is None: # the first random battle
            story_battles = Roguelike()
            story_battles.round = 1
        reset_board()
        story_battles.setup_rogue() # board and enemies; the KING comes from ROBOTS (story_king)
        game = Game(STORY_BATTLE_LABEL, random_battle=True) # random_battle: rewards, and no g.progress (src/game_manager.rpy)

label l_story_battle:
    scene
    scene onlayer screens
    $ story_battle_setup()
    jump l_deployment

label l_story_battle_start:
    if not 'q' in chess.promotions[1-chess.player]: # enemy pawns can promote, like in the roguelite (l_map_rogue_start)
        $ chess.promotions[1].append('q')
    return

label l_story_battle_Win:
    $ story_battles.won() # the next one is harder
    call l_increase_coin(STORY_MONEY_PER_WIN) # the coins fly in, see src/roguelike.rpy
    return
