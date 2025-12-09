from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# --------------------------
# TEST 1: GET /
# --------------------------
def test_status_route():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"msg": "API ok"}


# --------------------------
# TEST 2: POST /process
# --------------------------
@patch("app.main.celery_app.send_task")
def test_create_task(mock_send_task):
    mock_task = MagicMock()
    mock_task.id = "fake-task-id"
    mock_send_task.return_value = mock_task

    response = client.post("/process", json={"data": "hello"})

    assert response.status_code == 200
    assert response.json() == {"task_id": "fake-task-id"}

    mock_send_task.assert_called_once_with("process_data", args=["hello"])


# --------------------------
# TEST 3: GET /result/{task_id}
# --------------------------
@patch("app.main.celery_app.AsyncResult")
def test_get_result(mock_async_result):
    mock_result = MagicMock()
    mock_result.status = "SUCCESS"
    mock_result.result = {
        "msg": "processed successfully",
        "input": "hello"
    }

    mock_async_result.return_value = mock_result

    response = client.get("/result/fake-task-id")

    assert response.status_code == 200
    assert response.json() == {
        "task_id": "fake-task-id",
        "status": "SUCCESS",
        "result": {
            "msg": "processed successfully",
            "input": "hello"
        },
    }

    mock_async_result.assert_called_once_with("fake-task-id")

# --------------------------
# TEST 4: GET /result/{task_id} with PROGRESS
# --------------------------
@patch("app.main.celery_app.AsyncResult")
def test_get_result_in_progress(mock_async_result):
    mock_result = MagicMock()
    mock_result.status = "PROGRESS"
    mock_result.result = {
        "step": 2,
        "total": 5,
        "percent": 40
    }
    mock_result.info = {
        "step": 2,
        "total": 5,
        "percent": 40
    }

    mock_async_result.return_value = mock_result

    response = client.get("/result/fake-task-id")

    assert response.status_code == 200
    assert response.json() == {
        "task_id": "fake-task-id",
        "status": "PROGRESS",
        "result": {
            "step": 2,
            "total": 5,
            "percent": 40
        },
        "progress": {
            "step": 2,
            "total": 5,
            "percent": 40
        }
    }

    mock_async_result.assert_called_once_with("fake-task-id")
