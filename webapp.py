#!/usr/bin/env python3
# webapp.py — веб-интерфейс поверх main.py (Termux Edition)

import os, sys, json, re, socket, threading, urllib.parse, random, string
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main as osint

PORT = int(os.environ.get("PORT", "8090"))
PASSWORD = "129011"
TOKEN_FILE = os.path.expanduser("~/.osint_web_token")

def get_token():
    if os.path.exists(TOKEN_FILE):
        return open(TOKEN_FILE).read().strip()
    t = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(24))
    open(TOKEN_FILE, "w").write(t)
    return t

TOKEN = get_token()

HTML = r"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Legion Carnaj Web</title>
<style>
:root{--bg:#0b0812;--card:#15101f;--acc:#a855f7;--txt:#e5def5;--dim:#8b7fa3;--red:#ef4444;--grn:#22c55e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font-family:system-ui,sans-serif}
header{padding:18px;border-bottom:1px solid #2a1f3d;display:flex;justify-content:space-between;align-items:center}
h1{margin:0;font-size:20px;color:var(--acc)}
.wrap{max-width:900px;margin:0 auto;padding:16px}
.card{background:var(--card);border:1px solid #2a1f3d;border-radius:12px;padding:16px;margin-bottom:14px}
label{display:block;font-size:13px;color:var(--dim);margin-bottom:4px}
input,select,textarea{width:100%;background:#0f0b17;border:1px solid #2a1f3d;color:var(--txt);border-radius:8px;padding:10px;font-size:15px;margin-bottom:10px}
button{background:var(--acc);color:#fff;border:0;border-radius:8px;padding:10px 16px;font-size:15px;cursor:pointer}
button.sec{background:#2a1f3d}
.row{display:flex;gap:10px}.row>*{flex:1}
pre{background:#0f0b17;border:1px solid #2a1f3d;border-radius:8px;padding:12px;overflow:auto;font-size:13px;white-space:pre-wrap;word-break:break-word}
.hidden{display:none}
.tag{display:inline-block;background:#2a1f3d;border-radius:6px;padding:2px 8px;margin:2px;font-size:12px}
a{color:#c084fc;text-decoration:none}a:hover{text-decoration:underline}
</style></head><body>
<header><h1>Legion Carnaj · Web</h1><span id="who" style="color:var(--dim);font-size:13px"></span></header>
<div class="wrap">

<div id="login" class="card">
  <label>Код доступа</label>
  <input id="pw" type="password" placeholder="129011">
  <button onclick="doLogin()">Войти</button>
</div>

<div id="app" class="hidden">
  <div class="card">
    <div class="row">
      <div><label>Тип поиска</label>
      <select id="type">
        <option value="phone">Номер</option>
        <option value="identity">Личность по номеру</option>
        <option value="email">Email</option>
        <option value="ip">IP</option>
        <option value="fio">ФИО</option>
        <option value="nick">Ник (700+)</option>
        <option value="photo">Фото URL</option>
        <option value="exif">EXIF (путь)</option>
      </select></div>
    </div>
    <div id="fioExtra" class="row hidden">
      <div><label>Город</label><input id="city"></div>
      <div><label>Год рождения</label><input id="year"></div>
    </div>
    <label id="valLabel">Значение</label>
    <input id="val" placeholder="Введите данные">
    <button onclick="doSearch()">Запустить</button>
    <button class="sec" onclick="clearOut()">Очистить</button>
  </div>

  <div class="card">
    <label>Логгер ссылок</label>
    <div class="row">
      <div><label>Маска</label>
        <select id="mask"><option value="1">ТГК</option><option value="2">Подарок</option><option value="3">Профиль</option><option value="4">Сайт</option><option value="5">Пиксель</option></select>
      </div>
      <div><label>Редирект</label><input id="redir" value="https://t.me/"></div>
    </div>
    <button onclick="startLogger()">Старт логгера</button>
    <span id="loggerMsg" style="color:var(--dim);margin-left:10px"></span>
    <div id="loggerLink" style="margin-top:10px"></div>
  </div>

  <div class="card">
    <label>Результат</label>
    <pre id="out">—</pre>
  </div>
</div>
</div>
<script>
let token="";
function show(id){document.getElementById(id).classList.remove("hidden")}
function hide(id){document.getElementById(id).classList.add("hidden")}
async function doLogin(){
  const pw=document.getElementById("pw").value.trim();
  const r=await fetch("/api/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({password:pw})});
  const j=await r.json();
  if(j.ok){token=j.token;hide("login");show("app");document.getElementById("who").textContent="доступ открыт";}
  else alert("Неверный код");
}
document.getElementById("type").addEventListener("change",e=>{
  const t=e.target.value;
  document.getElementById("fioExtra").classList.toggle("hidden",t!=="fio");
  const labels={phone:"Номер",identity:"Номер",email:"Email",ip:"IP",fio:"ФИО",nick:"Ник",photo:"URL картинки",exif:"Путь к файлу"};
  document.getElementById("valLabel").textContent=labels[t]||"Значение";
});
async function doSearch(){
  const t=document.getElementById("type").value;
  const v=document.getElementById("val").value.trim();
  if(!v){alert("Введите данные");return;}
  const body={type:t,value:v,token};
  if(t==="fio"){body.city=document.getElementById("city").value.trim();body.year=document.getElementById("year").value.trim();}
  document.getElementById("out").textContent="Поиск...";
  const r=await fetch("/api/search",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  const j=await r.json();
  document.getElementById("out").textContent=j.result||JSON.stringify(j,null,2);
}
async function startLogger(){
  const mask=document.getElementById("mask").value;
  const redir=document.getElementById("redir").value.trim();
  const r=await fetch("/api/logger",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({mask,redirect:redir,token})});
  const j=await r.json();
  document.getElementById("loggerMsg").textContent=j.ok?"запущен":"ошибка";
  document.getElementById("loggerLink").innerHTML=j.link?`Ссылка: <a href="${j.link}" target="_blank">${j.link}</a>`:"";
}
function clearOut(){document.getElementById("out").textContent="—";}
</script>
</body></html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args): pass

    def _send(self, code, body, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, HTML.encode("utf-8"), "text/html; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(length) if length else b""
        try: data = json.loads(raw.decode("utf-8", "ignore"))
        except Exception: data = {}

        if self.path == "/api/login":
            ok = data.get("password") == PASSWORD
            self._send(200, json.dumps({"ok": ok, "token": TOKEN if ok else None}).encode())
            return

        if data.get("token") != TOKEN:
            self._send(403, json.dumps({"error": "auth"}).encode())
            return

        if self.path == "/api/search":
            t = data.get("type"); v = data.get("value")
            result = ""
            try:
                if t == "phone":
                    r = osint.phone_search(v, silent=True)
                    result = format_phone(r)
                elif t == "identity":
                    r = osint.phone_identity(v, silent=True)
                    result = format_identity(r)
                elif t == "email":
                    r = osint.email_search(v, silent=True)
                    result = format_email(r)
                elif t == "ip":
                    r = osint.ip_search(v)
                    result = format_ip(r)
                elif t == "fio":
                    r = osint.fio_search(v, city=data.get("city") or None, year=data.get("year") or None)
                    result = format_fio(r)
                elif t == "nick":
                    r = osint.username_search_fast(v)
                    result = format_nick(r)
                elif t == "photo":
                    r = osint.photo_search(v)
                    result = "\n".join(f"{k}: {u}" for k, u in r.items())
                elif t == "exif":
                    r = osint.exif_extract(v)
                    result = json.dumps(r, ensure_ascii=False, indent=2)
                else:
                    result = "неизвестный тип"
            except Exception as e:
                result = f"Ошибка: {e}"
            self._send(200, json.dumps({"ok": True, "result": result}, ensure_ascii=False).encode())
            return

        if self.path == "/api/logger":
            try:
                mask = int(data.get("mask", "1"))
                redir = data.get("redirect") or "https://t.me/"
                port = 8080
                for p in range(8080, 8100):
                    try:
                        test = socket.socket(); test.bind(("0.0.0.0", p)); test.close(); port = p; break
                    except OSError: continue
                osint.logger_start_async(port, redir)
                tok = osint.rand_token()
                base = f"http://{osint.get_local_ip()}:{port}"
                link = {1: f"{base}/tg/{tok}", 2: f"{base}/gift/{tok}", 3: f"{base}/profile/{tok}",
                        4: f"{base}/site/{tok}", 5: f"{base}/pixel.gif"}.get(mask, base)
                self._send(200, json.dumps({"ok": True, "link": link}).encode())
            except Exception as e:
                self._send(200, json.dumps({"ok": False, "error": str(e)}).encode())
            return

        self._send(404, b"{}")

def format_phone(r):
    lines = []
    pn = r.get("phonenumbers", {})
    if pn: lines.append(f"Регион: {pn.get('region','—')} | Оператор: {pn.get('carrier','—')} | Тип: {pn.get('type','—')}")
    cf = r.get("cyberfind") or {}
    for s, u in (cf.get("links") or [])[:15]: lines.append(f"{s}: {u}")
    idn = r.get("identity") or {}
    if idn.get("names"): lines.append("ФИО: " + ", ".join(idn["names"]))
    if idn.get("dates"): lines.append("Дата: " + ", ".join(idn["dates"]))
    return "\n".join(lines) or "—"

def format_identity(r):
    lines = []
    for k, lb in [("names","ФИО"),("dates","Дата"),("cities","Город"),("emails","Email"),("addresses","Адрес")]:
        if r.get(k): lines.append(f"{lb}: " + ", ".join(r[k]))
    if not lines: lines.append("Публичных данных не найдено")
    return "\n".join(lines)

def format_email(r):
    lines = [f"Домен: {r.get('domain','—')}", f"Gravatar: {r.get('gravatar','—')}"]
    hh = r.get("holehe") or {}
    if hh.get("sites"): lines.append("holehe: " + ", ".join(hh["sites"][:20]))
    return "\n".join(lines)

def format_ip(r):
    lines = [f"{k}: {r.get(k,'—')}" for k in ("country","region","city","isp","org","as","timezone","reverse_dns") if r.get(k)]
    return "\n".join(lines)

def format_fio(r):
    lines = []
    for it in r.get("found", [])[:10]:
        lines.append(f"{it['title'][:70]} — {it['url'][:80]}")
    return "\n".join(lines) or "—"

def format_nick(r):
    lines = [f"{f['site']}: {f['url']}" for f in r.get("found", [])[:20]]
    return "\n".join(lines) or "профили не найдены"

if __name__ == "__main__":
    print(f"[*] Веб-сервер: http://0.0.0.0:{PORT}")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()