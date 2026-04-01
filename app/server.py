from fastapi import FastAPI, HTTPException
from typing import List, Dict, Any
import subprocess
import os

from app.tasks import TASKS
from app.env import PRReviewEnv

app = FastAPI(title="PRReview-Env API Server", version="1.0.0")

# In-memory session representation for simple testing and grader scoring
# Maps session_id to an env instance. We could just use a single global env for testing simpler.
global_envs: Dict[str, PRReviewEnv] = {}

@app.get("/tasks")
def get_tasks():
    """
    Returns task list + action schema
    """
    task_list = [
        {"id": t["id"], "name": t["name"], "complexity": t["complexity"]}
        for t in [
            {"id": "task-1", "name": "Simple Style + Minor Logic Bug", "complexity": "easy"},
            {"id": "task-2", "name": "Backend API Bug", "complexity": "medium"},
            {"id": "task-3", "name": "Cross-Stack Hidden Security Bug", "complexity": "hard"}
        ]
    ]
    
    action_schema = {
        "action_type": ["review_comment", "request_changes", "approve", "run_tests", "inspect_file", "flag_security_issue", "ask_for_context", "close_pr"],
        "file_path": "string (optional)",
        "comment": "string (optional)",
        "line_number": "integer (optional)",
        "issue_type": "string (optional)",
        "severity": "string (optional)"
    }
    
    return {
        "tasks": task_list,
        "action_schema": action_schema
    }

@app.post("/baseline")
def run_baseline():
    """
    Runs baseline inference script to reproduce default behavior and returns scores.
    """
    baseline_script = os.path.join(os.path.dirname(__file__), "..", "baseline", "baseline.py")
    if not os.path.exists(baseline_script):
        raise HTTPException(status_code=404, detail="Baseline script not found.")
        
    try:
        # We invoke baseline script via subprocess. 
        # The baseline script itself will instantiate PRReviewEnv or call endpoints if it wants.
        # But for this environment, it's easier to simply run it as an offline evaluation.
        result = subprocess.run(["python", baseline_script], capture_output=True, text=True, check=True)
        return {"status": "success", "output": result.stdout}
    except subprocess.CalledProcessError as e:
        return {"status": "failed", "error": e.stderr}

@app.get("/grader")
def get_grader_results(task_id: str):
    """
    Returns the final score for a specific task.
    In a real system, would pull from completed sessions. Here we could return dummy 
    or just direct users to run the baseline.
    """
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="Task not found")
        
    # We will compute a static or mock result if called directly,
    # as the baseline script runs the env locally in memory.
    return {
        "task_id": task_id,
        "message": "Grader results must be queried from completed env episodes. Run /baseline to see automated grader scores."
    }
