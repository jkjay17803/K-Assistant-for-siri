from flask import Flask, Response, request
from flask_cors import CORS
import socket
import subprocess
import sys
from pathlib import Path

from config import Config
from services.good_morning_service import GoodMorningService
from services.good_night_service import GoodNightService


def get_local_ip():
    """현재 PC의 로컬 네트워크 IP (Wi-Fi 등) 반환. 실패 시 None."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None

app = Flask(__name__)
CORS(app)  # CORS
service = GoodMorningService()
good_night_service = GoodNightService()


def run_daily_routine_manager() -> None:
    """daily_routine_manager.py 실행 (실패해도 응답은 계속 진행)."""
    script_path = Path(__file__).resolve().parent / "notionDBManager" / "daily_routine_manager.py"

    if not script_path.exists():
        print(f"⚠️ daily_routine_manager.py 파일을 찾을 수 없습니다: {script_path}")
        return

    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            check=False,
            timeout=180,
        )
        if result.returncode == 0:
            print("✅ daily_routine_manager.py 실행 완료")
        else:
            print(f"⚠️ daily_routine_manager.py 실행 실패 (exit={result.returncode})")
            if result.stderr:
                print(result.stderr.strip())
    except Exception as e:
        print(f"⚠️ daily_routine_manager.py 실행 중 예외 발생: {e}")


def parse_sleep_seconds_from_query() -> float | None:
    """쿼리의 sleep_time(초 단위)을 파싱."""
    raw_sleep_seconds = request.args.get('sleep_time')
    if raw_sleep_seconds and raw_sleep_seconds.strip() not in ('', '{}'):
        try:
            seconds = float(raw_sleep_seconds)
            if seconds < 0:
                return None
            return seconds
        except (TypeError, ValueError):
            return None

    return None


def parse_rainfall_probability_from_query() -> float | None:
    """강수 확률 파라미터 파싱."""
    raw_rainfall_probability = request.args.get('rainfall_probability')
    if raw_rainfall_probability and raw_rainfall_probability.strip() not in ('', '{}'):
        try:
            return float(raw_rainfall_probability)
        except (TypeError, ValueError):
            return None
    return None

# 모든 요청에 대한 로깅
@app.before_request
def log_request():
    print(f"📥 요청 수신: {request.method} {request.path}")
    print(f"   클라이언트 IP: {request.remote_addr}")
    print(f"   User-Agent: {request.headers.get('User-Agent', 'Unknown')}")

@app.route('/goodmorning', methods=['GET'])
def goodmorning():
    """
    랜덤 굿모닝 메시지와 날짜/요일, 수면 시간, 강수 확률을 반환하는 엔드포인트
    
    쿼리 파라미터:
        sleep_time (number, optional): 수면 시간(초 단위 숫자)
        rainfall_probability (number, optional): 강수 확률 (0-100)
    
    Returns:
        text/plain: 랜덤 굿모닝 메시지 + 날짜/요일 정보 + 수면 시간 + 강수 확률
    """
    print("✅ /goodmorning 요청 수신!")

    sleep_seconds = parse_sleep_seconds_from_query()
    rainfall_probability = parse_rainfall_probability_from_query()

    message = service.generate_message(
        sleep_seconds=sleep_seconds,
        rainfall_probability=rainfall_probability,
    )

    print(f"📤 응답 메시지: {message}")

    return Response(
        message,
        mimetype='text/plain; charset=utf-8',
        status=200
    )


@app.route('/goodmorninglog', methods=['GET'])
def goodmorninglog():
    """
    굿모닝 로그 (보기 전용) - 항목이 정리되어 화면에 보여지는 형식
    쿼리 파라미터는 /goodmorning과 동일 (sleep_time, rainfall_probability)
    """
    print("✅ /goodmorninglog 요청 수신!")

    sleep_seconds = parse_sleep_seconds_from_query()
    rainfall_probability = parse_rainfall_probability_from_query()

    message = service.generate_message(
        sleep_seconds=sleep_seconds,
        rainfall_probability=rainfall_probability,
    )

    return Response(
        message,
        mimetype='text/plain; charset=utf-8',
        status=200
    )


@app.route('/goodnight', methods=['GET'])
def goodnight():
    """랜덤 굿나잇 메시지와 내일 일정, 루틴 실행 안내를 반환하는 엔드포인트"""
    print("✅ /goodnight 요청 수신!")

    message = good_night_service.generate_message()
    run_daily_routine_manager()

    print(f"📤 응답 메시지: {message}")

    return Response(
        message,
        mimetype='text/plain; charset=utf-8',
        status=200
    )


@app.route('/goodnightlog', methods=['GET'])
def goodnightlog():
    """굿나잇 로그 (보기 전용) - 항목이 정리되어 화면에 보여지는 형식"""
    print("✅ /goodnightlog 요청 수신!")

    message = good_night_service.generate_message()
    run_daily_routine_manager()

    return Response(
        message,
        mimetype='text/plain; charset=utf-8',
        status=200
    )


@app.route('/health', methods=['GET'])
def health():
    """헬스 체크 엔드포인트"""
    print("✅ /health 요청 수신!")
    return Response(
        "OK",
        mimetype='text/plain',
        status=200
    )


@app.route('/ping', methods=['GET'])
def ping():
    """iOS 단축어 등에서 연결 테스트용 - 즉시 응답 (노션 API 호출 없음)"""
    return Response("pong", mimetype='text/plain', status=200)

@app.route('/', methods=['GET'])
def root():
    """루트 엔드포인트 - 테스트용"""
    print("✅ / (루트) 요청 수신!")
    return Response(
        "Flask 서버가 정상 작동 중입니다!\n\n사용 가능한 엔드포인트:\n- /goodmorning (Siri 읽기용)\n- /goodmorninglog (보기 전용)\n- /goodnight (Siri 읽기용)\n- /goodnightlog (보기 전용)\n- /health",
        mimetype='text/plain; charset=utf-8',
        status=200
    )


@app.route('/favicon.ico', methods=['GET'])
def favicon():
    """브라우저 favicon 요청 처리 - 404 방지"""
    return Response(status=204)


if __name__ == '__main__':
    port = Config.FLASK_PORT
    local_ip = get_local_ip() or "(PC IP 확인: 명령 프롬프트에서 ipconfig)"
    print("=" * 50)
    print("🚀 Flask 애플리케이션 시작")
    print(f"📡 서버 주소: http://0.0.0.0:{port}")
    print(f"🔗 같은 PC 테스트: http://localhost:{port}/ping")
    print(f"📱 핸드폰/단축어 URL: http://{local_ip}:{port}/goodmorning")
    print(f"📱 핸드폰/단축어 URL: http://{local_ip}:{port}/goodnight")
    print(f"   연결 테스트: http://{local_ip}:{port}/ping  → 'pong' 이면 연결됨")
    print("=" * 50)
    print("⚠️ 반드시 http:// 로 접속 (https:// 사용 시 400 오류, 연결 안 됨)")
    print("💡 로그에 요청이 전혀 안 뜨면 = 요청이 PC까지 안 옴")
    print("   → 방화벽_8080_허용.bat 을 우클릭 → 관리자 권한으로 실행")
    print(f"   → 같은 PC 브라우저에서 http://{local_ip}:{port}/ping 먼저 테스트")
    print("=" * 50)
    print("서버가 실행 중입니다... 요청을 기다리는 중...")
    print("(종료하려면 Ctrl+C를 누르세요)\n")
    app.run(
        host='0.0.0.0',
        port=port,
        debug=True,
        use_reloader=False,
        threaded=True
    )
