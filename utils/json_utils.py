import json
from typing import Any, Dict


def sanitize_json_text(text: str) -> str:
    """
    AI 응답 문자열에서 JSON 파싱을 방해하는 불필요한 마크다운 코드블록을 제거한다.

    Args:
        text (str): AI가 반환한 원본 문자열

    Returns:
        str: JSON 파싱이 쉬워지도록 정리된 문자열
    """
    cleaned_text = text.strip()

    if cleaned_text.startswith("```json"):
        cleaned_text = cleaned_text[len("```json"):].strip()

    if cleaned_text.startswith("```"):
        cleaned_text = cleaned_text[len("```"):].strip()

    if cleaned_text.endswith("```"):
        cleaned_text = cleaned_text[:-3].strip()

    return cleaned_text


def parse_json_text(text: str) -> Dict[str, Any]:
    """
    문자열을 JSON 딕셔너리로 변환한다.

    내부적으로 sanitize_json_text()를 먼저 호출해서
    코드블록 등의 불필요한 문자를 제거한 뒤 json.loads()를 수행한다.

    Args:
        text (str): AI 응답 문자열

    Returns:
        Dict[str, Any]: 파싱된 JSON 딕셔너리

    Raises:
        ValueError: JSON 파싱에 실패했을 때 발생
    """
    cleaned_text = sanitize_json_text(text)

    try:
        parsed_data = json.loads(cleaned_text)
    except json.JSONDecodeError as error:
        raise ValueError(f"JSON 파싱 실패: {error}") from error

    if not isinstance(parsed_data, dict):
        raise ValueError("JSON 파싱 결과가 딕셔너리(dict) 형식이 아닙니다.")

    return parsed_data