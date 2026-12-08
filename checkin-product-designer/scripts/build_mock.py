#!/usr/bin/env python3
"""把一份 JSON 规格编译成多屏手机设计稿 HTML。

用途：每次做设计稿都重写 CSS 既费 token 又会漂移。这个脚本固定外壳
（状态栏、顶栏、抽屉、按钮、字阶、配色），只让内容变化，保证同一产品
的多屏之间视觉绝对一致。

用法:
    python3 build_mock.py spec.json -o out.html
    python3 build_mock.py spec.json -o out.html --then-shot

JSON 结构见 references/spec-schema.md。
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

CSS = """
*{box-sizing:border-box;margin:0;padding:0;-webkit-font-smoothing:antialiased}
body{background:#EDE9E1;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Helvetica Neue",sans-serif;color:#1F1D1A;padding:44px 40px 56px}
.head{max-width:1330px;margin:0 auto 34px}
.head h1{font-size:22px;font-weight:600;letter-spacing:-.01em}
.head p{font-size:13.5px;color:#6B655C;margin-top:8px;line-height:1.7;max-width:680px}
.stage{display:flex;gap:40px;max-width:1330px;margin:0 auto;align-items:flex-start}
.col{width:390px;flex:0 0 390px}
.cap{margin-top:18px}
.cap b{display:block;font-size:13.5px;font-weight:600;margin-bottom:5px}
.cap span{font-size:12.5px;color:#6B655C;line-height:1.65;display:block}
.cap em{display:block;font-style:normal;font-size:12px;color:#B4653A;margin-top:6px;line-height:1.6}
.device{width:390px;height:844px;background:#FAF7F1;border-radius:40px;position:relative;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 18px 48px rgba(31,29,26,.16),0 1px 3px rgba(31,29,26,.08)}
.sbar,.top,.pic,.pic-pad{flex:0 0 auto}
.sbar{height:52px;display:flex;align-items:center;justify-content:space-between;padding:0 26px 0 30px;font-size:14px;font-weight:600}
.sbar .ic{display:flex;gap:5px;align-items:center}
.bat{width:17px;height:11px;border:1.4px solid #1F1D1A;border-radius:2px;position:relative}
.bat:after{content:"";position:absolute;inset:1.6px;background:#1F1D1A;border-radius:.5px}
.top{padding:2px 24px 0}
.eyebrow{font-size:11.5px;color:#A79E90;letter-spacing:.13em}
.hrow{display:flex;align-items:baseline;justify-content:space-between;margin-top:6px}
.hrow h2{font-size:21px;font-weight:600;letter-spacing:-.01em}
.note{font-size:12px;color:#6B655C;font-weight:500}
.note.warm{color:#B4653A}
.pic{height:296px;margin:6px 24px 0;position:relative;display:flex;align-items:flex-end;justify-content:center}
.pic-pad{height:18px}
.pic svg{width:100%;height:100%;display:block}
.gnd{position:absolute;bottom:8px;left:50%;transform:translateX(-50%);width:210px;height:1px;background:#E6DFD3}
.sheet{position:absolute;left:0;right:0;bottom:0;background:#FFF;border-radius:26px 26px 0 0;padding:0 24px 30px;box-shadow:0 -8px 34px rgba(31,29,26,.09)}
/* sheetHeight:"fill" —— 没有可视化层、且信息本身就是主体时用。
   面板接在标题下方一直铺到屏底，而不是从底部顶起，避免上半屏空出死白。 */
/* fill 模式不是抽屉，是普通页面正文：无抓手、无圆角、无阴影，内容从顶部排 */
.sheet.fill{position:relative;bottom:auto;flex:1 1 auto;margin-top:0;padding-top:22px;box-shadow:none;border-radius:0;border-top:1px solid #EFE9DC}
.sheet.fill .grab{display:none}
.grab{width:36px;height:4px;border-radius:2px;background:#E6DFD3;margin:0 auto 18px;position:relative;top:14px}
.ttl{font-size:17px;font-weight:600;letter-spacing:-.01em;line-height:1.4;margin-bottom:7px}
.sub{font-size:13px;color:#6B655C;line-height:1.68;margin-bottom:16px}
.sub b{color:#1F1D1A;font-weight:600}
.opt{display:flex;align-items:center;gap:12px;border:1px solid #E6DFD3;border-radius:13px;padding:11px 14px;min-height:56px;margin-bottom:8px;background:#FFF}
.opt.on{border-color:#2E4A38;background:#F4F8F4}
.opt .rd{width:19px;height:19px;border-radius:50%;border:1.5px solid #D8CFBE;flex:0 0 19px;position:relative}
.opt.on .rd{border-color:#2E4A38;background:#2E4A38}
.opt.on .rd:after{content:"";position:absolute;left:6.4px;top:3.6px;width:5px;height:9px;border:solid #FFF;border-width:0 1.8px 1.8px 0;transform:rotate(42deg)}
.opt .o-t{font-size:14px;font-weight:500;line-height:1.4}
.opt .o-s{font-size:11.5px;color:#A79E90;margin-top:2px}
.btn{width:100%;height:52px;border:0;border-radius:14px;background:#2E4A38;color:#F7F4EC;font-size:15.5px;font-weight:600;font-family:inherit;letter-spacing:.02em;margin-top:6px}
.btn.ghost{background:#F1ECE1;color:#2E4A38}
.duo{display:flex;margin-top:10px;align-items:center}
.duo button{flex:1;height:44px;border:0;background:none;font-family:inherit;font-size:13.5px;color:#6B655C}
.duo .sep{width:1px;height:18px;background:#E6DFD3}
.wk{display:flex;align-items:center;gap:10px;margin-top:2px;padding:11px 0 4px}
.wk .dots{display:flex;gap:9px;align-items:center}
.d{width:11px;height:11px;border-radius:50%}
.d.full{background:#4E7358}
.d.broke{background:transparent;border:1.5px solid #D8CFBE}
.d.today{background:transparent;border:2px solid #B4653A;width:13px;height:13px}
.wk .lg{font-size:11.5px;color:#A79E90;margin-left:auto}
.divider{height:1px;background:#F2EDE3;margin:14px 0}
.mini{background:#F7F3EA;border-radius:14px;padding:16px 16px 15px;margin-bottom:14px;border:1px solid #EFE9DC}
.mini .tg{font-size:11px;color:#B4653A;letter-spacing:.1em;margin-bottom:8px}
.mini .tt{font-size:15.5px;font-weight:600;line-height:1.4;letter-spacing:-.01em}
.mini .mm{font-size:12.5px;color:#6B655C;margin-top:7px;line-height:1.6}
.mini .why{font-size:12px;color:#A79E90;margin-top:10px;padding-top:10px;border-top:1px solid #EDE6D8;line-height:1.6}
.quote{border-left:2px solid #C9BFA9;padding:2px 0 2px 13px;margin-bottom:16px}
.quote i{font-size:11.5px;color:#A79E90;font-style:normal;display:block;margin-bottom:6px}
.quote p{font-size:13.5px;color:#6B655C;line-height:1.7}
.milestone{display:flex;gap:12px;align-items:flex-start;background:#F9F5EC;border:1px solid #EFE7D8;border-radius:13px;padding:13px 14px;margin-bottom:14px}
.milestone .mt{font-size:13.5px;font-weight:600;line-height:1.45;margin-bottom:4px}
.milestone .ms{font-size:12px;color:#6B655C;line-height:1.6}
.done{display:flex;align-items:center;gap:13px;margin-bottom:18px}
.done .txt b{display:block;font-size:15.5px;font-weight:600;letter-spacing:-.01em}
.done .txt span{font-size:12.5px;color:#A79E90;display:block;margin-top:3px}
.pills{display:flex;gap:8px;margin-bottom:18px}
.pill{flex:1;height:40px;border-radius:11px;border:1px solid #E6DFD3;background:#FFF;display:flex;align-items:center;justify-content:center;font-size:13.5px;color:#6B655C}
.pill.on{background:#2E4A38;border-color:#2E4A38;color:#F7F4EC;font-weight:500}
.input{border:1px solid #E6DFD3;border-radius:13px;padding:14px 14px 12px;min-height:92px;position:relative;margin-bottom:14px}
.input p{font-size:14px;line-height:1.75}
.input .ph{color:#C4BAAB}
.input .cnt{position:absolute;right:14px;bottom:11px;font-size:11px;color:#C4BAAB}
.empty{text-align:center;padding:8px 0 4px}
.empty p{font-size:13px;color:#6B655C;line-height:1.7}
"""

JS_ART = r"""
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}}
function grow(seed){
  const rng=mulberry32(seed),br=[],tp=[];
  (function rec(x,y,len,ang,w,d){
    const x2=x+Math.cos(ang)*len,y2=y+Math.sin(ang)*len;
    const mx=(x+x2)/2+(rng()-.5)*len*.2,my=(y+y2)/2+(rng()-.5)*len*.2;
    br.push({d:`M${x.toFixed(1)} ${y.toFixed(1)} Q${mx.toFixed(1)} ${my.toFixed(1)} ${x2.toFixed(1)} ${y2.toFixed(1)}`,w:+w.toFixed(2)});
    if(d>=5||len<9){tp.push({x:x2,y:y2});return;}
    const n=d<2?2:(rng()>.34?2:3);
    for(let i=0;i<n;i++){rec(x2,y2,len*(.68+rng()*.12),ang+(i-(n-1)/2)*(.5+rng()*.26)+(rng()-.5)*.16,Math.max(.7,w*.62),d+1);}
  })(0,0,96,-Math.PI/2,7.4,0);
  tp.sort((a,b)=>b.y-a.y);
  return {br,tp};
}
function treeG(T,show,freshN,opts){
  const o=opts||{};let g='';
  T.br.forEach(b=>{g+=`<path d="${b.d}" fill="none" stroke="${o.stroke||'#2E4A38'}" stroke-width="${(b.w*(o.scale||1)).toFixed(2)}" stroke-linecap="round" opacity="${o.op||.9}"/>`});
  T.tp.slice(0,show).forEach((t,i)=>{
    const isFresh=freshN>0&&i>=show-freshN;
    if(o.hollowTop&&i<1){g+=`<circle cx="${t.x.toFixed(1)}" cy="${t.y.toFixed(1)}" r="4.1" fill="#FAF7F1" stroke="#C9BFA9" stroke-width="1.2"/>`}
    else{g+=`<circle cx="${t.x.toFixed(1)}" cy="${t.y.toFixed(1)}" r="${(isFresh?4.3:3.4)*(o.scale||1)}" fill="${isFresh?'#B4653A':(o.leaf||'#4E7358')}" opacity="${isFresh?1:.86}"/>`}
  });
  return g;
}
const SPROUT=`<svg viewBox="0 0 300 260" preserveAspectRatio="xMidYMax meet" xmlns="http://www.w3.org/2000/svg"><ellipse cx="150" cy="238" rx="74" ry="9" fill="#EFE9DC" opacity=".7"/><path d="M150 236 V196" stroke="#4E7358" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M150 210 C150 202 143 195 134 193 C134 202 141 209 150 210 Z" fill="#4E7358"/><path d="M150 200 C150 193 157 187 165 185 C165 193 158 199 150 200 Z" fill="#7A9A80" opacity=".85"/><circle cx="150" cy="192" r="2.6" fill="#B4653A"/><circle cx="150" cy="236" r="11" fill="none" stroke="#E6DFD3" stroke-width="1"/><circle cx="150" cy="236" r="19" fill="none" stroke="#EFE9DC" stroke-width="1"/></svg>`;
function artSVG(a){
  if(!a||a.type==='none')return '';
  if(a.type==='sprout')return SPROUT;
  if(a.type==='forest'){
    const T=grow(a.seed||20261207),S=Math.min(a.leaves||49,T.tp.length);
    return `<svg viewBox="-190 -300 380 302" preserveAspectRatio="xMidYMax meet" xmlns="http://www.w3.org/2000/svg"><g transform="translate(-104,0) scale(.62)" opacity=".38">${treeG(grow(7788),40,0,{leaf:'#7C8F7E'})}</g><g transform="translate(108,0) scale(.5)" opacity=".3">${treeG(grow(3399),34,0,{leaf:'#7C8F7E'})}</g><g transform="translate(0,6) scale(.92)">${treeG(T,S,5,{})}</g></svg>`;
  }
  const T=grow(a.seed||20261207),S=Math.min(a.leaves||49,T.tp.length);
  return `<svg viewBox="-160 -320 320 322" preserveAspectRatio="xMidYMax meet" xmlns="http://www.w3.org/2000/svg">${treeG(T,S,a.fresh||0,{hollowTop:!!a.hollowTop})}</svg>`;
}
document.querySelectorAll('[data-art]').forEach(el=>{
  el.insertAdjacentHTML('afterbegin', artSVG(JSON.parse(el.dataset.art)));
});
"""

BAT = ('<svg width="17" height="12" viewBox="0 0 17 12"><rect width="3" height="4.5" rx="1" y="7.5" fill="#1F1D1A"/>'
       '<rect x="4.6" y="5" width="3" height="7" rx="1" fill="#1F1D1A"/>'
       '<rect x="9.2" y="2.4" width="3" height="9.6" rx="1" fill="#1F1D1A"/>'
       '<rect x="13.8" width="3" height="12" rx="1" fill="#1F1D1A"/></svg>')

CHECK = ('<svg width="42" height="42" viewBox="0 0 42 42"><circle cx="21" cy="21" r="21" fill="#E4EFE6"/>'
         '<path d="M13 21.6l5.4 5.2 10.6-11" stroke="#2E4A38" stroke-width="2.3" fill="none" '
         'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def screen_html(s: dict) -> str:
    art = s.get("art") or {"type": "none"}
    art_attr = json.dumps(art, ensure_ascii=False).replace('"', "&quot;")
    has_art = art.get("type", "none") != "none"
    # art 为空时不渲染 .pic 与地面线，避免上半屏留出一大片死白
    pic_html = (
        f'<div class="pic" data-art="{art_attr}"><div class="gnd"></div></div>'
        if has_art
        else '<div class="pic-pad"></div>'
    )
    note = s.get("note", "")
    note_cls = "note warm" if s.get("noteWarm") else "note"
    note_html = f'<span class="{note_cls}">{note}</span>' if note else ""

    body = s.get("body", "")
    if s.get("done"):
        d = s["done"]
        body = (
            f'<div class="done">{CHECK}<div class="txt"><b>{d.get("title","")}</b>'
            f'<span>{d.get("sub","")}</span></div></div><div class="divider"></div>' + body
        )

    primary = s.get("primary", "")
    btn_cls = "btn ghost" if s.get("primaryGhost") else "btn"
    btn = f'<button class="{btn_cls}">{primary}</button>' if primary else ""

    secs = s.get("secondary") or []
    duo = ""
    if secs:
        parts = '<div class="sep"></div>'.join(f'<button>{x}</button>' for x in secs)
        duo = f'<div class="duo">{parts}</div>'

    cap = s.get("caption") or {}
    cap_html = ""
    if cap:
        cap_html = (
            f'<div class="cap"><b>{cap.get("title","")}</b>'
            f'<span>{cap.get("text","")}</span>'
            + (f'<em>{cap["risk"]}</em>' if cap.get("risk") else "")
            + "</div>"
        )

    # sheetHeight:
    #   数字    = 固定 px，从底部顶起该高度
    #   "auto"  = 由内容决定高度，抽屉自底部向上长（上方有可视化层时用这个）
    #   "fill"  = 没有可视化层时用，面板紧接标题铺到屏底，把空出来的上半屏吃掉
    sh = s.get("sheetHeight", 430)
    if sh == "fill":
        sheet_cls, sheet_style = "sheet fill", ""
    elif sh == "auto":
        sheet_cls, sheet_style = "sheet", "height:auto;min-height:400px;padding-top:20px"
    else:
        sheet_cls, sheet_style = "sheet", f"height:{sh}px"

    return f"""
  <div class="col">
    <div class="device">
      <div class="sbar"><span>{s.get("status","09:41")}</span><div class="ic">{BAT}<div class="bat"></div></div></div>
      <div class="top">
        <div class="eyebrow">{s.get("eyebrow","")}</div>
        <div class="hrow"><h2>{s.get("h1","")}</h2>{note_html}</div>
      </div>
      {pic_html}
      <div class="{sheet_cls}" style="{sheet_style}">
        <div class="grab"></div>
        <div class="ttl">{s.get("sheetTitle","")}</div>
        <div class="sub">{s.get("sheetSub","")}</div>
        {body}
        {btn}
        {duo}
      </div>
    </div>
    {cap_html}
  </div>"""


def build(spec: dict) -> str:
    screens = "".join(screen_html(s) for s in spec["screens"])
    head = ""
    if spec.get("title"):
        head = (
            f'<div class="head"><h1>{spec["title"]}</h1>'
            f'<p>{spec.get("intro","")}</p></div>'
        )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{spec.get("title","设计稿")}</title>
<style>{CSS}</style>
</head>
<body>
{head}
<div class="stage">{screens}
</div>
<script>{JS_ART}</script>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="JSON 规格编译为多屏手机设计稿 HTML")
    ap.add_argument("spec", help="JSON 规格文件")
    ap.add_argument("-o", "--out", required=True, help="输出 HTML 路径")
    ap.add_argument("--then-shot", action="store_true", help="编译后立即截图")
    ap.add_argument("--width", type=int, default=None, help="截图视口宽度")
    args = ap.parse_args()

    spec_path = Path(args.spec).expanduser().resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))

    html = build(spec)
    out = Path(args.out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"ok  {out}  ({len(spec['screens'])} 屏)")

    if args.then_shot:
        n = len(spec["screens"])
        w = args.width or (40 * 2 + 390 * n + 40 * (n - 1) + 80)
        shot = Path(__file__).with_name("shot.py")
        subprocess.run(
            [sys.executable, str(shot), str(out), "--width", str(w), "--height", "1180"],
            check=False,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
