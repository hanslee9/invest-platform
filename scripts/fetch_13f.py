"""GitHub Actions에서 하루 한 번 실행: 대표 기관 13F(최근 2개 분기)를 SEC에서 받아 data/13f/<CIK>.json으로 저장.
Streamlit Cloud 서버는 SEC가 막아서, GitHub 서버에서 받아 저장소에 넣고 앱은 그 파일을 읽습니다.
SEC 연락처는 GitHub 저장소 Secrets의 SEC_USER_AGENT에서 환경변수로 받습니다(파일·기록에 남기지 않음)."""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.institutions import INSTITUTIONS  # noqa: E402
from sources import sec  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "13f")


def main():
    if not os.environ.get("SEC_USER_AGENT"):
        print("SEC_USER_AGENT가 비어 있습니다. 저장소 Settings → Secrets and variables → Actions에 넣어 주세요.")
        return 1
    print("연락처 값 모양:", sec.ua_shape())
    os.makedirs(OUT, exist_ok=True)
    ok, fail = 0, 0
    for cik, ko, _ in INSTITUTIONS:
        path = os.path.join(OUT, f"{cik}.json")
        try:
            name, fl = sec.filings_13f(cik, 2)
            if not fl:
                raise sec.SecError("13F 없음")
            old = {}
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    old = json.load(f)
            if [x["acc"] for x in old.get("filings", [])] == [x["acc"] for x in fl]:
                print(f"{ko}: 바뀐 공시 없음 ({fl[0]['period']})")
                ok += 1
                continue
            cur = sec.holdings(cik, fl[0]["acc"])
            prev = sec.holdings(cik, fl[1]["acc"]) if len(fl) > 1 else {}
            data = {"cik": cik, "sec_name": name, "filings": fl, "cur": cur, "prev": prev,
                    "fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
            print(f"{ko}: {fl[0]['period']} 분기 {len(cur)}종목 저장")
            ok += 1
        except Exception as e:
            print(f"{ko}: 실패 - {type(e).__name__}: {str(e)[:200]}")
            fail += 1
    print(f"완료: 성공 {ok}, 실패 {fail}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
