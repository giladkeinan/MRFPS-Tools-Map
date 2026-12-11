"""Check every tool URL in data.js: HTTP 200 after redirects, and the page names the tool.

Usage: python scripts/verify_urls.py  -> writes scripts/url_report.json and prints a summary.
A URL is "verified" only if it loads and the page (title/body/final URL) contains a keyword
of the tool. Anything else is reported so it can be fixed or removed from data.js.
"""
import concurrent.futures as cf
import json
import re
import ssl
import urllib.request

from common import ROOT, load_data

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
# Extra keywords for tools whose page may not repeat the display name verbatim.
KEYWORDS = {
    "azure-openai": ["openai"], "camunda": ["camunda"], "opa": ["open policy agent", "opa"],
    "content-safety": ["content safety"], "azure-monitor": ["azure monitor"],
    "sharepoint": ["sharepoint"], "ms-forms": ["forms"], "teams": ["teams"],
    "multilingual-e5": ["multilingual-e5"], "bge-m3": ["bge-m3"], "kafka": ["kafka"],
    "planner": ["planner"], "immutable-blob": ["immutable"], "ms-graph": ["microsoft graph"],
    "doc-intelligence": ["document intelligence"], "copilot-studio": ["copilot studio"],
    "neo4j-gds": ["graph data science"], "neo4j-bloom": ["bloom"], "neo4j-graphrag": ["graphrag"],
    "bedrock-kb": ["knowledge bases"], "ms-graphrag": ["graphrag"], "monday": ["monday"],
    "entra-id": ["entra"], "stream-analytics": ["stream analytics"], "event-hubs": ["event hubs"],
    "azure-data-explorer": ["data explorer"], "azure-data-factory": ["data factory"],
    "azure-ml": ["machine learning"], "agent-framework": ["agent framework"],
    "ciso-assistant": ["ciso assistant", "ciso-assistant"], "protege": ["prot"],
    "cytoscape": ["cytoscape"], "react": ["react"], "pm4py": ["pm4py"],
    "alfresco": ["alfresco"], "presidio": ["presidio"], "servicenow": ["servicenow"],
}


def keywords(t):
    base = [t["name"].split(" (")[0].split(" / ")[0].lower()]
    return KEYWORDS.get(t["id"], []) + base


def check(t):
    url = t.get("url")
    if not url:
        return {"id": t["id"], "url": "", "ok": False, "why": "no url"}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
        with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
            body = r.read(400_000).decode("utf-8", "ignore")
            final = r.geturl()
            status = r.status
    except Exception as e:  # noqa: BLE001
        return {"id": t["id"], "url": url, "ok": False, "why": f"{type(e).__name__}: {e}"[:160]}
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    title = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    hay = (title + " " + final + " " + body).lower()
    kw = [k for k in keywords(t) if k in hay]
    if re.search(r"request has been blocked|page has moved|documentation moved|redirecting", title, re.I):
        kw = []  # a block page or a moved-notice is not the tool's site
    return {"id": t["id"], "url": url, "final": final, "status": status, "title": title[:120],
            "ok": status == 200 and bool(kw), "why": "" if kw else "tool name not found on page"}


def main():
    d = load_data()
    with cf.ThreadPoolExecutor(12) as ex:
        res = list(ex.map(check, d["tools"]))
    (ROOT / "scripts" / "url_report.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [r for r in res if not r["ok"]]
    print(f"verified {len(res) - len(bad)}/{len(res)}")
    for r in bad:
        print("FAIL", r["id"], r["url"], r.get("status", ""), r["why"])


if __name__ == "__main__":
    main()
