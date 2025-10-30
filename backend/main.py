import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.database import init_db
from app.api import auth, candidates
from app.config import settings

# Import telegram bot or stub based on configuration
if settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_BOT_TOKEN != "":
    try:
        from app.telegram_bot import run_bot
    except Exception as e:
        print(f"Warning: Could not import Telegram bot: {e}")
        from app.telegram_bot_stub import run_bot
else:
    from app.telegram_bot_stub import run_bot


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and start Telegram bot on startup"""
    # Initialize database
    init_db()
    print("Database initialized")
    
    # Start Telegram bot in background
    if app.state.telegram_task is None:
        app.state.telegram_task = asyncio.create_task(run_bot())
        print("Telegram bot task created")
    
    yield
    
    # Cleanup on shutdown
    if app.state.telegram_task:
        app.state.telegram_task.cancel()
        try:
            await app.state.telegram_task
        except asyncio.CancelledError:
            pass


# Create FastAPI app
app = FastAPI(
    title="AI HR Recruiter API",
    description="Automated HR recruitment system with AI agents",
    version="1.0.0",
    lifespan=lifespan
)

# Initialize telegram task state
app.state.telegram_task = None

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(candidates.router)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "AI HR Recruiter",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
