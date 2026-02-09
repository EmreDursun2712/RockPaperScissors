"""Core game logic for Rock Paper Scissors."""

from __future__ import annotations

import random
from enum import Enum
from typing import Literal


class Move(Enum):
    """Available moves for a Rock Paper Scissors round."""

    ROCK = "rock"
    PAPER = "paper"
    SCISSORS = "scissors"


def random_move() -> Move:
    """Return a random move.

    To make behavior deterministic in tests or experiments, call
    ``random.seed(<int>)`` before invoking this function.
    """

    return random.choice(list(Move))


def outcome(player: Move, computer: Move) -> Literal["win", "lose", "tie"]:
    """Compute a round result from the player's perspective.

    A "win" means the player beats the computer, "lose" means the computer
    beats the player, and "tie" means both chose the same move.

    Examples:
        >>> outcome(Move.ROCK, Move.SCISSORS)
        'win'
        >>> outcome(Move.ROCK, Move.PAPER)
        'lose'
        >>> outcome(Move.PAPER, Move.PAPER)
        'tie'
    """

    if player == computer:
        return "tie"

    wins_against: dict[Move, Move] = {
        Move.ROCK: Move.SCISSORS,
        Move.PAPER: Move.ROCK,
        Move.SCISSORS: Move.PAPER,
    }

    if wins_against[player] == computer:
        return "win"
    return "lose"
