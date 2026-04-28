from fastapi import FastAPI

app = FastAPI()


@app.get("/users")
def get_users():
    return [{"id": 1, "name": "Ana"}, {"id": 2, "name": "Luis"}]


@app.get("/users/{id}")
def get_user(id: int):
    return {"id": id, "name": f"Usuario{id}"}


@app.get("/search")
def search(q: str = ""):
    return {"query": q, "results": []}