from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.api.routes import router
from backend.core.config import Settings
from backend.core.errors import LabError
from backend.services.gemini import Gemini
from backend.services.retrieval import Retriever


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="RAG Answer Quality Lab", version="0.1.0")
    app.state.settings = settings
    app.state.retriever = Retriever(settings)
    app.state.gemini = Gemini(settings)
    app.include_router(router)

    @app.exception_handler(LabError)
    async def service_error(request: Request, exc: LabError) -> JSONResponse:
        return JSONResponse(status_code=exc.status, content={"detail": str(exc)})

    return app


app = create_app()
