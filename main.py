from datetime import datetime

from registry import EmptyQueueError, RegistryQueue, RegistryWindow


def main() -> None:
    queue = RegistryQueue()
    window_1 = RegistryWindow(number=1, operator_name="Коваленко І. М.")
    window_2 = RegistryWindow(number=2, operator_name="Бондаренко О. В.")

    print("=== Юз-кейс 1: Видача талонів пацієнтам ===")
    t1 = queue.issue_ticket("Іваненко Петро", datetime(2026, 12, 13, 9, 0))
    t2 = queue.issue_ticket("Сидоренко Марія", datetime(2026, 12, 13, 9, 2))
    t3 = queue.issue_ticket("Мельник Андрій", datetime(2026, 12, 13, 9, 5))
    for ticket in (t1, t2, t3):
        print(
            f"Видано талон №{ticket.number} для «{ticket.patient_name}» "
            f"о {ticket.issued_at.strftime('%H:%M')}"
        )

    print("\n=== Юз-кейс 3: Перевірка кількості талонів у черзі ===")
    print(f"Зараз у черзі очікують: {queue.waiting_count()} талони(ів)")

    print("\n=== Юз-кейс 2: Виклик талонів до вікон у порядку видачі ===")
    called_1 = queue.call_next(window_1, datetime(2026, 12, 13, 9, 6))
    print(
        f"Вікно №{window_1.number} ({window_1.operator_name}) викликало "
        f"талон №{called_1.number} ({called_1.patient_name})"
    )

    called_2 = queue.call_next(window_2, datetime(2026, 12, 13, 9, 7))
    print(
        f"Вікно №{window_2.number} ({window_2.operator_name}) викликало "
        f"талон №{called_2.number} ({called_2.patient_name})"
    )

    called_3 = queue.call_next(window_1, datetime(2026, 12, 13, 9, 10))
    print(
        f"Вікно №{window_1.number} ({window_1.operator_name}) викликало "
        f"талон №{called_3.number} ({called_3.patient_name})"
    )
    print(f"Залишилось у черзі: {queue.waiting_count()}")

    print("\n=== Демонстрація порушення правила (виклик із порожньої черги) ===")
    try:
        queue.call_next(window_2, datetime(2026, 12, 13, 9, 12))
    except EmptyQueueError as err:
        print(f"Перехоплено виняток {type(err).__name__}: {err}")


if __name__ == "__main__":
    main()