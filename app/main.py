# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from app.database import engine, Base
# from app.routes import (
#     company,
#     project,
#     company_user,
#     task,
#     user,
#     leave,
#     project_allocation,
#     task_workout,
#     timesheet,
#     auth,
#     user_groups,
# )

# Base.metadata.create_all(bind=engine)

# app = FastAPI(
#     title="Timesheet App",
#     description="A role-based Timesheet and Project Management API",
#     version="1.0.0",
# )

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(auth.router)
# app.include_router(user.router)
# app.include_router(user_groups.router)
# app.include_router(company.router)
# app.include_router(company_user.router)
# app.include_router(project.router)
# app.include_router(project_allocation.router)
# app.include_router(task.router)
# app.include_router(task_workout.router)
# app.include_router(timesheet.router)
# app.include_router(leave.router)

# @app.get("/")
# def root():
#     return {"message": "🚀 Timesheet App API is running!"}



from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles   

from app.database import engine, Base
from app.routes import (
    company,
    project,
    company_user,
    task,
    user,
    leave,
    project_allocation,
    task_workout,
    timesheet,
    auth,
    user_groups,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Timesheet App",
    description="A role-based Timesheet and Project Management API",
    version="1.0.0",
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(user_groups.router)
app.include_router(company.router)
app.include_router(company_user.router)
app.include_router(project.router)
app.include_router(project_allocation.router)
app.include_router(task.router)
app.include_router(task_workout.router)
app.include_router(timesheet.router)
app.include_router(leave.router)

@app.get("/")
def root():
    return {"message": "🚀 Timesheet App API is running!"}
