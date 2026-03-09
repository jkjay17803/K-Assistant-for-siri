import random
from datetime import datetime
from typing import Optional, List

from config.messages import (
    MORNING_MESSAGES,
    WEEKDAYS,
    CLOSING_MESSAGE,
    ALBA_BASIC_MESSAGE,
    ALBA_BOTH_MESSAGE,
    ALBA_SUB_MESSAGE_WITH_TIME,
)
from services.notion_client import NotionClient
from formatters.result_good_morning import (
    GoodMorningContext,
    build_good_morning_message,
)


class GoodMorningService:
    """GoodMorning 메시지 생성 및 포맷팅 서비스"""

    def __init__(self):
        self.notion_client = NotionClient()
    
    def get_random_message(self) -> str:
        """랜덤 굿모닝 메시지 선택"""
        return random.choice(MORNING_MESSAGES)
    
    def get_date_info(self) -> tuple[str, str]:
        """
        오늘의 날짜와 요일 반환
        
        Returns:
            (날짜 문자열, 요일 문자열) 튜플
        """
        now = datetime.now()
        date_str = f"{now.month}월 {now.day}일"
        weekday_str = WEEKDAYS[now.weekday()]
        return date_str, weekday_str
    
    def format_sleep_time(self, sleep_seconds: Optional[float]) -> str:
        """
        수면 시간 포맷팅
        
        Args:
            sleep_seconds: 수면 시간 (초 단위)
            
        Returns:
            포맷팅된 수면 시간 문자열
        """
        if sleep_seconds is None:
            return "알 수 없음"

        total_minutes = int(sleep_seconds // 60)
        hours, minutes = divmod(total_minutes, 60)

        if hours == 0:
            return f"{minutes}분"
        if minutes == 0:
            return f"{hours}시간"
        return f"{hours}시간 {minutes}분"
    
    def format_rainfall_probability(self, rainfall_probability: Optional[float]) -> str:
        """
        강수 확률 포맷팅
        
        Args:
            rainfall_probability: 강수 확률 (0~100)
            
        Returns:
            포맷팅된 강수 확률 문자열
        """
        if rainfall_probability is None:
            return "확인 불가"

        clamped = max(0.0, min(100.0, rainfall_probability))
        return f"{clamped:.0f}%"
    
    def format_todos(self, todos: List[str]) -> str:
        """
        할일 목록 포맷팅
        
        Args:
            todos: 할일 문자열 리스트
            
        Returns:
            포맷팅된 할일 문자열
        """
        if not todos:
            return "오늘 예정된 일정이 없어요."

        formatted = ", ".join(todos)
        return f"오늘 예정된 일정은 다음과 같습니다.\n{formatted}"
    
    def generate_message(
        self,
        sleep_seconds: Optional[float] = None,
        rainfall_probability: Optional[float] = None,
    ) -> str:
        """
        전체 GoodMorning 메시지 생성
        
        Args:
            sleep_seconds: 수면 시간 (초 단위, 선택)
            rainfall_probability: 강수 확률 (0~100, 선택)
            
        Returns:
            포맷팅된 전체 메시지
        """
        # 랜덤 메시지
        random_msg = self.get_random_message()

        # 날짜 및 요일
        date_str, weekday_str = self.get_date_info()

        # 수면 시간
        sleep_time_str = self.format_sleep_time(sleep_seconds)

        # 강수 확률 (쿼리 파라미터 기반)
        precipitation_str = self.format_rainfall_probability(rainfall_probability)

        # 할일
        todos = self.notion_client.get_today_todos()
        todos_str = self.format_todos(todos)

        # 카페 알바/대타 여부
        cafe_info = self.notion_client.get_today_cafe_alba_info()
        has_basic = bool(cafe_info.get("has_basic"))
        has_sub = bool(cafe_info.get("has_sub"))
        sub_start_hour = cafe_info.get("sub_start_hour")

        alba_str = ""
        if has_basic and has_sub:
            alba_str = ALBA_BOTH_MESSAGE
        elif has_basic:
            alba_str = ALBA_BASIC_MESSAGE
        elif has_sub:
            if isinstance(sub_start_hour, int):
                # 템플릿이 "{hour}시에" 이므로, 여기서는 숫자만 넘겨준다.
                hour_label = f"{sub_start_hour}"
                alba_str = ALBA_SUB_MESSAGE_WITH_TIME.format(hour=hour_label)
            else:
                # 시간 파싱이 안 된 경우에도 대타가 있다는 정도는 알려줌
                alba_str = "그리고 오늘 카페 알바 대타가 있어요."

        # 컨텍스트 구성 후 포맷터에 위임
        context = GoodMorningContext(
            greeting=random_msg,
            date_str=date_str,
            weekday_str=weekday_str,
            sleep_time_str=sleep_time_str,
            precipitation_str=precipitation_str,
            todos_str=todos_str,
            alba_str=alba_str,
            closing_message=CLOSING_MESSAGE,
        )

        return build_good_morning_message(context)
