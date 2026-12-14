# Практикум 04. Проєктування модуля «Черга в реєстратуру»

**Дисципліна:** Принципи побудови програмних систем  
**Виконав:** студент групи ЗК-41 Завада Матвій  
**Варіант:** №4 — Черга в реєстратуру  

## Опис модуля та предметної області

Модуль моделює роботу електронної черги в реєстратурі медичного закладу:
* **Сутності:** `Ticket` (талон пацієнта), `RegistryWindow` (вікно реєстратури), `RegistryQueue` (черга).
* **Бізнес-правило:** талони викликаються до вікон реєстратури суворо в порядку їхньої видачі (**FIFO**). При спробі викликати талон із порожньої черги генерується виняток `EmptyQueueError`.
* **Реалізовані юз-кейси:**
  1. Видати талон пацієнту (`issue_ticket`).
  2. Викликати наступний талон до вікна реєстратури (`call_next`).
  3. Показати кількість талонів, що очікують у черзі (`waiting_count`).

## Діаграма класів UML

```mermaid
classDiagram
    class Ticket {
        +number: int
        +patient_name: str
        +issued_at: datetime
        +called_at: Optional[datetime]
        +window_number: Optional[int]
        +mark_called(window_number: int, called_at: datetime) void
    }

    class RegistryWindow {
        +number: int
        +operator_name: str
        +current_ticket: Optional[Ticket]
        +serve(ticket: Ticket, called_at: datetime) void
    }

    class RegistryQueue {
        -_tickets: list~Ticket~
        -_next_number: int
        +issue_ticket(patient_name: str, issued_at: datetime) Ticket
        +call_next(window: RegistryWindow, called_at: datetime) Ticket
        +waiting_count() int
        +waiting_tickets() list~Ticket~
    }

    class QueueError {
        <<Exception>>
    }

    class EmptyQueueError {
        <<Exception>>
    }

    RegistryQueue "1" o-- "*" Ticket : зберігає у порядку видачі
    RegistryWindow "1" --> "0..1" Ticket : обслуговує
    RegistryQueue ..> RegistryWindow : передає талон до вікна
    QueueError <|-- EmptyQueueError
    RegistryQueue ..> EmptyQueueError : викидає, якщо черга порожня