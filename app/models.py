from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any

class Observation(BaseModel):
    pr_id: str
    title: str
    description: str
    changed_files: List[str]
    unified_diff: str
    code_context: Dict[str, str] = Field(default_factory=dict, description="File paths to complete file contents")
    test_results: str
    ci_status: str
    lint_errors: List[str]
    security_warnings: List[str]
    prior_review_comments: List[str]
    available_actions: List[str]
    step_count: int

class Action(BaseModel):
    action_type: Literal[
        "review_comment", 
        "request_changes", 
        "approve", 
        "run_tests", 
        "inspect_file", 
        "flag_security_issue", 
        "ask_for_context", 
        "close_pr"
    ]
    file_path: Optional[str] = None
    comment: Optional[str] = None
    line_number: Optional[int] = None
    issue_type: Optional[str] = None
    severity: Optional[str] = None

class Reward(BaseModel):
    value: float

class Info(BaseModel):
    details: Dict[str, Any] = Field(default_factory=dict)
