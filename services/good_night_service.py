import random
from datetime import datetime, timedelta
from typing import List

from config.messages import (
    GOOD_NIGHT_MESSAGES,
    WEEKDAYS,
    GOOD_NIGHT_CLOSING_MESSAGE,
    GOOD_NIGHT_ROUTINE_MESSAGE,
)
from services.notion_client import NotionClient
from formatters.result_good_night import (
    GoodNightContext,
    build_good_night_message,
)


class GoodNightService:
    """GoodNight 메시지 생성 및 포맷팅 서비스"""

    def __init__(self):
        self.notion_client = NotionClient()

    def get_random_message(self) -> str:
        """랜덤 굿나잇 메시지 선택"""
        return random.choice(GOOD_NIGHT_MESSAGES)

    def get_tomorrow_date_info(self) -> tuple[str, str]:
        """
        내일의 날짜와 요일 반환

        Returns:
            (날짜 문자열, 요일 문자열) 튜플
        """
        tomorrow = datetime.now() + timedelta(days=1)
        date_str = f"{tomorrow.month}월 {tomorrow.day}일"
        weekday_str = WEEKDAYS[tomorrow.weekday()]
        return date_str, weekday_str

    def format_todos(self, todos: List[str]) -> str:
        """
        내일 할일 목록 포맷팅

        Args:
            todos: 할일 문자열 리스트

        Returns:
            포맷팅된 할일 문자열
        """
        if not todos:
            return "내일 예정된 일정이 없어요."

        formatted = ", ".join(todos)
        return f"내일 예정된 일정은 다음과 같습니다.\n{formatted}"

    def generate_message(self) -> str:
        """전체 GoodNight 메시지 생성"""
        random_msg = self.get_random_message()
        date_str, weekday_str = self.get_tomorrow_date_info()
        todos = self.notion_client.get_tomorrow_todos()
        todos_str = self.format_todos(todos)

        context = GoodNightContext(
            greeting=random_msg,
            routine_message=GOOD_NIGHT_ROUTINE_MESSAGE,
            date_str=date_str,
            weekday_str=weekday_str,
            todos_str=todos_str,
            closing_message=GOOD_NIGHT_CLOSING_MESSAGE,
        )

        return build_good_night_message(context)
