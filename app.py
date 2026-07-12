# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles

# from backend.routes.upload import router as upload_router
# from backend.routes.audit import router as audit_router
# from backend.routes.history import router as history_router
# from backend.routes.dashboard import router as dashboard_router
# from backend.routes.report import router as report_router

# from backend.database.db import engine
# from backend.database.models import Base


# app = FastAPI(
#     title="Freight Invoice Audit Agent",
#     version="1.0.0"
# )

# # app.add_middleware(
# #     CORSMiddleware,
# #     allow_origins=[
# #         "http://127.0.0.1:5500",
# #         "http://localhost:5500"
# #     ],
# #     allow_credentials=True,
# #     allow_methods=["*"],
# #     allow_headers=["*"],
# # )

# app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Create database tables
# Base.metadata.create_all(bind=engine)


# # Register routes
# app.include_router(upload_router)
# app.include_router(audit_router)
# app.include_router(history_router)
# app.include_router(dashboard_router)
# app.include_router(report_router)

# # @app.get("/")
# # def home():
# #     return {
# #         "message": "Freight Invoice Audit Agent is running"
# #     }
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.routes.upload import router as upload_router
from backend.routes.audit import router as audit_router
from backend.routes.history import router as history_router
from backend.routes.dashboard import router as dashboard_router
from backend.routes.report import router as report_router

from backend.database.db import engine
from backend.database.models import Base

app = FastAPI(
    title="Freight Invoice Audit Agent",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

# API routes
app.include_router(upload_router)
app.include_router(audit_router)
app.include_router(history_router)
app.include_router(dashboard_router)
app.include_router(report_router)

# Serve CSS, JS, images, etc.
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Serve index.html
@app.get("/")
def home():
    return FileResponse("frontend/index.html")