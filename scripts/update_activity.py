"""Refresh assets/activity.svg using GitHub's GraphQL public profile data.

Run via the included workflow or locally with GH_TOKEN and PROFILE_LOGIN.
No third-party services, dependencies, credentials in source, or fabricated data.
"""
import html
import json
import os
from collections import defaultdict
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/activity.svg"
LOGIN = os.environ.get("PROFILE_LOGIN", "VENKATASUBBARAO13")
QUERY = """
query($login:String!, $cursor:String) {
  user(login:$login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date weekday } }
      }
    }
    repositories(first:100, after:$cursor, privacy:PUBLIC,
      ownerAffiliations:OWNER, orderBy:{field:UPDATED_AT,direction:DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { isFork name stargazerCount languages(first:20, orderBy:{field:SIZE,direction:DESC}) {
        edges { size node { name color } }
      } }
    }
  }
}
"""
def request(cursor):
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("GH_TOKEN is required. Use the workflow or a securely supplied token.")
    data = json.dumps({"query": QUERY, "variables": {"login": LOGIN, "cursor": cursor}}).encode()
    req = Request("https://api.github.com/graphql", data=data,
                  headers={"Authorization": "Bearer " + token, "Content-Type": "application/json",
                           "User-Agent": "cloud-mission-control-profile"})
    with urlopen(req, timeout=25) as res:
        reply = json.load(res)
    if reply.get("errors"):
        raise RuntimeError("GitHub GraphQL returned an error: " + "; ".join(e["message"] for e in reply["errors"]))
    return reply["data"]["user"]

def dashboard(repos, calendar, repo_count):
    # All user/source text is XML-escaped. Colors from API are validated below.
    import re
    languages = defaultdict(int)
    colors = {}
    stars = 0
    for repo in repos:
        if repo["isFork"]:
            continue
        stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"].get("color") or "#8da6bb"
            colors[name] = color if re.fullmatch(r"#[0-9A-Fa-f]{6}", color) else "#8da6bb"
            languages[name] += edge["size"]
    rows = sorted(languages.items(), key=lambda item: -item[1])[:5]
    total = sum(languages.values())
    e = html.escape
    S = []
    def rect(x,y,w,h,fill,rx=0,stroke="none"):
        S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>')
    def text(x,y,s,size=22,fill="#e9f4ff",weight="400",anchor="start",mono=False):
        ff = "ui-monospace,monospace" if mono else "system-ui,sans-serif"
        S.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" font-family="{ff}" text-anchor="{anchor}">{e(str(s))}</text>')
    S.append('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="440" viewBox="0 0 1200 440" role="img" aria-label="GitHub activity dashboard">')
    rect(1,1,1198,438,"#0b1829",24,"#294861")
    text(34,46,"GITHUB ACTIVITY",20,"#4ce9ef","700",mono=True)
    text(34,86,"Contribution history",34,weight="700")
    for x,label,value in [(34,"CONTRIBUTIONS • LAST YEAR",calendar["totalContributions"]),(410,"PUBLIC REPOSITORIES",repo_count),(800,"STARS • NON-FORK REPOS",stars)]:
        rect(x,112,355,80,"#13253a",12,"#365167")
        text(x+16,137,label,14,"#9aafc7","700",mono=True)
        text(x+16,175,f"{value:,}",29,"#4ce9ef","700")
    text(34,226,"LAST 26 WEEKS",16,"#9aafc7","700",mono=True)
    weeks = calendar["weeks"][-26:]
    palette=["#192c3e","#15535c","#1b8286","#35b8b1","#73efd0"]
    for i,week in enumerate(weeks):
        for day in week["contributionDays"]:
            v=day["contributionCount"]
            idx=0 if v==0 else 1 if v<=2 else 2 if v<=5 else 3 if v<=10 else 4
            x,y = 34+i*20,245+day["weekday"]*20
            S.append(f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{palette[idx]}"><title>{e(day["date"])}: {v} contributions</title></rect>')
    text(34,407,"Less",14,"#9aafc7")
    for i,c in enumerate(palette):rect(82+i*20,393,16,16,c,3)
    text(188,407,"More",14,"#9aafc7")
    text(610,226,"PUBLIC NON-FORK REPO LANGUAGES",16,"#9aafc7","700",mono=True)
    if not total: text(610,270,"No language-byte data returned.",19,"#9aafc7")
    for i,(name,amount) in enumerate(rows):
        yy = 252+i*31
        pct=amount/total*100
        text(610,yy+16,name[:23],17,weight="700")
        rect(795,yy+3,306,14,"#1d3044",7)
        rect(795,yy+3,max(2,round(306*pct/100)),14,colors[name],7)
        text(1157,yy+16,f"{pct:.1f}%",17,"#9aafc7",anchor="end")
    text(610,424,"Language share by repository bytes, not skill proficiency.",14,"#9aafc7")
    S.append("</svg>")
    return "\n".join(S)+"\n"

def main():
    cursor=None; repos=[]; calendar=None; repo_count=0
    while True:
        user=request(cursor)
        calendar=user["contributionsCollection"]["contributionCalendar"]
        data=user["repositories"]
        repo_count=data["totalCount"]
        repos.extend(data["nodes"])
        if not data["pageInfo"]["hasNextPage"]: break
        cursor=data["pageInfo"]["endCursor"]
    OUT.write_text(dashboard(repos, calendar, repo_count),encoding="utf-8")
    print("Updated", OUT)

if __name__ == "__main__":
    main()
