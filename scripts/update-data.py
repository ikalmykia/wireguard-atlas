#!/usr/bin/env python3
"""Refresh public IP networks; retain last successful results on failure."""
import datetime as dt
import ipaddress as ip
import json
import re
import sys
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
DB=Path(__file__).resolve().parents[1]/"data/services.json"
URLS={
"gist":"https://api.github.com/gists/7772b7c84a11bf6e1385f23096a73a15",
"cloudflare":"https://api.cloudflare.com/client/v4/ips",
"telegram":"https://core.telegram.org/resources/cidr.txt",
"google":"https://www.gstatic.com/ipranges/goog.json",
"github":"https://api.github.com/meta",
"openai_voice":"https://openai.com/chatgpt-voice.json"}
def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
def download(url,as_json=True):
    req=urllib.request.Request(url,headers={"User-Agent":"wireguard-atlas/1.1"})
    with urllib.request.urlopen(req,timeout=30) as resp: data=resp.read(4_000_001)
    if len(data)>4_000_000: raise ValueError("Source too large")
    return json.loads(data) if as_json else data.decode("utf-8-sig")
def normalize(values):
    nets=[]
    for val in values:
        try:
            n=ip.ip_network(val,strict=False)
            if n.prefixlen==0 or not n.network_address.is_global: continue
            nets.append(n)
        except (ValueError,TypeError): continue
    return [str(n) for v in (4,6) for n in ip.collapse_addresses(n for n in nets if n.version==v)]
HEADERS=[
(r"^meta\b","Meta / Instagram / Facebook"),(r"^twitter\b|^x \(twitter","X / Twitter"),
(r"^telegram\b","Telegram"),(r"^youtube\b","YouTube"),(r"^google play","Google Play"),
(r"^google\b","Google (вся сеть)"),(r"^discord\b","Discord"),
(r"^chatgpt\b|^learn\.chatgpt\.com","ChatGPT / OpenAI"),
(r"^github copilot\b|^github\b","GitHub / Copilot"),(r"^claude\b","Claude / Anthropic"),
(r"^whatsapp\b","WhatsApp"),(r"^hub\.docker\.com|^docker\b","Docker"),
(r"^cloudflare\b","Cloudflare (вся CDN)")]
EXTRA=re.compile(r"^(smarttube|reddit|netflix|linkedin|vercel|notepad\+\+|lampa|fortnite|kino\.pub|lostfilmtv|rutracker|bosch home connect|medium\.com|upwork\.com|socradar\.io|www\.crowdstrike\.com|static1\.smartbear\.co|cloudfront\.net|nintendo)(?:\b|$)",re.I)
IP4=re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?(?![\d.])")
def parse_gist(text):
    groups={}; name=None
    for raw in text.splitlines():
        line=raw.strip()
        if re.match(r"^#\s*Все адреса|^route\s+add",line,re.I): break
        title=re.sub(r"^(?:#+|//)\s*","",line)
        known=next((v for pattern,v in HEADERS if re.match(pattern,title,re.I)),None)
        if not known and EXTRA.match(title): known=title.split(" (")[0]
        if known: name=known; continue
        if not line or re.match(r"^//\s*(Узлы|Подсети|Nodes|Networks|IP)",line,re.I): continue
        if not re.match(r"^\d{1,3}\.",line): name=None; continue
        if name: groups.setdefault(name,[]).extend(IP4.findall(line.split("//")[0]))
    groups={k:normalize(v) for k,v in groups.items()}
    return {k:v for k,v in groups.items() if v}
def prefixes(j): return [p[k] for p in j["prefixes"] for k in ("ipv4Prefix","ipv6Prefix") if k in p]
def source(id):
    u=URLS[id]
    if id=="gist":
        j=download(u); f=j["files"]["gistfile2.txt"]
        groups=parse_gist(download(f["raw_url"],False) if f.get("truncated") else f["content"])
        if len(groups)<5 or not {"ChatGPT / OpenAI","Telegram","YouTube"}<=groups.keys(): raise ValueError("Gist structure changed")
        return groups,j.get("updated_at")
    if id=="cloudflare":
        j=download(u); r=j["result"]
        return {"Cloudflare (вся CDN)":r["ipv4_cidrs"]+r["ipv6_cidrs"]},None
    if id=="telegram": return {"Telegram — официальные сети":download(u,False).split()},None
    if id=="google":
        j=download(u); return {"Google (вся сеть)":prefixes(j)},j.get("creationTime")
    if id=="github":
        j=download(u); return {"GitHub — официальные сети":[x for k in ("web","api","git","copilot") for x in j.get(k,[])]},None
    if id=="openai_voice":
        j=download(u); return {"ChatGPT Voice":prefixes(j)},j.get("creationTime")
    raise ValueError(id)

DNS_URL="https://dns.google/resolve"
def catalog_domains():
    # The catalog's JSON literal is the shared source of domain names.
    js=(DB.parents[1]/"assets/catalog.js").read_text()
    m=re.search(r"const domains=(\{[^\n]*\});",js)
    if not m: raise ValueError("Catalog domain list not found")
    return json.loads(m.group(1))
def query_dns(key):
    host,kind=key
    url=DNS_URL+"?"+urllib.parse.urlencode({"name":host,"type":kind})
    req=urllib.request.Request(url,headers={"User-Agent":"wireguard-atlas/2.0","Accept":"application/dns-json"})
    with urllib.request.urlopen(req,timeout=12) as resp:
        j=json.loads(resp.read(200_001))
    if j.get("Status") not in (0,3): raise ValueError("DNS status "+str(j.get("Status")))
    return normalize([r["data"] for r in j.get("Answer",[]) if r.get("type")==kind])
def resolve_dns(old,domains,resolver=query_dns):
    keys=sorted({(h,k) for hosts in domains.values() for h in hosts for k in (1,28)})
    previous=old.get("records",{})
    records={}; failures=[]
    stamp=now()
    def task(key):
        try: return key,resolver(key),None
        except Exception as e: return key,None,str(e)
    with ThreadPoolExecutor(max_workers=12) as pool:
        for (host,kind),values,error in pool.map(task,keys):
            label=f"{host}/{kind}"
            if error is not None:
                failures.append(label)
                if label in previous: records[label]=previous[label]
            else: records[label]={"values":values,"updated_at":stamp}
    groups={}; dates={}
    for name,hosts in domains.items():
        relevant=[records.get(f"{h}/{k}",{}) for h in hosts for k in (1,28)]
        vals=normalize([v for rec in relevant for v in rec.get("values",[])])
        if vals:
            groups[name]=vals
            # Oldest successful contributing answer, not the current job time.
            dates[name]=min(rec["updated_at"] for rec in relevant if rec.get("values"))
    if not groups and old.get("groups"):
        return {**old,"attempted_at":stamp,"error":"No usable DNS answers","failures":failures}
    return {"url":DNS_URL,"updated_at":stamp if len(failures)<len(keys) else old.get("updated_at"),"groups":groups,"group_dates":dates,"records":records,"failures":failures}

def main():
    data=json.loads(DB.read_text()) if DB.exists() else {"schema":1,"sources":{}}
    if data.get("schema")!=1: raise ValueError("Unknown schema")
    for id,url in URLS.items():
        old=data["sources"].get(id,{})
        try:
            groups,version=source(id)
            groups={k:normalize(v) for k,v in groups.items()}
            if not groups or any(not v for v in groups.values()): raise ValueError("Empty group")
            if old.get("groups") and id=="gist" and len(groups)<len(old["groups"])*0.7: raise ValueError("Unexpected loss of groups")
            data["sources"][id]={"url":url,"updated_at":now(),"upstream_version":version,"groups":groups}
            print(id,"OK",len(groups),"groups")
        except Exception as e:
            data["sources"][id]={**old,"url":url,"error":str(e),"attempted_at":now()}
            print(id,"ERROR",str(e),file=sys.stderr)
    try:
        data["sources"]["dns_snapshot"]=resolve_dns(data["sources"].get("dns_snapshot",{}),catalog_domains())
        dns=data["sources"]["dns_snapshot"]
        print("dns_snapshot",len(dns.get("groups",{})),"groups;",len(dns.get("failures",[])),"failed queries")
    except Exception as e:
        old=data["sources"].get("dns_snapshot",{})
        data["sources"]["dns_snapshot"]={**old,"url":DNS_URL,"error":str(e),"attempted_at":now()}
        print("dns_snapshot ERROR",str(e),file=sys.stderr)
    DB.parent.mkdir(exist_ok=True)
    tmp=DB.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
    tmp.replace(DB)
if __name__=="__main__": main()
