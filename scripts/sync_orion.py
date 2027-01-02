#!/usr/bin/env python3
"""Astvion catalog auto-sync from Orion-Data (reference catalogue, own pipeline).

Every 6h via GitHub Actions: fetch Orion-Data apps.json, keep only Android
apps that pass ALL gates, add new ones to Astvion catalog:
  - GitHub repo (Astvion installs from GitHub releases only)
  - recognised open-source SPDX license on the repo (GitHub API)
  - packageName present in Orion entry (never guessed)
  - live real icon image (HTTP 200, image/*, not SVG, not GitHub avatar)
  - latest GitHub release contains an installable APK asset
  - not a mod/patched variant (name/repo keyword blocklist)
  - not already in catalog (repo+assetKeyword, packageName, id dedupe)
Bumps catalogVersion/appCount/updatedAt only when something was added.
Stdlib only. GITHUB_TOKEN env optional (Actions provides it; raises rate limit).
Usage: sync_orion.py [--dry-run] [--limit N]
"""
import argparse, json, os, re, sys, urllib.request, urllib.error
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORION_URL = "https://raw.githubusercontent.com/RookieEnough/Orion-Data/main/apps.json"
LICENSES = {"MIT","Apache-2.0","GPL-2.0","GPL-3.0","AGPL-3.0","LGPL-2.1","LGPL-3.0",
            "MPL-2.0","BSD-2-Clause","BSD-3-Clause","ISC","Unlicense","CC0-1.0",
            "EPL-2.0","EUPL-1.2","Artistic-2.0","Zlib","0BSD","BSL-1.0"}
MOD_WORDS = ("revanced","morphe","modded","patched","cracked","premium mod","pro mod","netmirror")
MOD_RE = re.compile(r"\bmod\b")
CATEGORIES = {"Utility","Music","Media","Tools","Productivity","Privacy","Customization",
              "Social","Reading","Development","Anime","Games","Health","Browsers","Education"}
TOKEN = os.environ.get("GITHUB_TOKEN","")

def fetch(url, api=False, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent":"Astvion-Sync/1.0",
        **({"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json"} if api and TOKEN else {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers.get("Content-Type",""), r.read()

def gh(path):
    try:
        _,_,body = fetch(f"https://api.github.com{path}", api=True)
        return json.loads(body)
    except Exception:
        return None

def icon_ok(url):
    if not url or url.lower().endswith(".svg"): return False
    if "avatars.githubusercontent.com" in url or "github.com/" in url and "/u/" in url: return False
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent":"Astvion-Sync/1.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status==200 and r.headers.get("Content-Type","").startswith("image/")
    except Exception:
        try:
            st,ct,_ = fetch(url, timeout=20); return st==200 and ct.startswith("image/")
        except Exception:
            return False

def slug(s):
    return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-") or "app"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run",action="store_true")
    ap.add_argument("--limit",type=int,default=0); args = ap.parse_args()
    catalog = json.loads((ROOT/"apps.json").read_text())
    config = json.loads((ROOT/"config.json").read_text())
    _,_,body = fetch(ORION_URL); orion = json.loads(body)
    have_repo = {(a["repo"].lower(), a.get("assetKeyword","").lower()) for a in catalog}
    have_pkg = {a["packageName"] for a in catalog if a.get("packageName")}
    have_id = {a["id"] for a in catalog}
    stats = {"orion":len(orion),"already":0,"added":0}
    rejects = {}
    def reject(r): rejects[r]=rejects.get(r,0)+1
    added = []
    for o in orion:
        if str(o.get("platform","")).lower() != "android": reject("not-android"); continue
        repo = (o.get("githubRepo") or "").strip().strip("/")
        if not repo or "/" not in repo: reject("no-github-repo"); continue
        kw = (o.get("releaseKeyword") or "").strip()
        if (repo.lower(), kw.lower()) in have_repo or (repo.lower(),"") in have_repo:
            stats["already"]+=1; continue
        pkg = (o.get("packageName") or "").strip()
        if not pkg: reject("no-package"); continue
        if pkg in have_pkg: stats["already"]+=1; continue
        name = (o.get("name") or "").strip()
        hay=f"{name} {repo}".lower()
        if any(w in hay for w in MOD_WORDS) or MOD_RE.search(hay): reject("mod-suspect"); continue
        if args.limit and stats["added"]>=args.limit: break
        meta = gh(f"/repos/{repo}")
        if not meta: reject("repo-unreachable"); continue
        lic = ((meta.get("license") or {}).get("spdx_id") or "")
        if lic not in LICENSES: reject("license"); continue
        # latest-release APK check via web (no API quota): expanded_assets page
        try:
            req = urllib.request.Request(f"https://github.com/{repo}/releases/latest",
                                         headers={"User-Agent":"Astvion-Sync/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                tag = r.geturl().rstrip("/").split("/")[-1]
            _,_,page = fetch(f"https://github.com/{repo}/releases/expanded_assets/{tag}")
            apks = re.findall(r'/releases/download/[^"]+/([^"/]+\.apk)', page.decode("utf-8","ignore"))
        except Exception:
            apks = []
        if not apks: reject("no-apk"); continue
        if kw and not any(kw.lower() in a.lower() for a in apks): reject("keyword-no-apk"); continue
        icon = (o.get("icon") or "").strip()
        if not icon_ok(icon): reject("icon"); continue
        cat = o.get("category") if o.get("category") in CATEGORIES else "Utility"
        eid = slug(name)
        if eid in have_id: eid = slug(f"{name}-{repo.split('/')[0]}")
        if eid in have_id: reject("dup-id"); continue
        entry = {"id":eid,"name":name,"author":o.get("author") or repo.split("/")[0],
                 "category":cat,"repo":repo,"packageName":pkg,
                 "description":(o.get("description") or name)[:300],"rating":4.5,
                 "featured":False,"source":"GitHub","license":lic,"iconUrl":icon,
                 "assetKeyword":kw}
        added.append(entry); have_id.add(eid); have_pkg.add(pkg)
        have_repo.add((repo.lower(),kw.lower())); stats["added"]+=1
        print("ADD", name, repo, lic)
    print(json.dumps({"stats":stats,"rejects":rejects,
          "catalog_before":len(catalog),"catalog_after":len(catalog)+len(added)},indent=1))
    if args.dry_run:
        print("DRY-RUN: nothing written"); return
    if not added:
        print("No change"); return
    catalog.extend(added)
    # validate
    assert all(a.get("iconUrl") for a in catalog), "empty icon"
    assert len({a["id"] for a in catalog})==len(catalog), "dup id"
    pkgs=[a["packageName"] for a in catalog if a.get("packageName")]
    assert len(set(pkgs))==len(pkgs), "dup package"
    (ROOT/"apps.json").write_text(json.dumps(catalog,indent=1,ensure_ascii=False)+"\n")
    config["catalogVersion"]=int(config.get("catalogVersion",0))+1
    config["appCount"]=len(catalog); config["updatedAt"]=date.today().isoformat()
    (ROOT/"config.json").write_text(json.dumps(config,indent=2)+"\n")
    print(f"Wrote catalog v{config['catalogVersion']}, {len(catalog)} apps")

if __name__=="__main__":
    main()
