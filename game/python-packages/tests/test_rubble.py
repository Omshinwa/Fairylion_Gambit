"""
RUBBLE ('#'): a neutral (color 2) block. It never moves and has no seat.
Sliding pieces stop at it; any piece can move onto it to destroy it, like a capture.
Runs against the pure Engine (Simple_Piece).
"""

import pytest
import fairylion.CONSTANT as c
from fairylion import Engine


@pytest.fixture
def e():
    eng = Engine()
    eng.set_fen("8/8/8/8/8/8/8/8 w - - 0 1")
    return eng


def targets(e, piece):
    return {e.POS_TO_A8(m.to) for m in piece.moves(e)}


# ─── THE PIECE ────────────────────────────────────────────────────────────────

def test_fen_rubble_is_neutral():
    e = Engine()
    e.set_fen("8/8/8/3#4/8/8/8/8 w - - 0 1")
    rubble = e['d5']
    assert rubble.fen == c.RUBBLE
    assert rubble.color == 2
    assert rubble in e.PIECELIST[2]['misc']

def test_fen_round_trip_keeps_rubble():
    e = Engine()
    e.set_fen("4k3/8/8/2#2#2/8/8/8/4K3 w - - 0 1")
    assert e.fen.split()[0] == "4k3/8/8/2#2#2/8/8/8/4K3"

def test_drop_rubble_is_always_neutral(e):
    assert e.drop(c.RUBBLE, 'd4').color == 2
    assert e.drop(c.RUBBLE, 'e4', 0).color == 2

def test_rubble_has_no_seat_no_move_no_value(e):
    rubble = e.drop(c.RUBBLE, 'd4')
    assert rubble._pilot == []
    assert rubble.pilot is None
    assert not rubble.has_pilot_room()
    assert rubble.moves(e) == []
    assert rubble.value == 0
    assert rubble.killable

def test_rubble_is_not_a_promotion(e):
    e.drop(c.RUBBLE, 'd4')
    assert e.promotions == [[], []]


# ─── SLIDERS STOP, ANY PIECE DESTROYS IT ──────────────────────────────────────

def test_rook_stops_at_rubble_and_can_destroy_it(e):
    rook = e.drop('R', 'a1')
    e.drop(c.RUBBLE, 'a4')
    squares = targets(e, rook)
    assert {'a2', 'a3', 'a4'} <= squares
    assert 'a5' not in squares
    destroy = [m for m in rook.moves(e) if e.POS_TO_A8(m.to) == 'a4']
    assert destroy[0].capture is e['a4']

def test_bishop_stops_at_rubble(e):
    bishop = e.drop('B', 'a1')
    e.drop(c.RUBBLE, 'c3')
    squares = targets(e, bishop)
    assert {'b2', 'c3'} <= squares
    assert 'd4' not in squares

def test_black_pieces_can_destroy_rubble_too(e):
    rook = e.drop('r', 'h8')
    e.drop(c.RUBBLE, 'h5')
    assert 'h5' in targets(e, rook)
    assert 'h4' not in targets(e, rook)

def test_knight_jumps_over_rubble(e):
    knight = e.drop('N', 'b1')
    for sq in ('a2', 'b2', 'c2', 'a1', 'c1'):
        e.drop(c.RUBBLE, sq)
    assert {'a3', 'c3', 'd2'} <= targets(e, knight)

def test_pawn_is_blocked_but_takes_rubble_diagonally(e):
    pawn = e.drop('P', 'd4')
    e.drop(c.RUBBLE, 'd5')
    e.drop(c.RUBBLE, 'e5')
    squares = targets(e, pawn)
    assert 'd5' not in squares # forward: blocked, a pawn doesn't capture forward
    assert 'e5' in squares     # diagonal: destroys it

def test_cannon_hops_over_rubble(e):
    cannon = e.drop('C', 'a1')
    e.drop(c.RUBBLE, 'a3')
    enemy = e.drop('n', 'a6')
    moves = cannon.moves(e)
    assert any(m.capture is enemy for m in moves)
    assert 'a4' not in {e.POS_TO_A8(m.to) for m in moves} # it doesn't slide past it


# ─── NOBODY ENTERS IT ─────────────────────────────────────────────────────────

def test_infantry_cannot_enter_rubble(e):
    infantry = e.drop('i', 'e4', 0)
    infantry.pilot = ['lelouch']
    e.drop(c.RUBBLE, 'e5')
    assert 'e5' not in targets(e, infantry)


# ─── MAKE / UNDO, CHECKS ──────────────────────────────────────────────────────

def test_destroy_rubble_then_undo(e):
    rook = e.drop('R', 'a1')
    rubble = e.drop(c.RUBBLE, 'a4')
    move = [m for m in rook.moves(e) if m.capture is rubble][0]
    e.make_move(move, check_legality=False)
    assert e['a4'] is rook
    assert rubble not in e.get_pieces(2)
    e.undo()
    assert e['a4'] is rubble
    assert e['a1'] is rook
    assert rubble in e.get_pieces(2)

def test_rubble_blocks_check():
    e = Engine()
    e.set_fen("4k3/8/8/4#3/8/8/8/4R2K b - - 0 1")
    assert not e.is_in_check(1)
    e.remove_piece(e['e5'])
    assert e.is_in_check(1)

def test_rubble_does_not_change_the_evaluation():
    with_rubble, without = Engine(), Engine()
    with_rubble.set_fen("4k3/8/8/1#6/8/8/8/4K2R w - - 0 1")
    without.set_fen("4k3/8/8/8/8/8/8/4K2R w - - 0 1")
    assert with_rubble.eval() == without.eval()
