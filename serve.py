"""Serve the portfolio and its contact endpoint using only the Python standard library."""
import argparse
import hashlib
import hmac
import html
import json
import logging
import os
import re
import secrets
import smtplib
import ssl
import threading
import time
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parent
CONTACT = "kirthivasan09@gmail.com"
TOPICS = {"collaboration":"A collaboration proposal","question":"A question","other":"Something else"}
LIMIT = 5
WINDOW = 600
RATE_KEY = secrets.token_bytes(32)
EMAIL_PATTERN = re.compile(r"[^\s@<>\r\n]+@[^\s@<>\r\n]+\.[^\s@<>\r\n]+")
PUBLIC_FILES = {"index.html","404.html","tokens.css","style.css","script.js","project.html","project.js","sitemap.xml","robots.txt","CNAME"}
TYPES = {".html":"text/html; charset=utf-8",".svg":"image/svg+xml",".css":"text/css; charset=utf-8",".js":"text/javascript; charset=utf-8",
         ".woff":"font/woff",".webp":"image/webp",".jpg":"image/jpeg",".jpeg":"image/jpeg",".png":"image/png",".pdf":"application/pdf",
         ".mp4":"video/mp4",".xml":"application/xml",".ico":"image/x-icon",".txt":"text/plain; charset=utf-8"}

class AttemptLimit:
    def __init__(self):
        self.requests = {}
        self.lock = threading.Lock()

    def allow(self, address):
        key = hmac.digest(RATE_KEY,address.encode(),hashlib.sha256)
        now = time.monotonic()
        with self.lock:
            self.requests = {k:v for k,v in self.requests.items() if v[0]+WINDOW>now}
            start, count = self.requests.get(key,(now,0))
            if count >= LIMIT:
                return False
            self.requests[key] = (start,count+1)
            return True

attempts = AttemptLimit()

def validate(data):
    errors = {}
    if not 1<=len(data["name"])<=100 or any(c in data["name"] for c in "\r\n"):
        errors["name"] = "Enter your name (1 to 100 characters)."
    if data["topic"] not in TOPICS:
        errors["topic"] = "Choose a reason for writing."
    if not 2<=len(data["message"])<=5000:
        errors["message"] = "Write a message between 2 and 5,000 characters."
    if len(data["email"])>254 or not EMAIL_PATTERN.fullmatch(data["email"]):
        errors["email"] = "Enter a complete email address."
    return errors

def deliver(data):
    host = os.environ.get("PORTFOLIO_SMTP_HOST")
    sender = os.environ.get("PORTFOLIO_MAIL_FROM")
    if not host or not sender:
        raise RuntimeError("Mail delivery is unconfigured")
    msg = EmailMessage()
    msg["To"] = os.environ.get("PORTFOLIO_MAIL_TO",CONTACT)
    msg["From"] = sender
    msg["Reply-To"] = data["email"]
    msg["Subject"] = "Portfolio enquiry · "+TOPICS[data["topic"]]
    msg.set_content(f"From {data['name']} <{data['email']}>\n\n{data['message']}")
    mode = os.environ.get("PORTFOLIO_SMTP_SECURITY","starttls")
    if mode not in ("starttls","ssl","local") or (mode=="local" and host not in ("127.0.0.1","localhost","::1")):
        raise RuntimeError("Invalid SMTP security setting")
    port = int(os.environ.get("PORTFOLIO_SMTP_PORT","465" if mode=="ssl" else "587"))
    context = ssl.create_default_context()
    client = smtplib.SMTP_SSL(host,port,timeout=12,context=context) if mode=="ssl" else smtplib.SMTP(host,port,timeout=12)
    with client:
        if mode=="starttls":
            client.starttls(context=context)
        if os.environ.get("PORTFOLIO_SMTP_USER"):
            client.login(os.environ["PORTFOLIO_SMTP_USER"],os.environ["PORTFOLIO_SMTP_PASSWORD"])
        client.send_message(msg)

class PortfolioHandler(BaseHTTPRequestHandler):
    server_version="Portfolio"
    def log_message(self, fmt, *args):
        # Keep enquiry payloads and identifying addresses out of the application logs.
        pass

    def respond(self,code,payload,ctype,head=False,extra=None):
        self.send_response(code)
        self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(payload)))
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","strict-origin-when-cross-origin")
        for name,value in (extra or {}).items():
            self.send_header(name,value)
        self.end_headers()
        if not head:
            self.wfile.write(payload)

    def result(self, code, data):
        if "application/json" in self.headers.get("Accept",""):
            body=json.dumps(data).encode()
            self.respond(code,body,"application/json; charset=utf-8",extra={"Cache-Control":"no-store"})
        else:
            title = "Thank you for writing." if data.get("sent") else "Your message needs another look."
            message = "Your message is on its way to my inbox." if data.get("sent") else " ".join(data.get("errors",{}).values()) or data.get("message","Please try again.")
            page=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><link rel="stylesheet" href="/tokens.css"><link rel="stylesheet" href="/style.css"><main class="shell section"><p class="eyebrow">Correspondence</p><h1>{title}</h1><p class="standfirst">{html.escape(message)}</p><div class="actions"><a class="text-link" href="/en/contact/#write">Return to contact</a><a class="text-link" href="mailto:{CONTACT}">{CONTACT}</a></div></main></html>"""
            self.respond(code,page.encode("utf-8"),"text/html; charset=utf-8",extra={"Cache-Control":"no-store"})

    def do_POST(self):
        if urlsplit(self.path).path!="/api/contact":
            return self.result(404,{"message":"Unknown endpoint."})
        origin=self.headers.get("Origin")
        if origin and urlsplit(origin).netloc!=self.headers.get("Host"):
            return self.result(403,{"message":"Open the contact page and try again."})
        try:
            length=int(self.headers.get("Content-Length","0"))
        except ValueError:
            length=0
        if not 0<length<=32768:
            return self.result(413,{"message":"The message is empty or too large."})
        if not attempts.allow(self.client_address[0]):
            return self.result(429,{"message":"Please try again in ten minutes or email me directly."})
        ctype=self.headers.get("Content-Type","").split(";")[0].strip()
        try:
            raw=self.rfile.read(length).decode("utf-8")
            if ctype=="application/json":
                fields=json.loads(raw)
            elif ctype=="application/x-www-form-urlencoded":
                fields={k:v[-1] for k,v in parse_qs(raw,max_num_fields=10).items()}
            else:
                return self.result(415,{"message":"Unsupported form format."})
            if not isinstance(fields,dict) or any(not isinstance(v,str) for v in fields.values()):
                raise ValueError
            data={k:fields.get(k,"").strip() for k in ["name","topic","message","email","website"]}
        except (ValueError,UnicodeError):
            return self.result(400,{"message":"The submission could not be read."})
        if data["website"]:
            return self.result(200,{"sent":True})
        errors=validate(data)
        if errors:
            return self.result(422,{"errors":errors})
        try:
            deliver(data)
        except (RuntimeError,OSError,smtplib.SMTPException,ValueError,KeyError):
            return self.result(503,{"message":"Email delivery is unavailable. Please use the direct email address."})
        self.result(200,{"sent":True})

    def do_HEAD(self):
        self.serve_file(head=True)

    def do_GET(self):
        self.serve_file(head=False)

    def serve_file(self,head):
        path=unquote(urlsplit(self.path).path)
        file=(ROOT/path.lstrip("/")).resolve()
        permitted=(file.is_relative_to(ROOT/"assets") or file.is_relative_to(ROOT/"en") or file.name in PUBLIC_FILES and file.parent==ROOT or file==ROOT)
        if permitted and file.is_dir() and not path.endswith("/"):
            self.send_response(301)
            self.send_header("Location",urlsplit(self.path).path+"/")
            self.end_headers()
            return
        if file.is_dir():
            file=file/"index.html"
        source_dir=ROOT/"assets"/"illustrations"/"source"
        if not permitted or file.is_relative_to(source_dir) or not file.is_file():
            return self.respond(404,(ROOT/"404.html").read_bytes(),"text/html; charset=utf-8",head)
        size=file.stat().st_size
        start,end=0,size-1
        range_header=self.headers.get("Range","")
        status=200
        if range_header and file.suffix==".mp4":
            match=re.fullmatch(r"bytes=(\d+)-(\d*)",range_header)
            if match:
                start=int(match[1])
                end=min(int(match[2]),end) if match[2] else end
                if start>end:
                    return self.respond(416,b"","text/plain",head,{"Content-Range":f"bytes */{size}"})
                status=206
        self.send_response(status)
        self.send_header("Content-Type",TYPES.get(file.suffix.lower(),"application/octet-stream"))
        self.send_header("Content-Length",str(end-start+1))
        self.send_header("Cache-Control","public, max-age=86400" if file.is_relative_to(ROOT/"assets") else "no-cache")
        self.send_header("X-Content-Type-Options","nosniff")
        if file.suffix==".mp4":
            self.send_header("Accept-Ranges","bytes")
        if status==206:
            self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
        self.end_headers()
        if not head:
            try:
                with file.open("rb") as stream:
                    stream.seek(start)
                    remaining=end-start+1
                    while remaining:
                        chunk=stream.read(min(remaining,65536))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining-=len(chunk)
            except (ConnectionResetError,BrokenPipeError,ConnectionAbortedError):
                pass

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8000)
    parser.add_argument("--host",default="127.0.0.1")
    args=parser.parse_args()
    with ThreadingHTTPServer((args.host,args.port),PortfolioHandler) as server:
        print(f"Portfolio at http://{args.host}:{server.server_port}/",flush=True)
        server.serve_forever()
