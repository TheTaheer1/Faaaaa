from app.models import Observation, Action, Reward, Info
from app.tasks import TASKS
from app.grader import Grader
from typing import Tuple, List, Optional, Dict
import copy

class PRReviewEnv:
    def __init__(self):
        self.current_task_id: Optional[str] = None
        self.state_data: Optional[Dict] = None
        self.history: List[Action] = []
        self.grader: Optional[Grader] = None

    def reset(self, task_id: str = "task-1") -> Observation:
        if task_id not in TASKS:
            raise ValueError(f"Task {task_id} not found.")
        self.current_task_id = task_id
        # Deep copy to avoid mutating the original definition
        self.state_data = copy.deepcopy(TASKS[task_id])
        self.history = []
        self.grader = Grader(TASKS[task_id])
        return self.state()

    def state(self) -> Observation:
        return Observation(**self.state_data)

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, Info]:
        if not self.state_data:
            raise RuntimeError("Environment not initialized. Call reset() first.")
        
        self.history.append(action)
        self.state_data["step_count"] += 1
        
        reward_value = 0.0
        done = False
        info_details = {}

        # Default penalties for redundant actions to encourage efficiency
        if self.state_data["step_count"] > 20:
            reward_value -= 0.05
            
        action_type = action.action_type
        
        # Determine step rewards
        if action_type == "inspect_file":
            reward_value += 0.01  # Small reward for exploring
            if action.file_path in self.state_data["ground_truth"]["files_involved"]:
                reward_value += 0.1 # Bonus for inspecting correct files
                
        elif action_type == "review_comment":
            if action.comment and len(action.comment) > 10:
                reward_value += 0.1
                self.state_data["prior_review_comments"].append(
                    f"{action.file_path if action.file_path else 'General'}:{action.line_number if action.line_number else ''} - {action.comment}"
                )
                
        elif action_type == "flag_security_issue":
            if action.file_path in self.state_data["ground_truth"]["files_involved"]:
                reward_value += 0.3
            else:
                reward_value -= 0.2 # Penalty for false flag
                
        elif action_type in ["approve", "request_changes", "close_pr"]:
            done = True
            # The final reward is mostly handled by the grader's deterministic score
            final_score = self.grader.grade(self.history, action)
            # We scale final score to a solid reward bump (e.g. +1.0 for perfect), penalty if 0
            if final_score > 0.8:
                reward_value += 1.0
            elif final_score > 0.4:
                reward_value += 0.5
            else:
                reward_value -= 1.0 # Failed task
                
            info_details["final_score"] = final_score

        reward = Reward(value=reward_value)
        info = Info(details=info_details)
        
        return self.state(), reward, done, info
