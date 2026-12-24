from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from .cards import (
    CardRegistry,
    DenizenCard,
    RelicCard,
    VisionCard,
)


class Color(StrEnum):
    """The colors a player may hold in a game."""

    PURPLE = "purple"
    RED = "red"
    BLUE = "blue"
    YELLOW = "yellow"
    WHITE = "white"
    BLACK = "black"


class Role(StrEnum):
    """The roles a player may hold in a game."""

    CHANCELLOR = "chancellor"
    EXILE = "exile"
    CITIZEN = "citizen"


class Title(StrEnum):
    """The titles a player may hold in a game."""

    OATHKEEPER = "oathkeeper"
    USURPER = "usurper"

    @property
    def defense(self) -> int:
        return {Title.OATHKEEPER: 1, Title.USURPER: 2}[self]

    @property
    def name(self) -> str:
        return self.value.capitalize()


@dataclass
class Player:
    """Represents a player in a game."""

    color: Color
    role: Role
    title: Title | None

    favor: int
    secrets: int
    warbands: int
    reserve: int

    capacity: int = 3
    advisers: list[DenizenCard | VisionCard] = field(default_factory=list)
    relics: list[RelicCard] = field(default_factory=list)
    vision: VisionCard | None = None

    @property
    def defense(self) -> int:
        return 1 + (self.title.defense if self.title is not None else 0)

    @classmethod
    def from_state(cls, data: dict[str, Any], registry: CardRegistry) -> Player:
        """Construct a player from game state data."""

        advisers: list[DenizenCard | VisionCard] = []
        for adviser_data in data["advisers"]:
            adviser = registry.from_state(adviser_data)
            if not isinstance(adviser, (DenizenCard, VisionCard)):
                raise TypeError(f"Card {adviser.id!r} is not a valid adviser.")
            advisers.append(adviser)

        vision_data = data["vision"]
        return cls(
            color=Color(data["color"]),
            role=Role(data["role"]),
            title=Title(data["title"]) if data["title"] is not None else None,
            favor=data["favor"],
            secrets=data["secrets"],
            warbands=data["warbands"],
            reserve=data["reserve"],
            capacity=data["capacity"],
            advisers=advisers,
            relics=[
                RelicCard.from_state(relic_data, registry)
                for relic_data in data["relics"]
            ],
            vision=(
                VisionCard.from_state(vision_data, registry)
                if vision_data is not None
                else None
            ),
        )

    def to_state(self) -> dict[str, Any]:
        """Return a dictionary representation of the player's mutable state."""

        return {
            "color": self.color.value,
            "role": self.role.value,
            "title": self.title.value if self.title is not None else None,
            "favor": self.favor,
            "secrets": self.secrets,
            "warbands": self.warbands,
            "reserve": self.reserve,
            "capacity": self.capacity,
            "advisers": [adviser.to_state() for adviser in self.advisers],
            "relics": [relic.to_state() for relic in self.relics],
            "vision": self.vision.to_state() if self.vision is not None else None,
        }
