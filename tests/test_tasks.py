from unittest.mock import patch
from app.tasks import process_data, celery_app


# ============================================================
#  TEST 1 — Runs the task via Celery (.delay), but without sleeping
# ============================================================

@patch("app.tasks.time.sleep")
def test_process_data_runs_successfully(mock_sleep):
    """
    Tests the full task execution via Celery (eager mode),
    ensuring that:
    - it does not sleep (sleep mocked)
    - the final return is correct
    - progress runs 5 times
    """
    # enable synchronous execution (no real Celery worker needed)
    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True

    try:
        result = process_data.delay("abc")
        data = result.get()

        # final task result
        assert data["msg"] == "processed successfully"
        assert data["input"] == "abc"

        # mock_sleep was called 5 times (5 steps)
        assert mock_sleep.call_count == 5
    finally:
        celery_app.conf.task_always_eager = False
        celery_app.conf.task_eager_propagates = False


# ============================================================
#  TEST 2 — Tests only progress logic (update_state)
# ============================================================

@patch("app.tasks.time.sleep")
@patch.object(process_data, "update_state")
def test_process_data_progress_updates(mock_update_state, mock_sleep):
    """
    Tests the progress logic (update_state) for each step.
    """

    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True

    try:
        result = process_data.delay("test")
        result.get()

        # update_state should be called 5 times
        assert mock_update_state.call_count == 5

        # expected percentage values
        expected_perc = [20, 40, 60, 80, 100]

        for idx, call in enumerate(mock_update_state.call_args_list):
            kwargs = call[1]  # named arguments
            assert kwargs["state"] == "PROGRESS"
            assert kwargs["meta"]["step"] == idx + 1
            assert kwargs["meta"]["total"] == 5
            assert kwargs["meta"]["percent"] == expected_perc[idx]
    finally:
        celery_app.conf.task_always_eager = False
        celery_app.conf.task_eager_propagates = False


# ============================================================
#  TEST 3 — Simple input variations
# ============================================================

@patch("app.tasks.time.sleep")
def test_process_data_various_inputs(mock_sleep):
    """
    Tests different input values.
    """

    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True

    inputs = ["abc", "", "123", "special!@#"]

    try:
        for value in inputs:
            result = process_data.delay(value)
            data = result.get()

            assert data["input"] == value
            assert data["msg"] == "processed successfully"
    finally:
        celery_app.conf.task_always_eager = False
        celery_app.conf.task_eager_propagates = False
