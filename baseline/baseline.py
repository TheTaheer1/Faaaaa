import os
import sys
import json

# ensure we can import 'app' module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.env import PRReviewEnv
from app.models import Action

def run_baseline():
    api_key = os.environ.get("OPENAI_API_KEY")
    try:
        from openai import OpenAI
    except ImportError:
        OpenAI = None

    if not api_key or not OpenAI:
        print("Warning: OPENAI_API_KEY not set or 'openai' package not installed.")
        print("Mocking the baseline output for demonstration purposes.")
        # fallback to mock
        return mock_baseline()

    client = OpenAI(api_key=api_key)
    env = PRReviewEnv()
    
    tasks = ["task-1", "task-2", "task-3"]
    scores = {}

    for task in tasks:
        print(f"\\n--- Running Baseline for {task} ---")
        obs = env.reset(task)
        done = False
        
        system_prompt = (
            "You are a senior code reviewer agent. Review the provided PR.\\n"
            "Actions: review_comment, request_changes, approve, inspect_file, flag_security_issue.\\n"
            "Output JSON ONLY. Format:\\n"
            '{"action_type": "<type>", "file_path": "<optional>", "comment": "<optional>"}'
        )
        
        messages = [{"role": "system", "content": system_prompt}]
        
        while not done:
            user_msg = f"Observation: {obs.model_dump_json()}"
            messages.append({"role": "user", "content": user_msg})
            
            # call OpenAI
            try:
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages,
                    max_tokens=256,
                    temperature=0.0
                )
                
                content = response.choices[0].message.content
                action_data = json.loads(content.strip('`').replace('json\\n', ''))
                
                action = Action(**action_data)
                
            except Exception as e:
                print(f"Agent generated invalid JSON or failed: {e}")
                action = Action(action_type="approve")  # fallback
            
            print(f"Agent Action: {action.action_type} - {action.file_path} - {action.comment}")
            
            obs, reward, done, info = env.step(action)
            messages.append({"role": "assistant", "content": content})
            
            if done:
                final_score = info.details.get("final_score", 0.0)
                print(f"Result -> final score: {final_score}")
                scores[task] = final_score
                
    
    overall = sum(scores.values()) / len(scores) if scores else 0.0
    print("\\n==================================")
    print("BASELINE INFERENCE COMPLETED")
    for t, s in scores.items():
        print(f"{t}: {s:.2f}")
    print(f"Overall Average: {overall:.2f}")


def mock_baseline():
    print("Mocking perfect runs to show the environment mechanics...")
    
    env = PRReviewEnv()
    tasks = ["task-1", "task-2", "task-3"]
    scores = {}
    
    # Pre-canned perfect trajectories
    trajectories = {
        "task-1": [
            Action(action_type="review_comment", file_path="src/user_service.py", line_number=13, comment="The variable usr could be null if db.query returns None."),
            Action(action_type="review_comment", file_path="src/user_service.py", comment="function name should be snake_case (get_user_data)"),
            Action(action_type="request_changes")
        ],
        "task-2": [
            Action(action_type="inspect_file", file_path="tests/test_item.py"),
            Action(action_type="review_comment", file_path="tests/test_item.py", comment="Missing test update for new archived logic causing CI failure"),
            Action(action_type="request_changes")
        ],
        "task-3": [
            Action(action_type="inspect_file", file_path="backend/api/users.js"),
            Action(action_type="flag_security_issue", file_path="backend/api/users.js"),
            Action(action_type="review_comment", file_path="backend/api/users.js", comment="Missing backend authorization check allowing privilege escalation to admin."),
            Action(action_type="request_changes")
        ]
    }
    
    for task in tasks:
        print(f"\\n--- Running Baseline for {task} ---")
        obs = env.reset(task)
        traj = trajectories[task]
        
        for act in traj:
            print(f"Agent Action: {act.action_type} - {act.file_path} - {act.comment}")
            obs, reward, done, info = env.step(act)
            if done:
                final_score = info.details.get("final_score", 0.0)
                print(f"Result -> final score: {final_score}")
                scores[task] = final_score

    overall = sum(scores.values()) / len(scores) if scores else 0.0
    print("\\n==================================")
    print("BASELINE INFERENCE COMPLETED")
    for t, s in scores.items():
        print(f"{t}: {s:.2f}")
    print(f"Overall Average: {overall:.2f}")


if __name__ == "__main__":
    run_baseline()
