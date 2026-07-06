from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.utils import get_openapi

from app.routes import auth, chat, documents, upload, legal
from app.database import engine
from app import models

# ------------------------
# Create app
# ------------------------
app = FastAPI(
    title="AI Legal Assistant",
    version="0.1.0",
    description="Backend API for the AI Legal Assistant project",
)

# ------------------------
# Custom OpenAPI to add JWT bearer security
# ------------------------
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description="Backend API for the AI Legal Assistant project",
        routes=app.routes,
    )

    # Add bearerAuth security scheme (so Swagger shows the Authorize button)
    security_scheme = {
        "bearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }

    if "components" not in openapi_schema:
        openapi_schema["components"] = {}
    if "securitySchemes" not in openapi_schema["components"]:
        openapi_schema["components"]["securitySchemes"] = {}

    openapi_schema["components"]["securitySchemes"].update(security_scheme)
    # Apply this security globally (Swagger will send the token to protected endpoints)
    openapi_schema["security"] = [{"bearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# ------------------------
# Static files (generated PDFs, etc.)
# ------------------------
app.mount(
    "/generated_docs",
    StaticFiles(directory="app/generated_docs"),
    name="generated_docs",
)

# ------------------------
# CORS configuration
# ------------------------
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------
# Include routers
# ------------------------
app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(upload.router)
app.include_router(legal.router)

# ------------------------
# Create tables on startup
# ------------------------
@app.on_event("startup")
def on_startup():
    models.Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")

# ------------------------
# Root endpoint
# ------------------------
@app.get("/")
def root():
    return {"message": "AI Legal Assistant Backend Running!"}