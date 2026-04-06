from agent.state import WorkflowState
from core.llm import call_llm
from utils.json_utils import parse_json_text


def build_analysis_prompt(state: WorkflowState) -> str:
    """
    사용자 입력을 분석하기 위한 프롬프트를 생성한다.

    Args:
        state (WorkflowState): 현재 워크플로우 상태 객체

    Returns:
        str: 분석용 프롬프트 문자열
    """
    return f"""
너는 사용자의 글쓰기 요청을 분석하는 AI 기획자다.

아래 사용자 요청을 읽고, 글 작성에 필요한 핵심 정보를 JSON 형식으로 정리해라.

[사용자 요청]
{state.user_input}

[문서 타입]
{state.document_type}

[타겟 독자]
{state.target_audience}

[톤]
{state.tone}

반드시 아래 JSON 형식만 반환해라.
설명문, 마크다운 코드블록, 추가 문장은 절대 포함하지 마라.

{{
    "task": "문서의 작업 목적",
    "topic": "글의 핵심 주제",
    "goal": "이 글을 통해 달성하려는 목표",
    "target_audience": "{state.target_audience}",
    "tone": "{state.tone}",
    "keywords": ["핵심 키워드1", "핵심 키워드2", "핵심 키워드3"]
}}
""".strip()


def build_outline_prompt(state: WorkflowState) -> str:
    """
    analysis 결과를 바탕으로 글의 아웃라인을 생성하기 위한 프롬프트를 만든다.

    Args:
        state (WorkflowState): analysis 값이 채워진 워크플로우 상태 객체

    Returns:
        str: 아웃라인 생성용 프롬프트 문자열
    """
    return f"""
너는 블로그 글 구조를 설계하는 콘텐츠 전략가다.

아래 분석 결과를 바탕으로, 초보자도 이해하기 쉬운 블로그 아웃라인을 JSON 형식으로 작성해라.

[분석 결과]
{state.analysis}

반드시 아래 JSON 형식만 반환해라.
설명문, 마크다운 코드블록, 추가 문장은 절대 포함하지 마라.

{{
    "title": "블로그 제목",
    "introduction": "도입부에서 다룰 내용 요약",
    "sections": [
        {{
            "heading": "섹션 제목 1",
            "summary": "이 섹션에서 설명할 핵심 내용"
        }},
        {{
            "heading": "섹션 제목 2",
            "summary": "이 섹션에서 설명할 핵심 내용"
        }},
        {{
            "heading": "섹션 제목 3",
            "summary": "이 섹션에서 설명할 핵심 내용"
        }}
    ],
    "conclusion": "마무리에서 전달할 핵심 메시지"
}}
""".strip()


def analyze_request(state: WorkflowState) -> WorkflowState:
    """
    사용자 요청을 분석하여 state.analysis에 저장한다.

    Args:
        state (WorkflowState): 현재 워크플로우 상태 객체

    Returns:
        WorkflowState: analysis가 채워진 상태 객체
    """
    prompt = build_analysis_prompt(state)
    response_text = call_llm(prompt)
    analysis_data = parse_json_text(response_text)

    state.analysis = analysis_data
    state.logs.append("analyze_request 완료")

    return state


def create_outline(state: WorkflowState) -> WorkflowState:
    """
    analysis 결과를 기반으로 글의 아웃라인을 생성하여 state.outline에 저장한다.

    Args:
        state (WorkflowState): analysis가 채워진 워크플로우 상태 객체

    Returns:
        WorkflowState: outline이 채워진 상태 객체

    Raises:
        ValueError: analysis 값이 없을 때 발생
    """
    if state.analysis is None:
        raise ValueError("아웃라인을 생성하려면 먼저 analysis가 필요합니다.")

    prompt = build_outline_prompt(state)
    response_text = call_llm(prompt)
    outline_data = parse_json_text(response_text)

    state.outline = outline_data
    state.logs.append("create_outline 완료")

    return state