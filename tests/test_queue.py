from datetime import datetime

import pytest

from registry.models import RegistryWindow
from registry.queue import EmptyQueueError, RegistryQueue


def test_issue_ticket_assigns_sequential_numbers():
    """Юз-кейс 1: Видача талонів присвоює послідовні номери і зберігає час видачі."""
    queue = RegistryQueue()
    issued_time = datetime(2026, 12, 13, 8, 30)

    t1 = queue.issue_ticket("Іваненко О.", issued_time)
    t2 = queue.issue_ticket("Петренко М.", datetime(2026, 12, 13, 8, 32))

    assert t1.number == 1
    assert t1.patient_name == "Іваненко О."
    assert t1.issued_at == issued_time
    assert t1.called_at is None
    assert t1.window_number is None
    assert t2.number == 2


def test_call_next_follows_fifo_order():
    """Юз-кейс 2 + правило: Талони викликаються суворо в порядку видачі (FIFO)."""
    queue = RegistryQueue()
    w1 = RegistryWindow(1, "Коваленко І.")
    w2 = RegistryWindow(2, "Бондаренко О.")

    queue.issue_ticket("Перший пацієнт", datetime(2026, 12, 13, 9, 0))
    queue.issue_ticket("Другий пацієнт", datetime(2026, 12, 13, 9, 1))
    queue.issue_ticket("Третій пацієнт", datetime(2026, 12, 13, 9, 2))

    call_time = datetime(2026, 12, 13, 9, 5)
    called_first = queue.call_next(w1, call_time)
    called_second = queue.call_next(w2, datetime(2026, 12, 13, 9, 6))

    assert called_first.number == 1
    assert called_first.patient_name == "Перший пацієнт"
    assert called_first.window_number == 1
    assert called_first.called_at == call_time
    assert w1.current_ticket == called_first

    assert called_second.number == 2
    assert called_second.window_number == 2
    assert w2.current_ticket == called_second


def test_waiting_count_updates_on_issue_and_call():
    """Юз-кейс 3: Відображення актуальної кількості талонів у черзі."""
    queue = RegistryQueue()
    window = RegistryWindow(1, "Коваленко І.")

    assert queue.waiting_count() == 0

    queue.issue_ticket("Пацієнт 1", datetime(2026, 12, 13, 10, 0))
    queue.issue_ticket("Пацієнт 2", datetime(2026, 12, 13, 10, 1))
    assert queue.waiting_count() == 2

    queue.call_next(window, datetime(2026, 12, 13, 10, 5))
    assert queue.waiting_count() == 1


def test_call_from_empty_queue_raises_error():
    """Порушення правила: Спроба викликати талон із порожньої черги викидає EmptyQueueError."""
    queue = RegistryQueue()
    window = RegistryWindow(1, "Коваленко І.")

    with pytest.raises(EmptyQueueError):
        queue.call_next(window, datetime(2026, 12, 13, 10, 0))


def test_boundary_single_ticket_in_queue():
    """Граничне значення: У черзі рівно 1 талон — після виклику черга стає порожньою (0), повторний виклик падає."""
    queue = RegistryQueue()
    window = RegistryWindow(1, "Коваленко І.")

    queue.issue_ticket("Останній пацієнт", datetime(2026, 12, 13, 11, 0))
    assert queue.waiting_count() == 1

    ticket = queue.call_next(window, datetime(2026, 12, 13, 11, 1))
    assert ticket.number == 1
    assert queue.waiting_count() == 0

    with pytest.raises(EmptyQueueError):
        queue.call_next(window, datetime(2026, 12, 13, 11, 2))


def test_issue_ticket_rejects_empty_patient_name():
    """Валідація вхідних даних: Порожнє ім'я пацієнта заборонено."""
    queue = RegistryQueue()
    with pytest.raises(ValueError):
        queue.issue_ticket("   ", datetime(2026, 12, 13, 12, 0))