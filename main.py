from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from database import engine
from env_loader import env
from src.competition import api as competion_api
from src.entry import api as entry_api
from src.user import api as user_api
from src.user.model import Base

# app = FastAPI()

app = FastAPI(debug=env("DEBUG", "false").lower() == "true")

Base.metadata.create_all(engine)

app.include_router(user_api.Router)
app.include_router(entry_api.Router)
app.include_router(competion_api.Router)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    schemes = schema.setdefault("components", {}).setdefault("securitySchemes", {})
    schemes.setdefault(
        "HTTPBearer",
        {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        },
    )

    entry_post = schema.get("paths", {}).get("/entry/", {}).get("post")
    if entry_post is not None:
        entry_post["security"] = [{"HTTPBearer": []}]

    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi


@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}


import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
