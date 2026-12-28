#!/usr/bin/env python3
"""글로벌파트너스 웹판 생성기.
  python3 _src/build.py              저장소 전체를 다시 만든다
  python3 _src/build.py 파일.html     검토용 단일 파일도 함께 만든다
권호 자료는 _src/<호수>.json 하나와 <호수>/img/ 폴더다. 가장 큰 호수가 최신호가 된다."""
import json,re,sys,base64,html
from pathlib import Path
R=Path(__file__).resolve().parent.parent;S=R/'_src'
C=json.loads((S/'common.json').read_text())
I=sorted((json.loads(p.read_text()) for p in S.glob('*.json') if p.stem.isdigit()),key=lambda x:-x['no'])
e=html.escape
# 주소는 {{L:경로}}, 파일은 {{F:경로}}로 적고 마지막에 상대 주소로 바꾼다
L=lambda p:'{{L:'+p+'}}';F=lambda p:'{{F:'+p+'}}'
def img(n,f,alt,lazy=True): return f'<img src="{F(f"{n}/img/{f}")}" alt="{e(alt)}"'+(' loading="lazy"' if lazy else '')+'>'
def body(n,b): return re.sub(r'src="img/([^"]+)"',lambda m:f'src="{F(f"{n}/img/{m[1]}")}"',b)
def cover(x,home):
    c=x['cover'];n=x['no'];tag='h1'
    m=(f'<h1>GLOBAL<b>PARTNERS</b></h1><p class="ko">GP선교회 소식지 글로벌파트너스</p><p class="iss new">최신호 {x["date_en"]} / <b>Vol.{n}</b></p>' if home else
       f'<p class="iss">{x["date_en"]} / <b>Vol.{n}</b></p><h1>GLOBAL<b>PARTNERS</b></h1><p class="ko">글로벌파트너스 {n}호</p>')
    go=f'<a class="go" href="{L("#toc")}">이번 호 읽기</a>' if home else f'<a class="go" href="{L(f"{n}/{x["articles"][0]["id"]}/")}">첫 글부터 읽기</a>'
    return f'<div class="wrap cover"><div class="mast">{m}<p class="cap">{c["caption"]}</p>{go}</div><div class="pics">'+img(n,*c['main'],False).replace('<img',f'<img class="{"whole" if c.get("whole") else "main"}"')+('<div class="strip">'+''.join(img(n,*s,False) for s in c['strip'])+'</div>' if c.get('strip') else '')+'</div></div>'
def toc(x):
    o='';last=None
    for a in x['articles']:
        if a['section']!=last: o+=('</ul></section>' if last else '')+f'<section><h3>{a["section"]}</h3><ul>';last=a['section']
        au=a['author'].split(' (')[0].replace('대회준비위원장 ','')
        o+=f'<li><a href="{L(f"{x["no"]}/{a["id"]}/")}"><span class="tt"><b>{a["title"]}</b><span>{au}</span></span>'+(img(x['no'],a['thumb'],'') if a['thumb'] else '')+'</a></li>'
    return f'<div class="toc">{o}</ul></section></div>'
TH=lambda x:x["cover"].get("thumb") or x["cover"]["main"][0]  # 목록과 공유에 쓰는 사진
def issues():
    return '<ul class="iss-list">'+''.join(f'<li><a href="{L(f"{x["no"]}/")}">{img(x["no"],TH(x),"")}<span><b>{x["no"]}호</b><span class="d">{x["date"]}</span><span>{x["summary"]}</span></span></a></li>' for x in I)+'</ul>'
P={}  # 경로 -> (제목, 본문, 공유 이미지, 권호)
top=I[0]
P['']=('글로벌파트너스 | GP선교회 소식지',cover(top,True)+f'<div class="wrap sec" id="toc"><h2 class="h">이번 호 차례</h2>{toc(top)}</div><div class="wrap sec" id="issues" style="padding-top:0"><h2 class="h">발행호</h2>{issues()}</div><div class="mission"><img src="{F("assets/mission.jpg")}" alt="" loading="lazy">{C["mission"]}</div>',f'{top["no"]}/img/{TH(top)}',None)
for x in I:
    n=x['no'];A=x['articles'];og=f'{n}/img/{TH(x)}'
    others=[y for y in I if y is not x]
    P[f'{n}/']=(f'글로벌파트너스 {n}호 ({x["date"]})',cover(x,False)+f'<div class="wrap sec" id="toc"><h2 class="h">{n}호 차례</h2>{toc(x)}<p class="imp">{x["imprint"]}</p><p class="all"><a href="{L("#issues")}">발행호 모두 보기</a></p></div>',og,x)
    for i,a in enumerate(A):
        nav=''.join(f'<a href="{L(f"{n}/{b["id"]}/")}"><span>{t}</span>{b["title"]}</a>' for t,b in (('다음 글',A[i+1] if i+1<len(A) else None),('이전 글',A[i-1] if i else None)) if b)
        P[f'{n}/{a["id"]}/']=(f'{a["title"]} | 글로벌파트너스 {n}호',f'<article{" class=wide" if a.get("wide") else ""}><header class="ah"><p class="s"><a href="{L(f"{n}/")}">글로벌파트너스 {n}호</a> · {a["section"]}</p><h1>{a["title"]}</h1><p class="by">{a["author"]}<span>인쇄본 {a["pages"]}</span></p></header><div class="prose">{body(n,a["body"])}</div><nav class="next" aria-label="다른 글">{nav}<a class="back" href="{L(f"{n}/")}">{n}호 차례로 돌아가기</a></nav></article>',f'{n}/img/{a["thumb"].replace("-t.",".")}' if a['thumb'] and (R/f'{n}/img/{a["thumb"].replace("-t.",".")}').exists() else og,x)
P['give/']=('후원 안내 | 글로벌파트너스',f'<div class="wrap sec"><h1 class="h">후원 안내</h1><div class="gg">{C["give"]}{C["house"]}</div></div>',P[''][2],None)
P['about/']=('이사회와 기도회 | 글로벌파트너스',f'<div class="wrap sec"><h1 class="h">이사회와 정기 기도회</h1>{C["pray"]}<p class="note">이사회 명단은 {C["updated"]} 기준입니다.</p>{C["boards"]}</div>',P[''][2],None)
P['404.html']=('페이지를 찾을 수 없습니다 | 글로벌파트너스',f'<div class="wrap sec"><h1 class="h">페이지를 찾을 수 없습니다</h1><p class="note">주소가 바뀌었거나 잘못 입력되었습니다.</p><p class="all"><a href="{L("")}">첫 화면으로 가기</a></p></div>',P[''][2],None)
HEAD='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Jost:wght@400;700&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@400;500;600&display=swap" rel="stylesheet">'
TOP=f'<div class="top"><div class="wrap"><a class="logo" href="{L("")}">GLOBAL PARTNERS</a><nav aria-label="주 메뉴"><a href="{L(f"{top["no"]}/")}">최신호</a><a href="{L("#issues")}">발행호</a><a href="{L("give/")}">후원</a><a href="{L("about/")}">이사회·기도회</a></nav><button type="button" id="sz" aria-label="글자 크기 바꾸기">가+</button></div></div>'
FOOT=f'<footer><div class="wrap">GP선교회 · {C["address"]}</div></footer>'
def page(path,t,b,og):
    d=0 if path=='404.html' else path.count('/');up=C['base'] if path=='404.html' else ('../'*d or './')
    h=f'<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{e(t)}</title><meta property="og:type" content="{"article" if d==2 else "website"}"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="GP선교회 소식지 글로벌파트너스"><meta property="og:url" content="{C["base"]}{path}"><meta property="og:image" content="{C["base"]}{og}"><link rel="icon" href="{F("assets/icon.svg")}">{HEAD}<link rel="stylesheet" href="{F("assets/style.css")}"></head><body>\n{TOP}\n<main class="{"view" if d==2 else ""}">\n{b}\n</main>\n{FOOT}\n<script src="{F("assets/site.js")}"></script></body></html>\n'
    h=re.sub(r'\{\{L:([^}]*)\}\}',lambda m:up+m[1],h);h=re.sub(r'\{\{F:([^}]*)\}\}',lambda m:up+m[1],h);return h
for path,(t,b,og,_) in P.items():
    f=R/(path if path.endswith('.html') else path+'index.html');f.parent.mkdir(parents=True,exist_ok=True);f.write_text(page(path,t,b,og))
(R/'robots.txt').write_text('User-agent: *\nDisallow: /\n');(R/'.nojekyll').write_text('')
print(len(P),'쪽 생성, 최신호',top['no'])
if len(sys.argv)>1:  # 검토용 단일 파일: 페이지를 한 파일에 모으고 주소를 # 뒤에 둔다
    v=''.join(f'<section class="pv{" view" if p.count("/")==2 else ""}" data-p="{p}" data-t="{e(t)}" hidden>{b}</section>' for p,(t,b,_,_) in P.items() if p!='404.html')
    h=f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>글로벌파트너스</title>{HEAD}<style>{(R/"assets/style.css").read_text()}</style></head><body>{TOP}<main>{v}</main>{FOOT}<script>{(R/"assets/site.js").read_text()}\nfunction go(){{let k=decodeURI(location.hash).replace(/^#\\/?/,"");if(/^[nr]\\d+$/.test(k))return;let s=k[0]==="@"&&k.slice(1),v=document.querySelector(`[data-p="${{s?"":k}}"]`)||document.querySelector(\'[data-p=""]\');document.querySelectorAll(".pv").forEach(x=>x.hidden=x!==v);document.title=v.dataset.t;scrollTo(0,0);if(s)v.querySelector("#"+s).scrollIntoView()}}addEventListener("hashchange",go);go()</script></body></html>'
    h=re.sub(r'\{\{L:([^}]*)\}\}',lambda m:'#/'+m[1].replace('#','@'),h)
    h=re.sub(r'\{\{F:([^}]*)\}\}',lambda m:'data:image/jpeg;base64,'+base64.b64encode((R/m[1]).read_bytes()).decode(),h)
    Path(sys.argv[1]).write_text(h)
