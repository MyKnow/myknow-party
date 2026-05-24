# myknow-party

LangChain 기반 멀티 에이전트 업무 자동화/점검 MVP입니다.

## 구성

- `src/multi_agent/core.py`: 작업 상태, 결과, 체크 항목 데이터 모델
- `src/multi_agent/agents.py`: 역할별 에이전트(Planner, Executor, Auditor, Reporter)
- `src/multi_agent/orchestrator.py`: 워크플로 오케스트레이터 + 알림 전송
- `src/multi_agent/messaging.py`: Discord/iMessage/카톡 메시징 어댑터
- `src/multi_agent/demo.py`: LangChain Runnable 기반 샘플 실행

## 설치

```bash
python3 -m pip install -r requirements.txt
```

## 빠른 실행 (Caveman 모드 기본)

```bash
python3 -m src.multi_agent.demo
```

## 모드

- `EXECUTOR_MODE=caveman` (기본): 규칙 기반의 단순/안정 실행 문장 생성
- `EXECUTOR_MODE=langchain`: LangChain 프롬프트 체인으로 실행 문장 생성

예시:

```bash
EXECUTOR_MODE=langchain python3 -m src.multi_agent.demo
```

## 연락 채널 연동

현재는 **Discord Webhook**을 즉시 사용 가능하게 구현했습니다.

```bash
DISCORD_WEBHOOK_URL='https://discord.com/api/webhooks/...' python3 -m src.multi_agent.demo
```

- iMessage/카카오톡은 인터페이스와 스텁을 제공하며, 각 플랫폼 인증/브리지 환경 구성 후 구현 확장 가능합니다.

## 자동화 루프

1. Planner가 업무를 분해하고 우선순위를 부여
2. Executor가 Caveman 또는 LangChain 방식으로 실행 초안을 생성
3. Auditor가 체크리스트 기반으로 통과/수정 필요 판정
4. Reporter가 일일 브리핑 형태로 결과를 요약
5. (선택) 메시지 채널로 브리핑 전송
