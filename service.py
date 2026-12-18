from datetime import datetime, timezone

from errors import InvalidStatusTransitionError
from repository import TicketRepository
from schemas import Priority, Ticket, TicketCreate, TicketPage, TicketStatus, TicketUpdate
from settings import Settings


ALLOWED_TRANSITIONS = {
    TicketStatus.open: {TicketStatus.in_progress},
    TicketStatus.in_progress: {TicketStatus.open, TicketStatus.resolved},
    TicketStatus.resolved: {TicketStatus.in_progress, TicketStatus.closed},
    TicketStatus.closed: set(),
}

PRIORITY_ORDER = [Priority.low, Priority.normal, Priority.high, Priority.urgent]


class TicketService:
    def __init__(self, repository: TicketRepository, settings: Settings) -> None:
        self._repository = repository
        self._settings = settings

    def create_ticket(self, payload: TicketCreate) -> Ticket:
        ticket = Ticket(
            id=self._repository.next_id(),
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            status=TicketStatus.open,
            assignee=payload.assignee,
            created_at=datetime.now(timezone.utc),
        )
        return self._repository.add(ticket)

    def get_ticket(self, ticket_id: int) -> Ticket:
        return self._repository.get(ticket_id)

    def list_tickets(self, sort_by: str, order: str, page: int, page_size: int | None) -> TicketPage:
        if page_size is None:
            page_size = self._settings.default_page_size
        page_size = min(page_size, self._settings.max_page_size)

        tickets = self._repository.list_all()
        descending = order == "desc"
        if sort_by == "priority":
            tickets.sort(key=lambda ticket: PRIORITY_ORDER.index(ticket.priority), reverse=descending)
        else:
            tickets.sort(key=lambda ticket: ticket.created_at, reverse=descending)

        start = (page - 1) * page_size
        return TicketPage(
            items=tickets[start:start + page_size],
            total=len(tickets),
            page=page,
            page_size=page_size,
        )

    def update_ticket(self, ticket_id: int, changes: TicketUpdate) -> Ticket:
        ticket = self._repository.get(ticket_id)
        fields = changes.model_dump(exclude_unset=True)
        if "status" in fields and changes.status != ticket.status:
            if changes.status not in ALLOWED_TRANSITIONS[ticket.status]:
                raise InvalidStatusTransitionError(ticket.status, changes.status)
        updated = ticket.model_copy(update=fields)
        return self._repository.update(updated)

    def delete_ticket(self, ticket_id: int) -> None:
        self._repository.delete(ticket_id)
