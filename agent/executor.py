from agent.state import WorkflowState
from utils.json_utils import parse_json_text
from core.llm import call_llm


def build_draft_prompt(state: WorkflowState) -> str:
    """
    analysis와 outline을 바탕으로 블로그 초안 생성을 위한 프롬프트를 만든다.

    Args:
        state (WorkflowState): analysis와 outline이 채워진 상태 객체

    Returns:
        str: 초안 생성용 프롬프트 문자열
    """
    return f"""
너는 초보자도 이해하기 쉬운 블로그 글을 작성하는 전문 콘텐츠 작가다.

아래 정보를 바탕으로 완성도 있는 블로그 초안을 작성해라.

[분석 결과]
{state.analysis}

[아웃라인]
{state.outline}

작성 규칙:
1. 타겟 독자에 맞게 쉽게 설명해라.
2. tone에 맞는 문체를 유지해라.
3. introduction, sections, conclusion 흐름이 자연스럽게 이어지도록 작성해라.
4. sections의 heading과 summary를 반영해라.
5. 너무 짧지 않게, 각 섹션마다 충분한 설명을 포함해라.

출력은 블로그 본문 텍스트만 반환해라.
설명문, JSON, 마크다운 코드블록은 절대 포함하지 마라.
""".strip()


def build_improvement_prompt(state: WorkflowState) -> str:
    """
    draft와 validation 결과를 바탕으로 개선 프롬프트를 생성한다.

    Args:
        state (WorkflowState): draft와 validation이 채워진 상태 객체

    Returns:
        str: 초안 개선용 프롬프트 문자열
    """
    return f"""
너는 블로그 글을 수정하고 개선하는 전문 에디터다.

아래 초안과 검증 결과를 참고하여, 문제점을 반영한 개선된 블로그 글을 다시 작성해라.

[기존 초안]
{state.draft}

[검증 결과]
{state.validation}

수정 규칙:
1. 검증 결과의 issues를 반드시 반영해라.
2. 기존 글의 장점은 유지해라.
3. 더 자연스럽고 읽기 쉽게 다듬어라.
4. target audience와 tone을 유지해라.
5. 완성된 블로그 본문만 반환해라.

설명문, JSON, 마크다운 코드블록은 절대 포함하지 마라.
""".strip()


def build_package_prompt(state: WorkflowState) -> str:
    """
    draft 결과를 바탕으로 패키지를 생성하기 위한 프롬프트를 만든다.
    
    Args:
        state (WorkflowState): draft 또는 improved_draft이 채워진 상태 객체

    Returns:
        str: 패키지 생성용 프롬프트 문자열
    """
    return f"""
너는 블로그 콘텐츠를 최종 정리하는 전문가다.

아래 글을 바탕으로 블로그 게시용 패키지를 만들어라.

[최종 글]
{state.improved_draft or state.draft}

다음 항목을 반드시 JSON 형식으로 생성해라.

1. title: 클릭을 유도할 수 있는 블로그 제목
2. summary: 2~3문장 요약
3. tags: 검색 최적화를 고려한 태그 5개
4. content: 블로그에 바로 올릴 수 있도록 markdown 형식으로 정리한 최종 본문
5. image_prompt: 썸네일 이미지 생성용 프롬프트
6. table: 제품 리뷰, 비교, 분석형 글이라면 반드시 비교표를 생성해라. 비교표가 필요 없는 주제라면 빈 리스트를 반환해라.
7. slug: URL에 사용할 영문 slug
8. meta_description: 검색 결과 미리보기용 설명문
9. category: 글의 성격에 맞는 블로그 카테고리
10. quick_summary: 사용자가 빠르게 이해할 수 있도록 핵심 내용을 bullet point 4~5개로 정리

content 작성 규칙:
- 제목은 절대 포함하지 마라
- 큰 섹션은 markdown h2 형식(`## 섹션명`)으로 작성해라.

- 각 문단은 2~3문장 단위로 끊어라.
- 한 문단은 최대 3줄을 넘지 않도록 작성해라.
- 문단 사이에는 반드시 한 줄 이상의 공백을 넣어라.

- 중요한 내용은 bullet point (`-`) 형태로 정리해라.
- 나열 가능한 정보는 리스트로 표현해라.

- 전체 글은 “모바일에서 읽기 쉬운 구조”를 기준으로 작성해라.

image_prompt 작성 규칙:
- 프롬프트를 한글로 작성해라.

table 작성 규칙:
현재 제품명은 다음과 같다:
{state.analysis.get("product_name", "현재 제품")}

가능하다면 비교 대상 제품명도 함께 추론하여 사용해라.
- 제품 리뷰, 비교, 분석 주제라면 반드시 table을 생성해라.
- table은 리스트 형태로 작성해라.
- 최소 3개 이상의 비교 항목을 포함해라.

- 반드시 다음 구조를 따라라:
  - 첫 번째 컬럼: "항목"
  - 두 번째 컬럼: 현재 제품의 실제 이름
  - 세 번째 컬럼: 비교 대상 제품의 실제 이름

- "현재 제품", "비교 대상" 같은 일반적인 이름을 사용하지 마라.
- 반드시 실제 제품명을 컬럼 키로 사용해라.

table 예시:
[
  {{
    "항목": "디스플레이",
    "갤럭시S25 울트라": "6.8인치 AMOLED, 120Hz",
    "갤럭시S24 울트라": "6.7인치 AMOLED, 120Hz"
  }}
]

quick_summary 작성 규칙:
- 4~5개의 bullet point로 작성해라.
- 각 항목은 한 줄로 간결하게 작성해라.
- 장점, 단점, 특징이 골고루 포함되도록 해라.
- 이모지는 포함하지 마라.

반드시 아래 JSON 형식만 반환해라.
설명문, 마크다운 코드블록, 추가 문장은 절대 포함하지 마라.

{{
  "title": "...",
  "summary": "...",
  "tags": ["...", "...", "...", "...", "..."],
  "content": "...",
  "image_prompt": "...",
  "table": [],
  "slug": "...",
  "meta_description": "...",
  "category": "..."
  "quick_summary": []
}}
""".strip()


def generate_draft(state: WorkflowState) -> WorkflowState:
    """
    analysis와 outline을 기반으로 블로그 초안을 생성하여 state.draft에 저장한다.

    Args:
        state (WorkflowState): analysis와 outline이 채워진 상태 객체

    Returns:
        WorkflowState: draft가 채워진 상태 객체

    Raises:
        ValueError: analysis 또는 outline이 없을 때 발생
    """
    if state.analysis is None:
        raise ValueError("초안을 생성하려면 먼저 analysis가 필요합니다.")

    if state.outline is None:
        raise ValueError("초안을 생성하려면 먼저 outline이 필요합니다.")

    prompt = build_draft_prompt(state)
    response_text = call_llm(prompt)

    state.draft = response_text
    state.logs.append("generate_draft 완료")

    return state


def generate_blog_package(state: WorkflowState) -> WorkflowState:
    """
    draft를 기반으로 블로그 게시용 패키지를 생성하여 state.blog_package에 저장한다.

    Args:
        state (WorkflowState): draft 또는 improved_draft가 포함된 상태 객체

    Returns:
        WorkflowState: blog_package가 채워진 상태 객체

    Raises:
        ValueError: draft가 존재하지 않을 경우 발생
    """

    if not state.draft:
        raise ValueError("패키지를 생성하려면 draft가 필요합니다.")

    prompt = build_package_prompt(state)
    response_text = call_llm(prompt)
    package_data = parse_json_text(response_text)

    state.blog_package = package_data
    state.logs.append("generate_blog_package 완료")

    return state


def improve_draft(state: WorkflowState) -> WorkflowState:
    """
    draft와 validation을 기반으로 개선된 초안을 생성하여 state.improved_draft에 저장한다.

    Args:
        state (WorkflowState): draft와 validation이 채워진 상태 객체

    Returns:
        WorkflowState: improved_draft가 채워진 상태 객체

    Raises:
        ValueError: draft 또는 validation이 없을 때 발생
    """
    if state.draft is None:
        raise ValueError("초안을 개선하려면 먼저 draft가 필요합니다.")

    if state.validation is None:
        raise ValueError("초안을 개선하려면 먼저 validation이 필요합니다.")

    prompt = build_improvement_prompt(state)
    response_text = call_llm(prompt)

    state.improved_draft = response_text
    state.logs.append("improve_draft 완료")

    return state