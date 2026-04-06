from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class WorkflowState:
    # ===== 사용자 입력 =====
    user_input: str
    document_type: str
    target_audience: str
    tone: str

    # ===== 단계별 결과 =====
    analysis: Optional[Dict[str, Any]] = None
    outline: Optional[Dict[str, Any]] = None
    draft: Optional[str] = None
    validation: Optional[Dict[str, Any]] = None
    improved_draft: Optional[str] = None
    blog_package: Optional[Dict[str, Any]] = None

    # ===== 디버깅 로그 =====
    logs: List[str] = field(default_factory=list)