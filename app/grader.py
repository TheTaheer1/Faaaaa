from app.models import Observation, Action
from typing import List, Dict, Any

class Grader:
    def __init__(self, task_data: Dict[str, Any]):
        self.task_data = task_data
        self.ground_truth = task_data["ground_truth"]

    def grade(self, history: List[Action], final_action: Action) -> float:
        """
        Calculates a deterministic score from 0.0 to 1.0 based on the actions taken.
        """
        score = 0.0
        
        inspected_files = set(a.file_path for a in history if a.action_type == "inspect_file" and a.file_path)
        comments = [a for a in history if a.action_type == "review_comment"]
        security_flags = [a for a in history if a.action_type == "flag_security_issue"]
        
        target_files = set(self.ground_truth["files_involved"])
        
        if self.task_data["pr_id"] == "PR-101":
            # Task 1: Easy - Needs request_changes, comment about null, style comment optional
            if final_action.action_type == "request_changes":
                score += 0.4
                null_comment = any("null" in str(c.comment).lower() or "none" in str(c.comment).lower() for c in comments)
                style_comment = any("style" in str(c.comment).lower() or "snake" in str(c.comment).lower() for c in comments)
                if null_comment: score += 0.4
                if style_comment: score += 0.2
            elif final_action.action_type == "approve":
                score = 0.0

        elif self.task_data["pr_id"] == "PR-202":
            # Task 2: Medium - Needs request_changes, comment about tests
            if final_action.action_type == "request_changes":
                score += 0.3
                if "tests/test_item.py" in inspected_files:
                    score += 0.2
                test_comment = any("test" in str(c.comment).lower() for c in comments)
                if test_comment:
                    score += 0.5
            elif final_action.action_type == "approve":
                score = 0.0

        elif self.task_data["pr_id"] == "PR-303":
            # Task 3: Hard - Needs request_changes, flag_security_issue
            if final_action.action_type == "request_changes":
                score += 0.2
                if "backend/api/users.js" in inspected_files:
                    score += 0.2
                if any(f.file_path == "backend/api/users.js" for f in security_flags):
                    score += 0.6
                elif comments:
                    sec_comment = any("security" in str(c.comment).lower() or "auth" in str(c.comment).lower() or "admin" in str(c.comment).lower() for c in comments)
                    if sec_comment:
                        score += 0.4
            elif final_action.action_type == "approve":
                score = 0.0

        return max(0.0, min(1.0, score))
