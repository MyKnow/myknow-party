from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    NEEDS_REVIEW = "needs_review"


@dataclass
class Task:
    task_id: str
    title: str
    source: str
    priority: int = 3
    status: TaskStatus = TaskStatus.PENDING
    notes: List[str] = field(default_factory=list)


@dataclass
class AgentResult:
    agent: str
    task_id: str
    status: TaskStatus
    summary: str
    evidence: List[str] = field(default_factory=list)


@dataclass
class AuditReport:
    task_id: str
    passed: bool
    findings: List[str] = field(default_factory=list)
