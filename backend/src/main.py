import sys
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from dotenv import load_dotenv
from sqlmodel import SQLModel
from .database.database import engine

# Import exception handlers
from .exception_handlers import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler
)

# Import models to register them with SQLModel
from .models.user import User
from .models.todo import Todo
from .models.task import Task

# Load environment variables from backend directory
# Ensure we load from the right location regardless of where the script is run from
backend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(backend_dir, '.env')

if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    # Fallback to current working directory
    load_dotenv()

def create_app() -> FastAPI:
    app = FastAPI(
        title="Todo API",
        description="Secure Todo Management API with JWT Authentication",
        version="1.0.0"
    )

    # Create tables automatically on startup
    @app.on_event("startup")
    def on_startup():
        SQLModel.metadata.create_all(bind=engine)
        print("Database tables created successfully!")

    # Register exception handlers to ensure proper JSON responses
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)

    # CORS configuration


    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Try to import and include API routes
    try:
        from .api.auth import router as auth_router
        from .api.todos import router as todos_router
        from .api.protected import router as protected_router
        from .api.tasks import router as tasks_router
        from .api.chat import router as chat_router

        # Include API routes
        app.include_router(auth_router, prefix="/api/auth", tags=["authentication"])
        app.include_router(todos_router, prefix="/api/todos", tags=["todos"])
        app.include_router(protected_router, prefix="/api/protected", tags=["protected"])
        app.include_router(tasks_router, prefix="/api/tasks", tags=["tasks"])
        app.include_router(chat_router, prefix="/api", tags=["chat"])

        print("API routes successfully loaded")
    except ImportError as e:
        print(f"Warning: Could not import API routes: {e}")
        print("This may be due to Python 3.13 compatibility issues with SQLModel/SQLAlchemy.")
        print("The server will start with basic endpoints only.")

        # Create fallback auth routes that return meaningful error messages
        @app.post("/api/auth/signin")
        def signin_fallback():
            from fastapi.responses import JSONResponse
            from fastapi import status
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"detail": "Authentication service temporarily unavailable. Please check server logs."}
            )

        @app.post("/api/auth/signup")
        def signup_fallback():
            from fastapi.responses import JSONResponse
            from fastapi import status
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"detail": "Registration service temporarily unavailable. Please check server logs."}
            )

    @app.get("/")
    def read_root():
        return {"message": "Todo API is running!"}

    @app.get("/health")
    def health_check():
        return {"status": "healthy"}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)