import re
from datetime import datetime, timedelta
from typing import List, Optional, Dict

import requests

from config import Config


class NotionClient:
    """노션 API 클라이언트"""

    def __init__(self):
        self.headers = Config.get_notion_headers()

    def query_database(
        self, database_id: str, filter_condition: Optional[Dict] = None
    ) -> List[Dict]:
        """
        노션 데이터베이스 쿼리
        
        Args:
            database_id: 노션 데이터베이스 ID
            filter_condition: 필터 조건 (선택)
            
        Returns:
            페이지 리스트
        """
        url = f"https://api.notion.com/v1/databases/{database_id}/query"

        payload = {}
        if filter_condition:
            payload["filter"] = filter_condition

        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get('results', [])
        except requests.exceptions.RequestException as e:
            print(f"노션 API 요청 오류: {e}")
            return []
    
    def get_today_todos(self) -> List[str]:
        """
        오늘의 할일 목록 가져오기 (스케줄 DB 기반).

        - NOTION_SCHEDULE_DATABASE_ID 에서 오늘 날짜의 일정만 조회
        - 카테고리 == "카페" 이면서 제목이 카페알바-/카페대타/알바대타 패턴인 것은
          카페 알바/대타 판단용으로만 쓰고, 오늘 할일 목록에서는 제외

        Returns:
            할일 문자열 리스트
        """
        database_id = Config.NOTION_SCHEDULE_DATABASE_ID
        if not database_id:
            return []

        today = datetime.now().date().isoformat()

        filter_condition: Dict = {
            "property": "날짜",
            "date": {
                "equals": today,
            },
        }

        results = self.query_database(database_id, filter_condition)

        todos: List[str] = []

        for page in results:
            properties = page.get("properties", {})

            # 카테고리 확인
            category_prop = properties.get("카테고리", {})
            cat_name = ""
            select_val = category_prop.get("select")
            if select_val:
                cat_name = select_val.get("name", "") or ""

            # 제목/내용 텍스트 추출
            title_prop = (
                properties.get("내용", {})
                or properties.get("제목", {})
                or properties.get("이름", {})
            )
            title_text = ""
            if title_prop:
                if "title" in title_prop:
                    arr = title_prop.get("title") or []
                    if arr:
                        title_text = arr[0].get("plain_text", "") or ""
                elif "rich_text" in title_prop:
                    arr = title_prop.get("rich_text") or []
                    if arr:
                        title_text = arr[0].get("plain_text", "") or ""

            if not title_text:
                continue

            normalized = title_text.replace(" ", "")

            # 카페 카테고리이면서 카페알바-/카페대타/알바대타 패턴이면
            # 오늘 할일 리스트에서는 제외 (알바 전용)
            if cat_name == "카페":
                if (
                    normalized.startswith("카페알바-")
                    or normalized.startswith("카페대타")
                    or normalized.startswith("알바대타")
                ):
                    continue

            todos.append(title_text)

        return todos[:10]  # 최대 10개만 반환

    def get_tomorrow_todos(self) -> List[str]:
        """
        내일의 할일 목록 가져오기 (스케줄 DB 기반).

        - NOTION_SCHEDULE_DATABASE_ID 에서 내일 날짜의 일정만 조회
        - 카테고리 == "카페" 이면서 제목이 카페알바-/카페대타/알바대타 패턴인 것은
          카페 알바/대타 판단용으로만 쓰고, 일정 목록에서는 제외

        Returns:
            할일 문자열 리스트
        """
        database_id = Config.NOTION_SCHEDULE_DATABASE_ID
        if not database_id:
            return []

        tomorrow = (datetime.now().date() + timedelta(days=1)).isoformat()

        filter_condition: Dict = {
            "property": "날짜",
            "date": {
                "equals": tomorrow,
            },
        }

        results = self.query_database(database_id, filter_condition)

        todos: List[str] = []

        for page in results:
            properties = page.get("properties", {})

            # 카테고리 확인
            category_prop = properties.get("카테고리", {})
            cat_name = ""
            select_val = category_prop.get("select")
            if select_val:
                cat_name = select_val.get("name", "") or ""

            # 제목/내용 텍스트 추출
            title_prop = (
                properties.get("내용", {})
                or properties.get("제목", {})
                or properties.get("이름", {})
            )
            title_text = ""
            if title_prop:
                if "title" in title_prop:
                    arr = title_prop.get("title") or []
                    if arr:
                        title_text = arr[0].get("plain_text", "") or ""
                elif "rich_text" in title_prop:
                    arr = title_prop.get("rich_text") or []
                    if arr:
                        title_text = arr[0].get("plain_text", "") or ""

            if not title_text:
                continue

            normalized = title_text.replace(" ", "")

            # 카페 카테고리이면서 카페알바-/카페대타/알바대타 패턴이면
            # 일정 리스트에서는 제외 (알바 전용)
            if cat_name == "카페":
                if (
                    normalized.startswith("카페알바-")
                    or normalized.startswith("카페대타")
                    or normalized.startswith("알바대타")
                ):
                    continue

            todos.append(title_text)

        return todos[:10]  # 최대 10개만 반환

    def get_today_cafe_alba_info(self) -> Dict[str, Optional[object]]:
        """
        오늘의 카페 알바/대타 정보 가져오기.

        NOTION_SCHEDULE_DATABASE_ID 기준으로, 카테고리가 "카페" 인 일정 중
        제목이 "카페알바-" 또는 "카페대타..."/"알바대타..." 인 항목을 검사한다.

        Returns:
            {
                "has_basic": bool,          # 카페알바- 로 시작하는 일정 존재 여부
                "has_sub": bool,            # 카페대타.../알바대타... 일정 존재 여부
                "sub_start_hour": Optional[int],  # 대타 시작 시(hour), 없으면 None
            }
        """
        info: Dict[str, Optional[object]] = {
            "has_basic": False,
            "has_sub": False,
            "sub_start_hour": None,
        }

        database_id = Config.NOTION_SCHEDULE_DATABASE_ID
        if not database_id:
            return info

        today = datetime.now().date().isoformat()

        # 오늘 날짜 기준 스케줄 전체 조회
        filter_condition: Dict = {
            "property": "날짜",
            "date": {
                "equals": today,
            },
        }

        results = self.query_database(database_id, filter_condition)

        for page in results:
            properties = page.get("properties", {})

            # 카테고리 확인 (select 이름이 "카페" 인 것만)
            category_prop = properties.get("카테고리", {})
            cat_name = ""
            select_val = category_prop.get("select")
            if select_val:
                cat_name = select_val.get("name", "") or ""
            if cat_name != "카페":
                continue

            # 제목/내용 텍스트 추출
            title_prop = (
                properties.get("내용", {})
                or properties.get("제목", {})
                or properties.get("이름", {})
            )
            title_text = ""
            if title_prop:
                if "title" in title_prop:
                    arr = title_prop.get("title") or []
                    if arr:
                        title_text = arr[0].get("plain_text", "") or ""
                elif "rich_text" in title_prop:
                    arr = title_prop.get("rich_text") or []
                    if arr:
                        title_text = arr[0].get("plain_text", "") or ""

            if not title_text:
                continue

            normalized = title_text.replace(" ", "")

            # 카페 알바 기본 근무
            if normalized.startswith("카페알바-"):
                info["has_basic"] = True
                continue

            # 카페 대타: 카페대타17~23-6 또는 알바대타17~23-6 형식
            if normalized.startswith("카페대타") or normalized.startswith("알바대타"):
                pattern = r"^(?:카페대타|알바대타)(?P<start>\d{1,2})~(?P<end>\d{1,2})-(?P<total>\d+)$"
                m = re.match(pattern, normalized)
                start_hour: Optional[int]
                if m:
                    try:
                        start_hour = int(m.group("start"))
                    except (TypeError, ValueError):
                        start_hour = None
                else:
                    start_hour = None

                info["has_sub"] = True
                # 여러 개가 있을 경우 가장 이른 시간(또는 첫 번째 것)을 사용
                if start_hour is not None:
                    prev = info["sub_start_hour"]
                    if prev is None or start_hour < prev:
                        info["sub_start_hour"] = start_hour

        return info
