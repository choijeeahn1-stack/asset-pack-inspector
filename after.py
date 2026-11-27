from abc import ABC, abstractmethod
from dataclasses import dataclass
import json
@dataclass
class AssetItem:
    asset_id: str
    name: str
    kind: str
    size_kb: int
    status: str = "ready"
class PackPolicy(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    @property
    @abstractmethod
    def max_single_kb(self) -> int:
        pass
    @property
    @abstractmethod
    def max_total_kb(self) -> int:
        pass
    def allowed_kinds(self) -> set[str] | None:
        return None
class WebPackPolicy(PackPolicy):
    @property
    def name(self) -> str:
        return "web"
    @property
    def max_single_kb(self) -> int:
        return 512
    @property
    def max_total_kb(self) -> int:
        return 2048
class DesktopPackPolicy(PackPolicy):
    @property
    def name(self) -> str:
        return "desktop"
    @property
    def max_single_kb(self) -> int:
        return 4096
    @property
    def max_total_kb(self) -> int:
        return 16384
class ReportWriter:
    def __init__(self, path: str = "after_report.json"):
        self.path = path
    def write(self, payload: dict) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    def read(self) -> dict | None:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return None
def validate_assets(assets: list[AssetItem]) -> tuple[bool, str]:
    if not isinstance(assets, list) or len(assets) == 0:
        return False, "오류: 에셋 목록이 비어 있습니다."
    for item in assets:
        if not isinstance(item.size_kb, (int, float)) or isinstance(item.size_kb, bool) or item.size_kb < 0:
            return False, f"오류: 잘못된 용량 값입니다 ({item.name})."
    return True, ""
class PackagerService:
    def __init__(self, writer: ReportWriter, policies: dict[str, PackPolicy] | None = None):
        self.writer = writer
        self.policies = policies or {
            "web": WebPackPolicy(),
            "desktop": DesktopPackPolicy(),
        }
    def pack(self, assets: list[AssetItem], target: str) -> tuple[bool, str, dict | None]:
        ok, err = validate_assets(assets)
        if not ok:
            return False, err, None
        policy = self.policies.get(target)
        if policy is None:
            return False, f"오류: 지원하지 않는 대상입니다 ({target}).", None
        allowed = policy.allowed_kinds()
        included: list[str] = []
        excluded: list[dict] = []
        total_kb = 0
        for item in assets:
            if item.status == "draft":
                excluded.append({"id": item.asset_id, "reason": "draft_status"})
                continue
            if allowed is not None and item.kind not in allowed:
                excluded.append({"id": item.asset_id, "reason": "unsupported_kind"})
                continue
            if item.size_kb > policy.max_single_kb:
                excluded.append({"id": item.asset_id, "reason": "exceeds_single_limit"})
                continue
            if total_kb + item.size_kb > policy.max_total_kb:
                excluded.append({"id": item.asset_id, "reason": "exceeds_total_limit"})
                continue
            included.append(item.asset_id)
            total_kb += item.size_kb
        result = {
            "target": policy.name,
            "included_ids": included,
            "excluded": excluded,
            "total_kb": total_kb,
            "within_total_limit": total_kb <= policy.max_total_kb,
        }
        self.writer.write(result)
        return True, f"완료: {len(included)}개 포함, {total_kb}KB", result