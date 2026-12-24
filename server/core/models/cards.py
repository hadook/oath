from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from .enums import Suit


class CardRegistry:
    """Registry of static card definitions."""

    def __init__(self) -> None:
        self.cards: dict[str, CardDefinition] = {}

    def load_from_json(self, file_path: Path) -> None:
        with file_path.open(encoding="utf-8") as file:
            card_set = json.load(file)

        card_type = card_set["type"]

        if card_type == "denizen":
            for card_data in card_set["cards"]:
                definition = DenizenDefinition.from_json(card_data)
                self.cards[definition.id] = definition

        elif card_type == "vision":
            for card_data in card_set["cards"]:
                definition = VisionDefinition.from_json(card_data)
                self.cards[definition.id] = definition

        elif card_type == "relic":
            for card_data in card_set["cards"]:
                definition = RelicDefinition.from_json(card_data)
                self.cards[definition.id] = definition

        elif card_type == "site":
            for card_data in card_set["cards"]:
                definition = SiteDefinition.from_json(card_data)
                self.cards[definition.id] = definition

        else:
            raise ValueError(f"Unsupported card type: {card_type!r}")

    def get(self, card_id: str) -> CardDefinition:
        try:
            return self.cards[card_id]
        except KeyError as error:
            raise KeyError(f"Card {card_id!r} not found in registry.") from error

    def from_state(
        self, data: dict[str, Any]
    ) -> DenizenCard | VisionCard | RelicCard | SiteCard:
        """Construct the card represented by state data."""

        definition = self.get(data["id"])
        if isinstance(definition, DenizenDefinition):
            return DenizenCard.from_state(data, self)
        if isinstance(definition, VisionDefinition):
            return VisionCard.from_state(data, self)
        if isinstance(definition, RelicDefinition):
            return RelicCard.from_state(data, self)
        if isinstance(definition, SiteDefinition):
            return SiteCard.from_state(data, self)
        raise TypeError(f"Card {definition.id!r} has an unsupported definition.")


# ---


@dataclass(frozen=True, slots=True)
class CardDefinition:
    """Immutable attributes shared by all card definitions."""

    id: str
    type: str
    name: str


class Restriction(StrEnum):
    SITE = "site"
    ADVISER = "adviser"


@dataclass(frozen=True, slots=True)
class DenizenDefinition(CardDefinition):
    """A static definition of a denizen card, representing its immutable attributes."""

    suit: Suit
    restriction: Restriction | None = None
    locked: bool = False

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> DenizenDefinition:
        """Construct a denizen definition from static JSON data."""

        return cls(
            id=data["id"],
            type="denizen",
            name=data["name"],
            suit=Suit(data["suit"]),
            restriction=(
                Restriction(data["restriction"]) if data.get("restriction") else None
            ),
            locked=data.get("locked", False),
        )


@dataclass
class DenizenCard:
    """A denizen card in the game, representing both its static and mutable attributes."""

    definition: DenizenDefinition
    faceup: bool = False
    favor: int = 0
    secrets: int = 0

    @property
    def id(self) -> str:
        return self.definition.id

    @property
    def type(self) -> str:
        return self.definition.type

    @property
    def name(self) -> str:
        return self.definition.name

    @property
    def suit(self) -> Suit:
        return self.definition.suit

    @property
    def restriction(self) -> Restriction | None:
        return self.definition.restriction

    @property
    def locked(self) -> bool:
        return self.definition.locked

    @classmethod
    def from_id(cls, card_id: str, registry: CardRegistry) -> DenizenCard:
        """Construct a fresh denizen card from its id and the card registry."""

        definition = registry.get(card_id)
        if not isinstance(definition, DenizenDefinition):
            raise TypeError(f"Card {definition.id!r} is not a denizen definition.")
        return cls(definition=definition)

    @classmethod
    def from_state(cls, data: dict[str, Any], registry: CardRegistry) -> DenizenCard:
        """Construct a card from mutable game state data."""

        definition = registry.get(data["id"])
        if not isinstance(definition, DenizenDefinition):
            raise TypeError(f"Card {definition.id!r} is not a denizen definition.")

        return cls(
            definition=definition,
            faceup=data["faceup"],
            favor=data["favor"],
            secrets=data["secrets"],
        )

    def to_state(self) -> dict[str, Any]:
        """Return a dictionary representation of the card: its id and mutable attributes."""

        return {
            "id": self.id,
            "faceup": self.faceup,
            "favor": self.favor,
            "secrets": self.secrets,
        }


@dataclass(frozen=True, slots=True)
class VisionDefinition(CardDefinition):
    """A static definition of a vision card."""

    power: None = None

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> VisionDefinition:
        """Construct a vision definition from static JSON data."""

        return cls(
            id=data["id"],
            type="vision",
            name=data["name"],
        )


@dataclass
class VisionCard:
    """A vision card composed of its immutable definition and mutable state."""

    definition: VisionDefinition
    faceup: bool = False

    @property
    def id(self) -> str:
        return self.definition.id

    @property
    def type(self) -> str:
        return self.definition.type

    @property
    def name(self) -> str:
        return self.definition.name

    @property
    def power(self) -> None:
        return self.definition.power

    @classmethod
    def from_id(cls, card_id: str, registry: CardRegistry) -> VisionCard:
        """Construct a fresh vision card from its id and the card registry."""

        definition = registry.get(card_id)
        if not isinstance(definition, VisionDefinition):
            raise TypeError(f"Card {definition.id!r} is not a vision definition.")
        return cls(definition=definition)

    @classmethod
    def from_state(cls, data: dict[str, Any], registry: CardRegistry) -> VisionCard:
        """Construct a card from mutable game state data."""

        definition = registry.get(data["id"])
        if not isinstance(definition, VisionDefinition):
            raise TypeError(f"Card {definition.id!r} is not a vision definition.")

        return cls(definition=definition, faceup=data["faceup"])

    def to_state(self) -> dict[str, Any]:
        """Return a dictionary representation of the card's mutable state."""

        return {
            "id": self.id,
            "faceup": self.faceup,
        }


# ---


@dataclass(frozen=True, slots=True)
class RelicDefinition(CardDefinition):
    """A static definition of a relic card."""

    defense: int

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> RelicDefinition:
        """Construct a relic definition from static JSON data."""

        return cls(
            id=data["id"],
            type="relic",
            name=data["name"],
            defense=data["defense"],
        )


@dataclass
class RelicCard:
    """A relic card in the game."""

    definition: RelicDefinition
    faceup: bool = False
    favor: int = 0
    secrets: int = 0

    @property
    def id(self) -> str:
        return self.definition.id

    @property
    def type(self) -> str:
        return self.definition.type

    @property
    def name(self) -> str:
        return self.definition.name

    @property
    def defense(self) -> int:
        return self.definition.defense

    @classmethod
    def from_id(cls, card_id: str, registry: CardRegistry) -> RelicCard:
        """Construct a relic card from its id and the card registry."""

        definition = registry.get(card_id)
        if not isinstance(definition, RelicDefinition):
            raise TypeError(f"Card {definition.id!r} is not a relic definition.")
        return cls(definition=definition)

    @classmethod
    def from_state(cls, data: dict[str, Any], registry: CardRegistry) -> RelicCard:
        """Construct a relic card from game state data."""

        definition = registry.get(data["id"])
        if not isinstance(definition, RelicDefinition):
            raise TypeError(f"Card {definition.id!r} is not a relic definition.")

        return cls(
            definition=definition,
            faceup=data["faceup"],
            favor=data["favor"],
            secrets=data["secrets"],
        )

    def to_state(self) -> dict[str, Any]:
        """Return a dictionary representation of the card."""

        return {
            "id": self.id,
            "faceup": self.faceup,
            "favor": self.favor,
            "secrets": self.secrets,
        }


@dataclass(frozen=True, slots=True)
class RevealPrompt:
    """Resources to reveal when the site is flipped faceup and during setup."""

    favor: int = 0
    secrets: int = 0
    relics: int = 0

    @classmethod
    def from_definition(cls, data: dict[str, Any]) -> RevealPrompt:
        return cls(
            favor=data.get("favor", 0),
            secrets=data.get("secrets", 0),
            relics=data.get("relics", 0),
        )


@dataclass(frozen=True, slots=True)
class BurnCost:
    """Resources to burn as part of the cost to Recover a relic at a site."""

    favor: int = 0
    secrets: int = 0

    @classmethod
    def from_definition(cls, data: dict[str, Any]) -> BurnCost:
        return cls(
            favor=data.get("favor", 0),
            secrets=data.get("secrets", 0),
        )


@dataclass(frozen=True, slots=True)
class PayCost:
    """Favor to pay as part of the cost to Recover a relic at a site."""

    favor: int
    bank: Suit

    @classmethod
    def from_definition(cls, data: dict[str, Any]) -> PayCost:
        return cls(
            favor=data["favor"],
            bank=Suit(data["bank"]),
        )


@dataclass(frozen=True, slots=True)
class RecoverCost:
    """The cost to take a relic at the site with Recover."""

    burn: BurnCost | None = None
    pay: PayCost | None = None

    @classmethod
    def from_definition(cls, data: dict[str, Any]) -> RecoverCost:
        burn_data = data.get("burn")
        pay_data = data.get("pay")

        return cls(
            burn=BurnCost.from_definition(burn_data) if burn_data else None,
            pay=PayCost.from_definition(pay_data) if pay_data else None,
        )


@dataclass(frozen=True, slots=True)
class SiteDefinition(CardDefinition):
    """A static definition of a site card."""

    capacity: int
    defense: int = 1
    reveal_prompt: RevealPrompt | None = None
    recover_cost: RecoverCost | None = None

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> SiteDefinition:
        """Construct a site definition from static JSON data."""

        reveal_prompt_data = data.get("reveal_prompt")
        recover_cost_data = data.get("recover_cost")

        return cls(
            id=data["id"],
            type="site",
            name=data["name"],
            capacity=data["capacity"],
            defense=data.get("defense", 1),
            reveal_prompt=(
                RevealPrompt.from_definition(reveal_prompt_data)
                if reveal_prompt_data
                else None
            ),
            recover_cost=(
                RecoverCost.from_definition(recover_cost_data)
                if recover_cost_data
                else None
            ),
        )


@dataclass
class SiteCard:
    """A site card composed of its immutable definition and mutable state."""

    definition: SiteDefinition
    faceup: bool = False
    favor: int = 0
    secrets: int = 0
    denizens: list[DenizenCard] = field(default_factory=list)
    relics: list[RelicCard] = field(default_factory=list)

    @property
    def id(self) -> str:
        return self.definition.id

    @property
    def type(self) -> str:
        return self.definition.type

    @property
    def name(self) -> str:
        return self.definition.name

    @property
    def capacity(self) -> int:
        return self.definition.capacity

    @property
    def defense(self) -> int:
        return self.definition.defense

    @property
    def reveal_prompt(self) -> RevealPrompt | None:
        return self.definition.reveal_prompt

    @property
    def recover_cost(self) -> RecoverCost | None:
        return self.definition.recover_cost

    @classmethod
    def from_id(cls, card_id: str, registry: CardRegistry) -> SiteCard:
        """Construct a fresh site card from its id and the card registry."""

        definition = registry.get(card_id)
        if not isinstance(definition, SiteDefinition):
            raise TypeError(f"Card {definition.id!r} is not a site definition.")
        return cls(definition=definition)

    @classmethod
    def from_state(cls, data: dict[str, Any], registry: CardRegistry) -> SiteCard:
        """Construct a site card from mutable game state data."""

        definition = registry.get(data["id"])
        if not isinstance(definition, SiteDefinition):
            raise TypeError(f"Card {definition.id!r} is not a site definition.")

        return cls(
            definition=definition,
            faceup=data["faceup"],
            favor=data["favor"],
            secrets=data["secrets"],
            denizens=[
                DenizenCard.from_state(denizen, registry)
                for denizen in data["denizens"]
            ],
            relics=[
                RelicCard.from_state(relic, registry)
                for relic in data.get("relics", [])
            ],
        )

    def to_state(self) -> dict[str, Any]:
        """Return a dictionary representation of the card's mutable state."""

        return {
            "id": self.id,
            "faceup": self.faceup,
            "favor": self.favor,
            "secrets": self.secrets,
            "denizens": [denizen.to_state() for denizen in self.denizens],
            "relics": [relic.to_state() for relic in self.relics],
        }
