from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GoodNightContext:
    greeting: str  # 맨 첫 줄에 나오는 취침 인사 문장
    routine_message: str  # daily_routine_manager 실행 안내 문장
    date_str: str  # "3월 1일" 형식의 날짜 문자열
    weekday_str: str  # "월요일" 같은 요일 이름
    todos_str: str  # 내일 일정 안내 문구(없음/목록)를 한 덩어리 문자열로 정리한 것
    closing_message: str  # 마지막 인사 한 줄


def build_good_night_message(ctx: GoodNightContext) -> str:
    lines = [
        f"{ctx.greeting}",
        "",
        f"{ctx.routine_message}",
        "",
        f"내일은 {ctx.date_str} {ctx.weekday_str}이에요.",
        f"{ctx.todos_str}",
        "",
        f"{ctx.closing_message}",
    ]

    return "\n".join(lines)
