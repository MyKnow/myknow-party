from __future__ import annotations

import os

from langchain_core.runnables import RunnableLambda

from .agents import AuditorAgent, ExecutorAgent, PlannerAgent, ReporterAgent
from .messaging import DiscordWebhookMessenger
from .orchestrator import WorkflowOrchestrator


def _mock_llm(text: object) -> str:
    return "실행 초안을 생성했고, 담당자 확인 후 외부 공유를 진행합니다."


def main() -> None:
    inbox_items = [
        {"title": "주간 KPI 리포트 작성", "source": "slack", "priority": 1},
        {"title": "고객 미팅 액션 아이템 정리", "source": "gmail", "priority": 2},
        {"title": "Jira 티켓 상태 업데이트", "source": "jira", "priority": 3},
    ]

    llm = RunnableLambda(_mock_llm)
    mode = os.getenv("EXECUTOR_MODE", "caveman")
    orchestrator = WorkflowOrchestrator(
        planner=PlannerAgent(llm=llm),
        executor=ExecutorAgent(llm=llm, mode=mode),
        auditor=AuditorAgent(),
        reporter=ReporterAgent(),
    )

    _, _, brief = orchestrator.run(inbox_items)
    print(brief)

    webhook_url = os.getenv("DISCORD_WEBHOOK_URL")
    if webhook_url:
        receipt = orchestrator.notify(brief, DiscordWebhookMessenger(webhook_url=webhook_url))
        print(f"\nNotification sent: {receipt}")


if __name__ == "__main__":
    main()
