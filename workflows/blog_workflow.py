from agent.state import WorkflowState
from agent.planner import analyze_request, create_outline
from agent.executor import generate_draft, improve_draft, generate_blog_package
from agent.validator import validate_draft


def run_blog_workflow(
    user_input: str,
    target_audience: str,
    tone: str,
    document_type: str = "blog",
) -> WorkflowState:
    """
    블로그 글 생성 워크플로우 전체를 실행한다.

    흐름:
    1. state 생성
    2. 사용자 요청 분석
    3. 아웃라인 생성
    4. 초안 생성
    5. 초안 검증
    6. 필요 시 초안 개선 반복
    7. 패키지 생성

    Args:
        user_input (str): 사용자가 입력한 요청 문자열
        target_audience (str): 글의 타겟 독자
        tone (str): 글의 문체/톤
        document_type (str, optional): 문서 타입. 기본값은 "blog"

    Returns:
        WorkflowState: 전체 워크플로우 실행 결과가 담긴 상태 객체
    """
    state = WorkflowState(
        user_input=user_input,
        document_type=document_type,
        target_audience=target_audience,
        tone=tone,
    )

    state.logs.append("Workflow 시작")

    state = analyze_request(state)
    state = create_outline(state)
    state = generate_draft(state)
    state = validate_draft(state)

    MAX_ITERATIONS = 2
    TARGET_SCORE = 85

    iteration = 0

    if state.validation and (
        not state.validation.get("is_valid", False)
        or state.validation.get("score", 0) < TARGET_SCORE
    ):
        while (
            state.validation
            and (
                not state.validation.get("is_valid", False)
                or state.validation.get("score", 0) < TARGET_SCORE
            )
            and iteration < MAX_ITERATIONS
        ):
            state.logs.append(f"현재 score: {state.validation.get('score')}")
            state.logs.append(f"개선 반복 {iteration + 1} 시작")

            state = improve_draft(state)

            # 개선된 결과를 다음 검증 대상으로 교체
            state.draft = state.improved_draft

            # 다시 검증
            state = validate_draft(state)

            iteration += 1

            state.logs.append(f"재검증 후 score: {state.validation.get('score')}")

        state.logs.append(f"개선 반복 종료 (총 {iteration}회)")
        state.logs.append(f"최종 score: {state.validation.get('score')}")
    else:
        state.logs.append("개선 단계 생략")

    state = generate_blog_package(state)
    
    state.logs.append("Workflow 완료")

    return state