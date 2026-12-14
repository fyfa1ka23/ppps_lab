from collections import deque
from datetime import datetime
from typing import Deque, List

from .models import RegistryWindow, Ticket


class QueueError(Exception):
    """Базовий виняток модуля черги реєстратури."""


class EmptyQueueError(QueueError):
    """Помилка спроби виклику талона з порожньої черги."""


class RegistryQueue:
    """Черга в реєстратуру: обслуговування талонів суворо в порядку видачі (FIFO)."""

    def __init__(self) -> None:
        self._tickets: Deque[Ticket] = deque()
        self._next_number: int = 1

    def issue_ticket(self, patient_name: str, issued_at: datetime) -> Ticket:
        """Юз-кейс 1: Видати новий талон пацієнту."""
        if not patient_name or not patient_name.strip():
            raise ValueError("Ім'я пацієнта не може бути порожнім.")
        ticket = Ticket(
            number=self._next_number,
            patient_name=patient_name.strip(),
            issued_at=issued_at,
        )
        self._next_number += 1
        self._tickets.append(ticket)
        return ticket

    def call_next(self, window: RegistryWindow, called_at: datetime) -> Ticket:
        """Юз-кейс 2: Викликати наступний талон у порядку видачі до вказаного вікна."""
        if not self._tickets:
            raise EmptyQueueError("Неможливо викликати талон: черга порожня.")
        next_ticket = self._tickets.popleft()
        window.serve(next_ticket, called_at)
        return next_ticket

    def waiting_count(self) -> int:
        """Юз-кейс 3: Показати кількість талонів, що очікують у черзі."""
        return len(self._tickets)

    def waiting_tickets(self) -> List[Ticket]:
        """Повертає копію списку талонів у черзі в порядку їхнього виклику."""
        return list(self._tickets)