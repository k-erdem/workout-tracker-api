from enum import Enum
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select

class WeightUnit(str, Enum):
    kg = "kg"
    lbs = "lbs"

class WorkoutSet(SQLModel, table=True):
    # id, move_id, set_number, reps, weight, is_completed, timestamp
    id: int | None = Field(default=None, primary_key=True) # this is going to change. wrong
    # move_id: int = Field(foreign_key="workoutMove.id")
    reps: int = Field(default=0)
    unit: WeightUnit = Field(default=WeightUnit.kg)
    weight: int = Field(default=0)

class WorkoutSetCreate(SQLModel): #pydantic style input/output model. used for api inputs
    reps: int
    unit: WeightUnit
    weight: int


sqlite_file_name = "database.db"
sqlite_url = "sqlite:///" + sqlite_file_name
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]
app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.post("/set/", response_model=WorkoutSet)
def post_set(set: WorkoutSetCreate, session: SessionDep) -> WorkoutSet:
    set_db = WorkoutSet.model_validate(set)
    session.add(set_db)
    session.commit()
    session.refresh(set_db)
    return set_db

@app.get("/")
async def root():
    return {"message": "Hello World"}
