from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple

from .agents import AuditorAgent, ExecutorAgent, PlannerAgent, ReporterAgent
from .core import AgentResult, AuditReport
from .messaging import Messenger


@dataclass
class WorkflowOrchestrator:
    planner: PlannerAgent
    executor: ExecutorAgent
    auditor: AuditorAgent
    reporter: ReporterAgent

    def run(self, raw_items: Iterable[dict]) -> Tuple[List[AgentResult], List[AuditReport], str]:
        tasks = self.planner.plan(raw_items)
        results: List[AgentResult] = []
        audits: List[AuditReport] = []

        for task in tasks:
            result = self.executor.execute(task)
            audit = self.auditor.audit(task, result)
            if not audit.passed:
                task.status = task.status.NEEDS_REVIEW
            results.append(result)
            audits.append(audit)

        brief = self.reporter.summarize(results, audits)
        return results, audits, brief

    def notify(self, brief: str, messenger: Messenger) -> str:
        return messenger.send(brief)
