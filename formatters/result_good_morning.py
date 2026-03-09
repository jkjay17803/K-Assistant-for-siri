from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GoodMorningContext:

    greeting: str  # 맨 첫 줄에 나오는 랜덤 인사 문장
    date_str: str  # "3월 1일" 형식의 날짜 문자열
    weekday_str: str  # "월요일" 같은 요일 이름
    sleep_time_str: str  # "7시간 30분" 등 수면 시간 설명
    precipitation_str: str  # "30%" 등 강수 확률 설명
    todos_str: str  # 오늘 일정 안내 문구(없음/목록)를 한 덩어리 문자열로 정리한 것
    alba_str: str  # 오늘 알바 유무에 대한 한 문장 (없으면 빈 문자열)
    closing_message: str = "좋은 하루 보내세요!"  # 마지막 인사 한 줄


def build_good_morning_message(ctx: GoodMorningContext) -> str:
    lines = [
        f"{ctx.greeting}",
        "",
        f"오늘은 {ctx.date_str} {ctx.weekday_str}이에요.",
        f"오늘 강수 확률은 {ctx.precipitation_str}입니다.",
        f"오늘의 총 수면시간은 {ctx.sleep_time_str}이에요.",
        "",
        f"{ctx.todos_str}",
    ]

    # 알바 문구가 있을 때만 출력
    if ctx.alba_str:
        lines.append("")
        lines.append(f"{ctx.alba_str}")

    lines.append("")
    lines.append(f"{ctx.closing_message}")

    return "\n".join(lines)

