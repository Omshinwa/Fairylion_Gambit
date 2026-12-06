# Creator-Defined Statement for move command
# Syntax: move {who} {where} [time {seconds}]
# Example: move kallen 1 toward lelouch
#          move kallen a8
#          move lelouch 2 left time 0.5

# Move by square notation:
# move kallen a8               # a bare word is a square only if it is on the current board
# move lelouch "d3"
# move lelouch target_sq       # any other word is a Python expression (here a variable holding 'd3')

# {who} can be a square too, for a piece without a pilot:
# move d2 6 up                 # the piece on d2 moves 6 squares up
# move "K" c2                  # quoted letters are a piece type (see get())

# Move by directional offset (left, right, up, down):
# move kallen 2 right          # Move kallen 2 squares to the right
# move kallen 1 left           # Move kallen 1 square to the left
# move lelouch 3 up            # Move lelouch 3 squares up
# move lelouch 1 down          # Move lelouch 1 square down

# Move toward/away from another piece:
# move kallen 1 toward lelouch  # Move kallen 1 square toward lelouch
# move kallen 2 away lelouch    # Move kallen 2 squares away from lelouch

# Animation time (any form above), passed to l_move_piece as anim_time:
# move kallen 1 down time 0.4

python early:

    DIRECTION_OFFSETS = {
        'left': (-1, 0),
        'right': (1, 0),
        'up': (0, 1),
        'down': (0, -1),
    }

    def _move_resolve_dest(who_val, where_tokens):
        """Resolve destination position from parsed tokens. Returns (piece, move_str) or (None, None)."""
        if isinstance(who_val, Robot_Piece):
            piece = who_val
        elif isinstance(who_val, str) and _is_board_square(who_val.lower()):
            piece = chess[who_val.lower()] # the piece on that square
            if not isinstance(piece, Robot_Piece):
                piece = None
        else:
            piece = chess.get(who_val)
        if piece is None:
            renpy.say(None, f"ERROR: ({who_val} not found)")
            return None, None

        tokens = where_tokens

        if not tokens:
            renpy.say(None, "ERROR: No destination specified")
            return None, None

        # Square notation like 'a8', 'd3'
        if len(tokens) == 1 and isinstance(tokens[0], str):
            square = tokens[0].lower()
            if not _is_board_square(square):
                renpy.say(None, f"ERROR: '{tokens[0]}' is not a square of this board")
                return None, None
            return piece, chess.POS_TO_A8(piece.pos) + square

        # Directional: amount + direction [+ target]
        try:
            amount = int(tokens[0])
        except (ValueError, TypeError):
            renpy.say(None, f"ERROR: Invalid amount '{tokens[0]}'")
            return None, None

        if len(tokens) < 2:
            renpy.say(None, "ERROR: Direction required")
            return None, None

        direction = str(tokens[1]).lower()

        if direction in ('toward', 'away'):
            if len(tokens) < 3:
                renpy.say(None, f"ERROR: '{direction}' requires a target")
                return None, None

            target_val = tokens[2]
            target_piece = target_val if isinstance(target_val, Robot_Piece) else chess.get(target_val)

            if target_piece is None:
                renpy.say(None, f"ERROR: ({target_val} not found)")
                return None, None

            from_xy = chess.POS_TO_XY[piece.pos]
            to_xy   = chess.POS_TO_XY[target_piece.pos]
            dx = 0 if from_xy[0] == to_xy[0] else (1 if to_xy[0] > from_xy[0] else -1)
            dy = 0 if from_xy[1] == to_xy[1] else (1 if to_xy[1] > from_xy[1] else -1)
            if direction == 'away':
                dx, dy = -dx, -dy
            new_x = max(0, min(from_xy[0] + dx * amount, chess.size[0] - 1))
            new_y = max(0, min(from_xy[1] + dy * amount, chess.size[1] - 1))

        elif direction in DIRECTION_OFFSETS:
            xy = chess.POS_TO_XY[piece.pos]
            dx, dy = DIRECTION_OFFSETS[direction]
            new_x = max(0, min(xy[0] + dx * amount, chess.size[0] - 1))
            new_y = max(0, min(xy[1] + dy * amount, chess.size[1] - 1))

        else:
            renpy.say(None, f"ERROR: Invalid direction '{direction}'. Use: left, right, up, down, toward, away")
            return None, None

        try:
            dest_pos = chess.XY_TO_POS[new_x][new_y]
        except:
            renpy.say(None, f"ERROR: Destination ({new_x}, {new_y}) out of bounds")
            return None, None

        return piece, chess.POS_TO_A8(piece.pos) + chess.POS_TO_A8(dest_pos)


    def parse_move_statement(l):
        who = l.simple_expression()
        where_tokens = []
        time_expr = None
        while not l.eol():
            if l.keyword('time'):
                time_expr = l.require(l.simple_expression)
                continue
            tok = l.simple_expression()
            if tok is not None:
                where_tokens.append(tok)
            else:
                break
        return (who, where_tokens, time_expr)


    _MOVE_KEYWORDS = frozenset({'left', 'right', 'up', 'down', 'toward', 'away'})

    def _looks_like_square(text):
        """'a8'-style text: one letter, one digit (A8_TO_POS reads a single digit)."""
        return len(text) == 2 and 'a' <= text[0] <= 'z' and '1' <= text[1] <= '9'

    def _is_board_square(text):
        """A square of the current board, like 'a8'."""
        return (_looks_like_square(text)
                and ord(text[0]) - ord('a') < chess.size[0]
                and int(text[1]) <= chess.size[1])

    def _move_eval_token(text):
        """A bare keyword or board square stays text; anything else is a Python expression."""
        if text in _MOVE_KEYWORDS or _is_board_square(text):
            return text
        try:
            return renpy.python.py_eval(text)
        except NameError:
            if _looks_like_square(text):
                raise Exception(f"move: {text} is not a square of this board ({chess.size[0]}x{chess.size[1]})")
            raise

    def execute_move_statement(parsed):
        who_expr, where_tokens = parsed[0], parsed[1]
        time_expr = parsed[2] if len(parsed) > 2 else None # .rpyc files compiled before 'time' hold 2 items
        who_val = _move_eval_token(who_expr)
        evaled_tokens = [_move_eval_token(t) for t in where_tokens]
        piece, move = _move_resolve_dest(who_val, evaled_tokens)
        if move is not None:
            anim_time = renpy.python.py_eval(time_expr) if time_expr is not None else None
            renpy.call('l_move_piece', move, anim_time)


    renpy.register_statement("move",
        parse=parse_move_statement,
        execute=execute_move_statement)
