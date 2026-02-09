"""Tests for core Rock Paper Scissors game logic."""

from __future__ import annotations

import pytest

from rps.game import Move, outcome


@pytest.mark.parametrize(
    ("player", "computer", "expected"),
    [
        (Move.ROCK, Move.ROCK, "tie"),
        (Move.ROCK, Move.PAPER, "lose"),
        (Move.ROCK, Move.SCISSORS, "win"),
        (Move.PAPER, Move.ROCK, "win"),
        (Move.PAPER, Move.PAPER, "tie"),
        (Move.PAPER, Move.SCISSORS, "lose"),
        (Move.SCISSORS, Move.ROCK, "lose"),
        (Move.SCISSORS, Move.PAPER, "win"),
        (Move.SCISSORS, Move.SCISSORS, "tie"),
    ],
)
def test_outcome_all_matchups(player: Move, computer: Move, expected: str) -> None:
    """Outcome matrix should match standard Rock Paper Scissors rules."""

    assert outcome(player, computer) == expected
