from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Ticket:
    """Талон пацієнта в електронній черзі."""

    number: int
    patient_name: str
    issued_at: datetime
    called_at: Optional[datetime] = None
    window_number: Optional[int] = None

    def mark_called(self, window_number: int, called_at: datetime) -> None:
        self.window_number = window_number
        self.called_at = called_at


@dataclass
class RegistryWindow:
    """Вікно реєстратури, яке приймає пацієнтів за талонами."""

    number: int
    operator_name: str
    current_ticket: Optional[Ticket] = None

    def serve(self, ticket: Ticket, called_at: datetime) -> None:
        ticket.mark_called(self.number, called_at)
        self.current_ticket = ticket