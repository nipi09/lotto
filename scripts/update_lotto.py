#!/usr/bin/env python3
"""동행복권에서 최근 1년치 로또 6/45 당첨번호를 받아 lotto-data.js 를 갱신한다."""
import datetime
import json
import pathlib
import urllib.request

URL = "https://www.dhlottery.co.kr/lt645/selectPstLt645Info.do?srchLtEpsd=all"
OUT = pathlib.Path(__file__).resolve().parent.parent / "js/lotto-data.js"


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

    # 최신 추첨일 기준 52주
    since = draws[-1]["date"] - datetime.timedelta(weeks=52)
    recent = [{**d, "date": d["date"].isoformat()} for d in draws if d["date"] > since]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "// scripts/update_lotto.py 가 생성한 파일 (출처: 동행복권)\n"
        f"window.LOTTO_DRAWS = {json.dumps(recent, separators=(',', ':'))};\n",
        encoding="utf-8",
    )
    print(f"{recent[0]['round']}~{recent[-1]['round']}회 ({len(recent)}회분) 저장: {OUT}")


if __name__ == "__main__":
    main()
