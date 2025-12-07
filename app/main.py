from fastapi import FastAPI
from .tasks import celery_app
from .config import settings

app = FastAPI()

@app.get("/")
def status():
    return {"msg": "API ok"}

@app.post("/process")
def create_task(payload: dict):
    data = payload.get("data", "")
    task = celery_app.send_task("process_data", args=[data])
    return {"task_id": task.id}

@app.get("/result/{task_id}")
def get_result(task_id: str):
    print(F"REDIS RESULT: {settings.CELERY_RESULT_BACKEND}")
    result = celery_app.AsyncResult(task_id)
    response = {
        "task_id": task_id,
        "status": result.status,
        "result": result.result,
    }

    # if task is still in progress, include progress info
    if result.status == "PROGRESS":
        response["progress"] = result.info  # data from update_state

    return response
