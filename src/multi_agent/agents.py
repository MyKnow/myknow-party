from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

from .core import AgentResult, AuditReport, Task, TaskStatus


@dataclass
class PlannerAgent:
    llm: Runnable
    name: str = "planner"

    def plan(self, raw_items: Iterable[dict]) -> List[Task]:
        tasks: List[Task] = []
        for idx, item in enumerate(raw_items, start=1):
            tasks.append(
                Task(
                    task_id=f"T-{idx:03d}",
                    title=item["title"],
                    source=item.get("source", "inbox"),
                    priority=item.get("priority", 3),
                )
            )
        tasks.sort(key=lambda t: t.priority)
        return tasks


@dataclass
class ExecutorAgent:
    llm: Runnable
    mode: str = "langchain"
    name: str = "executor"

    def execute(self, task: Task) -> AgentResult:
        task.status = TaskStatus.IN_PROGRESS
        summary = self._generate_summary(task)
        task.notes.append("auto-draft-generated")
        task.status = TaskStatus.COMPLETED
        return AgentResult(
            agent=self.name,
            task_id=task.task_id,
            status=task.status,
            summary=summary,
            evidence=[f"source={task.source}", f"mode={self.mode}"],
        )

    def _generate_summary(self, task: Task) -> str:
        if self.mode == "caveman":
            return (
                f"[CAVEMAN] {task.title}: 지금 바로 처리, 담당자 확인, 결과 공유."
            )

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "You are an operations agent. Return one concise Korean sentence."),
                (
                    "human",
                    "업무 제목: {title}\n출처: {source}\n요구사항: 실행 초안과 다음 액션을 한 문장으로 작성",
                ),
            ]
        )
        chain = prompt | self.llm
        return str(chain.invoke({"title": task.title, "source": task.source}))


@dataclass
class AuditorAgent:
    name: str = "auditor"

    def audit(self, task: Task, result: AgentResult) -> AuditReport:
        findings: List[str] = []
        if not result.summary.strip():
            findings.append("요약이 비어 있습니다.")
        if not result.evidence:
            findings.append("증빙(evidence)이 없습니다.")
        if task.priority == 1 and "approval-required" not in task.notes:
            findings.append("고우선순위 작업 승인 플래그가 없습니다.")
        return AuditReport(task_id=task.task_id, passed=not findings, findings=findings)


@dataclass
class ReporterAgent:
    name: str = "reporter"

    def summarize(self, results: List[AgentResult], audits: List[AuditReport]) -> str:
        lines = ["# Daily Automation Brief", ""]
        audit_map = {a.task_id: a for a in audits}
        for result in results:
            audit = audit_map[result.task_id]
            state = "PASS" if audit.passed else "REVIEW"
            lines.append(f"- {result.task_id} [{state}] {result.summary}")
            for finding in audit.findings:
                lines.append(f"  - finding: {finding}")
        return "\n".join(lines)
