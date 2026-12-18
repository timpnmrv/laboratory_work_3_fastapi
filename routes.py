from fastapi import APIRouter, Depends, Query, status

from repository import TicketRepository
from schemas import Ticket, TicketCreate, TicketPage, TicketUpdate
from service import TicketService
from settings import Settings, get_settings


router = APIRouter(prefix="/tickets", tags=["tickets"])
_repository = TicketRepository()


def get_repository() -> TicketRepository:
    return _repository


def get_service(
    repository: TicketRepository = Depends(get_repository),
    settings: Settings = Depends(get_settings),
) -> TicketService:
    return TicketService(repository, settings)


@router.post("", response_model=Ticket, status_code=status.HTTP_201_CREATED, summary="Создать тикет")
async def create_ticket(payload: TicketCreate, service: TicketService = Depends(get_service)):
    return service.create_ticket(payload)


@router.get("", response_model=TicketPage, summary="Получить список тикетов")
async def list_tickets(
    sort_by: str = Query("created_at", pattern="^(created_at|priority)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int | None = Query(None, ge=1),
    service: TicketService = Depends(get_service),
):
    return service.list_tickets(sort_by, order, page, page_size)


@router.get(
    "/{ticket_id}",
    response_model=Ticket,
    summary="Получить тикет по id",
    responses={404: {"description": "Тикет не найден"}},
)
async def get_ticket(ticket_id: int, service: TicketService = Depends(get_service)):
    return service.get_ticket(ticket_id)


@router.patch(
    "/{ticket_id}",
    response_model=Ticket,
    summary="Изменить часть данных тикета",
    responses={
        404: {"description": "Тикет не найден"},
        409: {"description": "Переход запрещён"},
    },
)
async def update_ticket(
    ticket_id: int,
    changes: TicketUpdate,
    service: TicketService = Depends(get_service),
):
    return service.update_ticket(ticket_id, changes)


@router.delete(
    "/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить тикет",
    responses={404: {"description": "Тикет не найден"}},
)
async def delete_ticket(ticket_id: int, service: TicketService = Depends(get_service)):
    service.delete_ticket(ticket_id)
