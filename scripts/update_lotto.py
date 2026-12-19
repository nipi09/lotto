#!/usr/bin/env python3
"""동행복권에서 최근 1년치 로또 6/45 당첨번호를 받아 lotto-data.js 를 갱신한다."""
import datetime
import json
import pathlib
import sys
import urllib.request

URL = "https://www.dhlottery.co.kr/lt645/selectPstLt645Info.do?srchLtEpsd=all"
OUT = pathlib.Path(__file__).resolve().parent.parent / "js/lotto-data.js"
KST = datetime.timezone(datetime.timedelta(hours=9))
# 토요일 20:35 추첨, 동행복권 결과 게시는 보통 20:45~21:00
RESULT_TIME = datetime.time(20, 45)
NOT_YET = 2  # 최신 회차가 아직 올라오지 않았을 때의 종료 코드


def expected_latest_date(now=None):
    """지금 시각(KST) 기준으로 결과가 나와 있어야 할 가장 최근 토요일."""
    now = now or datetime.datetime.now(KST)
    saturday = now.date() - datetime.timedelta(days=(now.weekday() - 5) % 7)
    if saturday == now.date() and now.time() < RESULT_TIME:
        saturday -= datetime.timedelta(weeks=1)
    return saturday


def main():
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        rows = json.load(response)["data"]["list"]

    draws = sorted(
        (
            {
                "round": r["ltEpsd"],
                "date": datetime.datetime.strptime(r["ltRflYmd"], "%Y%m%d").date(),
                "numbers": [r[f"tm{i}WnNo"] for i in range(1, 7)],
                "bonus": r["bnsWnNo"],
            }
            for r in rows
        ),
        key=lambda d: d["round"],
    )
    if not draws:
        raise SystemExit("당첨번호를 받지 못했습니다. 기존 파일을 유지합니다.")

    expected = expected_latest_date()
    if draws[-1]["date"] < expected:
        print(
            f"아직 {expected} 추첨 결과가 없습니다 (최신 {draws[-1]['round']}회 {draws[-1]['date']}). "
            "기존 파일을 유지합니다."
        )
        sys.exit(NOT_YET)

    # 최신 추첨일 기준 52주
    since = draws[-1]["date"] - datetime.timedelta(weeks=52)
    recent = [{**d, "date": d["date"].isoformat()} for d in draws if d["date"] > since]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "// scripts/update_lotto.py 가 생성한 파일 (출처: 동행복권)\n"
        f"window.LOTTO_DRAWS = {json.dumps(recent, separators=(',', ':'))};\n",
        encoding="utf-8",
    )
    latest = recent[-1]
    print(f"{recent[0]['round']}~{latest['round']}회 ({len(recent)}회분) 저장: {OUT}")
    print(f"최신 {latest['round']}회 ({latest['date']}): {latest['numbers']} + 보너스 {latest['bonus']}")


if __name__ == "__main__":
    main()
