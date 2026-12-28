import socket, secrets, time, threading, ipaddress, webbrowser, json, collections
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

root=Path(__file__).resolve().parent
key=secrets.token_hex(24)
pin=str(secrets.randbelow(900000)+100000)
session=secrets.token_hex(24)
shots=collections.deque(maxlen=12)
attempts=collections.defaultdict(collections.deque)
frame=None
stamp=0
lock=threading.Condition()
seq=gap=0
local=None
remote=None

class Handler(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    disable_nagle_algorithm=True
    def log_message(self,*args): pass
    def setup(self):
        super().setup()
        self.connection.settimeout(6)
    def reply(self,body=b'',status=200,mime='text/plain',cookie=False):
        if isinstance(body,str): body=body.encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        if self.path=='/live' and status==200:
            for name,val in self.stats.items(): self.send_header(name,str(val))
        if cookie: self.send_header('Set-Cookie','door='+session+'; HttpOnly; SameSite=Strict; Path=/')
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self): self.route(False)
    def do_POST(self): self.route(True)
    def route(self,post):
        global frame,stamp,session,seq,gap
        host=self.server is local
        addr='%s:%s'%self.server.server_address
        if self.headers.get('Host')!=addr or (post and self.headers.get('Origin')!='http://'+addr):
            self.close_connection=True
            return self.reply(status=403)
        if post:
            self.close_connection=True
            try: n=int(self.headers['Content-Length'])
            except (ValueError,TypeError): return self.reply(status=400)
            if not 0<=n<=2000000: return self.reply(status=413)
            body=self.rfile.read(n)
            if len(body)!=n: return
            self.close_connection=self.headers.get("Connection","").lower()=="close"
        path=self.path
        if host:
            if not post and path=='/'+key:
                html=(root/'host.html').read_text(encoding='utf8')
                return self.reply(html.replace('PHONEURL','http://%s:%s'%remote.server_address).replace('PINCODE',pin),200,'text/html; charset=utf-8')
            if not post or self.headers.get('X-Key')!=key: return self.reply(status=403)
            with lock:
                if path=='/stop':
                    frame=None
                    stamp=0
                    lock.notify_all()
                    shots.clear()
                    session=secrets.token_hex(24)
                elif path in ('/frame','/motion') and body.startswith(b'\xff\xd8'):
                    frame=body
                    now=time.monotonic()
                    gap=round((now-stamp)*1000) if stamp else 0
                    stamp=now
                    seq+=1
                    lock.notify_all()
                    if path=='/motion': shots.appendleft((str(time.time_ns()),time.strftime('%H:%M:%S'),body))
                else: return self.reply(status=400)
            return self.reply()
        if path=='/' and not post:
            return self.reply((root/'view.html').read_bytes(),200,'text/html; charset=utf-8')
        with lock:
            if path=='/login' and post:
                tries=attempts[self.client_address[0]]
                now=time.monotonic()
                while tries and now-tries[0]>60: tries.popleft()
                if len(tries)>=6: return self.reply(status=429)
                if not secrets.compare_digest(body,pin.encode()):
                    tries.append(now)
                    return self.reply(status=403)
                return self.reply(cookie=True)
            if post or 'door='+session not in self.headers.get('Cookie','').split('; '):
                return self.reply(status=401)
            if path=='/live':
                start=time.monotonic()
                if frame and self.headers.get('X-Last')==str(seq):
                    lock.wait_for(lambda: not frame or self.headers.get('X-Last')!=str(seq),timeout=.8)
                if 'door='+session not in self.headers.get('Cookie','').split('; '): return self.reply(status=401)
                now=time.monotonic()
                if not frame or now-stamp>1.5 or self.headers.get('X-Last')==str(seq): return self.reply(status=204)
                self.stats={'X-Seq':seq,'X-Gap':gap,'X-Wait':round((now-start)*1000),'X-Age':round((now-stamp)*1000),'X-Shot':shots[0][0] if shots else 'none'}
                data=frame
            elif path=='/list':
                data=json.dumps([(i,t) for i,t,_ in shots])
            else: data=next((d for i,t,d in shots if path=='/shot/'+i),None)
        if data is None: return self.reply(status=404)
        return self.reply(data,200,'application/json' if path=='/list' else 'image/jpeg')

def main():
    global local,remote
    ips=[i for i in dict.fromkeys(socket.gethostbyname_ex(socket.gethostname())[2]) if any(ipaddress.ip_address(i) in ipaddress.ip_network(net) for net in ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12'))]
    if not ips: raise SystemExit('Connect to home Wi-Fi and restart.')
    if len(ips)>1:
        for j,i in enumerate(ips,1): print(j,i)
        ip=ips[int(input('Choose the number of your home Wi-Fi IPv4 address (check ipconfig): '))-1]
    else: ip=ips[0]
    local=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    remote=ThreadingHTTPServer((ip,8765),Handler)
    threading.Thread(target=remote.serve_forever,daemon=True).start()
    url='http://127.0.0.1:%d/'%local.server_port+key
    print('Laptop only:',url,'\nKeep this window open. Close it to end the server.')
    webbrowser.open(url)
    try: local.serve_forever()
    except KeyboardInterrupt: pass
if __name__=='__main__': main()
