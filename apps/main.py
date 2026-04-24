from fastapi import FastAPI
from . import models
from .database import engine
from .routers import post, user, auth, vote
from .config import settings
from fastapi.middleware.cors import CORSMiddleware


# models.Base.metadata.create_all(bind=engine)  # don't need because we are now using alembic for db migration

app = FastAPI()
# origins = ["*"]  # if u want to set a public API
origins = ["https://www.google.com", "https://www.youtube.com"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# automatic documentation that comes from Swagger UI: 120.0.0.1:8000/docs

# our project's functionality isn't changed, we just splitted all of our routes or path operations into different files using router object
# and then we import them just by calling app.include_router(specific router within the file)
app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)

@app.get("/")
async def root():
    return {"message": "Hello Worlddddd"}



