from openai import OpenAI
from core.config import OPENAI_API_KEY, MODEL_NAME, DEFAULT_TEMPERATURE


client = OpenAI(api_key=OPENAI_API_KEY)


def call_llm(prompt: str) -> str:
    """
    주어진 프롬프트를 OpenAI 모델에 전달하고, 생성된 텍스트 응답을 반환한다.

    Args:
        prompt (str): AI에게 전달할 지시문 문자열

    Returns:
        str: AI가 생성한 응답 텍스트

    Raises:
        ValueError: 응답에서 텍스트를 추출할 수 없을 때 발생
        Exception: OpenAI API 호출 자체에 실패했을 때 발생
    """
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=DEFAULT_TEMPERATURE,
        )
    except Exception as error:
        raise Exception(f"LLM 호출 실패: {error}") from error

    message = response.choices[0].message
    content = message.content

    if content is None or not isinstance(content, str):
        raise ValueError("LLM 응답에서 유효한 텍스트를 찾을 수 없습니다.")

    return content.strip()