import streamlit as st

from workflows.blog_workflow import run_blog_workflow


st.set_page_config(
    page_title="AI Workflow Agent",
    page_icon="🤖",
    layout="wide",
)


st.title("🤖 AI Workflow Agent")
st.write("사용자 요청을 분석하고, 구조를 설계한 뒤, 초안을 생성하고 검증 및 개선까지 수행하는 블로그 작성 워크플로우입니다.")


user_input = st.text_area(
    "어떤 블로그 글을 만들고 싶은지 입력하세요",
    placeholder="예: 초보자를 위한 파이썬 학습 가이드를 친근한 톤으로 작성해줘",
    height=150,
)

target_audience = st.text_input(
    "타겟 독자",
    placeholder="예: 초보자",
)

tone = st.selectbox(
    "글의 톤을 선택하세요",
    options=["친근한", "전문적인", "설득력 있는", "간결한"],
)

run_button = st.button("워크플로우 실행")


if run_button:
    if not user_input.strip():
        st.warning("블로그 요청 내용을 입력해주세요.")
    elif not target_audience.strip():
        st.warning("타겟 독자를 입력해주세요.")
    else:
        with st.spinner("워크플로우 실행 중입니다..."):
            try:
                result_state = run_blog_workflow(
                    user_input=user_input,
                    target_audience=target_audience,
                    tone=tone,
                )

                st.success("워크플로우 실행 완료!")

                tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
                    ["분석 결과", "아웃라인", "초안", "검증 결과", "개선본", "패키지", "로그"]
                )

                with tab1:
                    st.subheader("분석 결과")
                    st.json(result_state.analysis)

                with tab2:
                    st.subheader("아웃라인")
                    st.json(result_state.outline)

                with tab3:
                    st.subheader("생성된 초안")
                    st.write(result_state.draft)

                with tab4:
                    st.subheader("검증 결과")
                    st.json(result_state.validation)

                with tab5:
                    st.subheader("개선된 초안")
                    if result_state.improved_draft:
                        st.write(result_state.improved_draft)
                    else:
                        st.info("검증 결과상 개선이 필요하지 않아 개선 단계가 생략되었습니다.")

                with tab6:
                    st.subheader("블로그 패키지")

                    package = result_state.blog_package

                    if package:
                        st.markdown("### 📝 제목")
                        st.write(package.get("title"))

                        st.markdown("### 📌 핵심 요약")
                        st.success(package.get("summary"))

                        st.markdown("### 🏷 태그")
                        tags = package.get("tags", [])
                        for tag in tags:
                            st.markdown(f"`#{tag}`")

                        st.markdown("### 🖼 이미지 프롬프트")
                        st.code(package.get("image_prompt"))

                        st.markdown("### 🔗 Slug")
                        st.write(package.get("slug"))

                        st.markdown("### 🧾 Meta Description")
                        st.write(package.get("meta_description"))

                        st.markdown("### 📂 Category")
                        st.write(package.get("category"))

                        st.markdown("### 💡 한눈에 보기")

                        quick_summary = package.get("quick_summary", [])

                        if quick_summary:
                            st.success("\n".join([f"- {item}" for item in quick_summary]))
                        else:
                            st.info("요약 정보가 없습니다.")

                        content = package.get("content", "")
                        st.markdown("### 📄 본문")
                        st.markdown(content)

                        if package.get("table"):
                            st.markdown("### 📊 비교표")
                            st.table(package.get("table"))
                        else:
                            st.info("비교형 주제가 아니라 table이 비어 있습니다.")
                    else:
                        st.warning("블로그 패키지가 생성되지 않았습니다.")

                with tab7:
                    st.subheader("실행 로그")
                    for log in result_state.logs:
                        st.write(f"- {log}")

            except Exception as error:
                st.error(f"오류가 발생했습니다: {error}")