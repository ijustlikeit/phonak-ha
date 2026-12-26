"""Hearing program selector for Phonak hearing aids."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import ACTION_PROGRAM, PROGRAM_NAMES, PROGRAM_STREAMING, SIDES, TERRA_PROGRAM_NAMES
from .coordinator import AidState, PhonakConfigEntry
from .entity import PhonakEntity

# Programs that can be picked; the streaming program is entered by the aid itself.
SELECTABLE = {pid: name for pid, name in PROGRAM_NAMES.items() if pid != PROGRAM_STREAMING}


def selectable_programs(profile: str | None) -> dict[int, str]:
    """Return the programs supported by the detected device profile."""
    return TERRA_PROGRAM_NAMES if profile == "terra" else SELECTABLE


def program_name(program: int, profile: str | None = None) -> str:
    names = TERRA_PROGRAM_NAMES if profile == "terra" else PROGRAM_NAMES
    return names.get(program, f"Program {program:#04x}")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PhonakConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(PhonakProgram(coordinator, side, "program") for side in SIDES)


class PhonakProgram(PhonakEntity, SelectEntity):
    """Active hearing program. Changing it switches both aids, like myPhonak."""

    @property
    def programs(self) -> dict[int, str]:
        return selectable_programs(self.aid.model_profile if self.aid else None)

    @property
    def current_option(self) -> str | None:
        data = self.aid
        if not data or data.program is None:
            return None
        return program_name(data.program, data.model_profile)

    @property
    def options(self) -> list[str]:
        options = list(self.programs.values())
        # Show programs we can't select (streaming, unknown ids) while they're active.
        if (current := self.current_option) is not None and current not in options:
            options.append(current)
        return options

    async def async_select_option(self, option: str) -> None:
        if (program := {name: pid for pid, name in self.programs.items()}.get(option)) is None:
            raise HomeAssistantError(f"{option} can't be selected; the hearing aid enters it itself")

        def update(data: AidState) -> None:
            data.program = program

        self.send(ACTION_PROGRAM, program, both=True, apply=update)
