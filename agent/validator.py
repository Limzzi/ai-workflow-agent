from agent.state import WorkflowState
from core.llm import call_llm
from utils.json_utils import parse_json_text


def build_validation_prompt(state: WorkflowState) -> str:
    """
    draft 검증용 프롬프트를 생성한다.

    Args:
        state (WorkflowState): draft, analysis, outline이 채워진 상태 객체

    Returns:
        str: 검증용 프롬프트 문자열
    """
    return f"""
너는 블로그 글의 품질을 검사하는 전문 에디터다.

아래 정보를 바탕으로 블로그 초안을 평가해라.

[분석 결과]
{state.analysis}

[아웃라인]
{state.outline}

[초안]
{state.draft}

평가 기준:
1. target_audience에 맞게 쉽게 설명되었는가?
2. tone이 일관되게 유지되었는가?
3. outline의 introduction, sections, conclusion이 잘 반영되었는가?
4. 각 section의 핵심 내용이 충분히 설명되었는가?
5. 전체 글의 흐름이 자연스럽고 읽기 쉬운가?
6. score는 0~100 사이 정수로 평가, 100에 가까울수록 완성도가 높은 글이다.
7. is_valid는 score가 85 이상이라면 true, 아니면 false로 설정해라.

반드시 아래 JSON 형식만 반환해라.
설명문, 마크다운 코드블록, 추가 문장은 절대 포함하지 마라.

{{
    "is_valid": true,
    "score": 0,
    "strengths": [
        "강점 1",
        "강점 2"
    ],
    "issues": [
        "문제점 1",
        "문제점 2"
    ],
    "improvement_suggestions": [
        "개선 제안 1",
        "개선 제안 2"
    ]
}}
""".strip()


def validate_draft(state: WorkflowState) -> WorkflowState:
    """
    draft를 검증하고, 결과를 state.validation에 저장한다.

    Args:
        state (WorkflowState): draft, analysis, outline이 채워진 상태 객체

    Returns:
        WorkflowState: validation이 채워진 상태 객체

    Raises:
        ValueError: draft, analysis, outline 중 하나라도 없을 때 발생
    """
    if state.analysis is None:
        raise ValueError("초안을 검증하려면 먼저 analysis가 필요합니다.")

    if state.outline is None:
        raise ValueError("초안을 검증하려면 먼저 outline이 필요합니다.")

    if state.draft is None:
        raise ValueError("초안을 검증하려면 먼저 draft가 필요합니다.")

    prompt = build_validation_prompt(state)
    response_text = call_llm(prompt)
    validation_data = parse_json_text(response_text)

    state.validation = validation_data
    state.logs.append("validate_draft 완료")

    return state