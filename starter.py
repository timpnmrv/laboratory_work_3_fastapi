import uvicorn
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from errors import InvalidStatusTransitionError, TicketNotFoundError
from routes import router


app = FastAPI(title="HelpDesk Lite")
app.include_router(router)


@app.exception_handler(TicketNotFoundError)
async def handle_not_found(request: Request, exc: TicketNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})


@app.exception_handler(InvalidStatusTransitionError)
async def handle_invalid_transition(request: Request, exc: InvalidStatusTransitionError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
