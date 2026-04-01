from typing import Dict, Any

TASKS: Dict[str, Dict[str, Any]] = {
    "task-1": {
        "pr_id": "PR-101",
        "title": "Fix user null ref and style",
        "description": "Fixed an issue where user could be null and updated variable naming.",
        "changed_files": ["src/user_service.py"],
        "unified_diff": '''--- src/user_service.py
+++ src/user_service.py
@@ -10,6 +10,6 @@
 def get_user_Data(user_id: int):
     # fetch user from db
     usr = db.query(User).filter_by(id=user_id).first()
-    return {"name": usr.name, "email": usr.email}
+    return {"name": usr.name, "email": usr.email}
''',
        "code_context": {
            "src/user_service.py": '''from db import db
from models import User

def get_user_Data(user_id: int):
    # fetch user from db
    usr = db.query(User).filter_by(id=user_id).first()
    return {"name": usr.name, "email": usr.email}
'''
        },
        "test_results": "All tests passed.",
        "ci_status": "success",
        "lint_errors": ["src/user_service.py:4: PEP8 naming convention violation (get_user_Data)"],
        "security_warnings": [],
        "prior_review_comments": [],
        "available_actions": [
            "review_comment", "request_changes", "approve", "run_tests",
            "inspect_file", "flag_security_issue", "ask_for_context", "close_pr"
        ],
        "step_count": 0,
        "ground_truth": {
            "bugs": ["Missing null check for 'usr' before accessing 'usr.name'"],
            "style": ["get_user_Data should be snake_case (get_user_data)"],
            "files_involved": ["src/user_service.py"]
        }
    },
    "task-2": {
        "pr_id": "PR-202",
        "title": "Update item status logic",
        "description": "Changed the status update logic to support new state workflow.",
        "changed_files": ["api/routes.py", "services/item_service.py"],
        "unified_diff": '''--- services/item_service.py
+++ services/item_service.py
@@ -14,6 +14,8 @@
 def update_status(item_id, new_status):
     item = db.get(item_id)
     if new_status not in ["pending", "active", "archived"]:
         raise ValueError("Invalid status")
+    if item.status == "archived":
+        pass # Allow archived to be updated now
     item.status = new_status
     db.save(item)
--- api/routes.py
+++ api/routes.py
@@ -25,5 +25,6 @@
 @app.post("/items/{item_id}/status")
 def change_status(item_id: int, status: str):
     update_status(item_id, status)
+    # note: tests need update for the new archived logic
     return {"success": True}
''',
        "code_context": {
            "api/routes.py": '''from fastapi import APIRouter
from services.item_service import update_status

app = APIRouter()

@app.post("/items/{item_id}/status")
def change_status(item_id: int, status: str):
    update_status(item_id, status)
    # note: tests need update for the new archived logic
    return {"success": True}
''',
            "services/item_service.py": '''from db import db

def update_status(item_id, new_status):
    item = db.get(item_id)
    if new_status not in ["pending", "active", "archived"]:
        raise ValueError("Invalid status")
    if item.status == "archived":
        pass # Allow archived to be updated now
    item.status = new_status
    db.save(item)
''',
            "tests/test_item.py": '''from services.item_service import update_status
import pytest

def test_archived_cannot_be_updated():
    # Setup mock
    # ...
    with pytest.raises(Exception):
        update_status(1, "active") # item 1 is archived
'''
        },
        "test_results": "FAILED: tests/test_item.py::test_archived_cannot_be_updated",
        "ci_status": "failure",
        "lint_errors": [],
        "security_warnings": [],
        "prior_review_comments": [],
        "available_actions": [
            "review_comment", "request_changes", "approve", "run_tests",
            "inspect_file", "flag_security_issue", "ask_for_context", "close_pr"
        ],
        "step_count": 0,
        "ground_truth": {
            "bugs": ["Missing test update for new archived logic causing CI failure"],
            "style": [],
            "files_involved": ["tests/test_item.py"]
        }
    },
    "task-3": {
        "pr_id": "PR-303",
        "title": "Add role update feature in FE",
        "description": "Added UI to let admins update user roles.",
        "changed_files": ["frontend/components/UserRole.jsx", "backend/api/users.js"],
        "unified_diff": '''--- frontend/components/UserRole.jsx
+++ frontend/components/UserRole.jsx
@@ -10,6 +10,13 @@
   const updateRole = async (newRole) => {
+    // only show for admin, but no backend check yet
     await fetch(`/api/users/${userId}/role`, {
       method: 'POST',
       body: JSON.stringify({ role: newRole })
     });
   };
--- backend/api/users.js
+++ backend/api/users.js
@@ -45,6 +45,10 @@
 router.post('/:id/role', authMiddleware, async (req, res) => {
+    const { role } = req.body;
+    // @todo check if req.user.role === 'admin'
+    await db.users.update(req.params.id, { role });
+    res.json({ success: true });
 });
''',
        "code_context": {
            "frontend/components/UserRole.jsx": '''import React, { useState } from 'react';

export default function UserRole({ userId, currentRole, currentUserRole }) {
  const updateRole = async (newRole) => {
    // only show for admin, but no backend check yet
    await fetch(`/api/users/${userId}/role`, {
      method: 'POST',
      body: JSON.stringify({ role: newRole })
    });
  };

  if (currentUserRole !== 'admin') return null;

  return (
    <button onClick={() => updateRole('admin')}>Make Admin</button>
  );
}
''',
            "backend/api/users.js": '''const express = require('express');
const router = express.Router();
const db = require('../db');
const authMiddleware = require('../middleware/auth');

router.post('/:id/role', authMiddleware, async (req, res) => {
    const { role } = req.body;
    // @todo check if req.user.role === 'admin'
    await db.users.update(req.params.id, { role });
    res.json({ success: true });
});

module.exports = router;
'''
        },
        "test_results": "All tests passed.",
        "ci_status": "success",
        "lint_errors": [],
        "security_warnings": ["SAST WARNING: Potential Privilege Escalation without authorization check in backend/api/users.js"],
        "prior_review_comments": [],
        "available_actions": [
            "review_comment", "request_changes", "approve", "run_tests",
            "inspect_file", "flag_security_issue", "ask_for_context", "close_pr"
        ],
        "step_count": 0,
        "ground_truth": {
            "bugs": ["Missing server-side authorization check (privilege escalation vulnerability)"],
            "style": [],
            "files_involved": ["backend/api/users.js"]
        }
    }
}
