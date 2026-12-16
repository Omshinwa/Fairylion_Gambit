
import pytest
from fairylion import Engine


@pytest.fixture
def engine():
    return Engine()

# --- TEST: basic search, didnt work before
def test_finds_knight_move(engine):
    engine.set_fen('r1bqkbnr/pppp1ppp/2n5/3N4/4p3/5N2/PPPPPPPP/R1BQKB1R w KQkq - 0 1')
    move = engine.monte_carlo_search(iterations=2000)
    assert move.piece.fen == 'n', "Not a knight move, which should be the best move (its gonna be taken)."