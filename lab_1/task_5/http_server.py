from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading

# shared token between the Tor-facing server and the VPN-facing server
token = ""

# handler for the server reached through Tor
class testHTTPServer_RequestHandler(BaseHTTPRequestHandler):
    server_version = "server"
    sys_version = ""

    def do_GET(self):
        message = ""

        if self.path == "/":
            self.send_response(200)
        else:
            self.send_response(404)
        
        self.send_header('Content-type','application/json')
        self.end_headers()
       
        self.wfile.write(bytes(message, "utf8"))
        return

    def do_POST(self):
        global token
        message = ""

        #check the path
        if self.path == "/claim":
            length = int(self.headers.get("Content-Length", 0))
            #reject bodies larger than 64 KiB
            if length < 0 or length > 64 * 1024:
                self.send_response(413)
                self.send_header('Content-Length','0')
                self.end_headers()
                return

            #store the posted token in the global variable 
            body = self.rfile.read(length)
            token = body.decode('UTF-8')
            self.send_response(200)
        else:
            self.send_response(404)
        
        self.send_header('Content-type','application/json')
        self.end_headers()
        
        self.wfile.write(bytes(message, "utf8"))    
        return

    #any unsupported method
    def method_not_allowed (self):
        self.send_response(405)
        self.send_header('Allowed','GET,POST,DELETE')
        self.send_header('Content-Length','0')
        self.end_headers()


    def __getattr__(self, name):
        if name.startswith("do_"):
            return self.method_not_allowed
        raise AttributeError(name)

#handler for the server reached through the VPN
class VPNHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        message = ""
        
        if self.path == "/claim":
            # return the token that was stored via Tor
            self.send_response(200)
            message = token
        else:
            self.send_response(404)
        
        self.send_header('Content-type','application/json')
        self.end_headers()
        
        self.wfile.write(bytes(message, "utf8"))
        return

def run():
    print('Avvio del server...')
    server_address = ('127.0.0.1', 8080)
    vpn_server = ('10.8.0.14',8090)
    httpd = ThreadingHTTPServer(server_address, testHTTPServer_RequestHandler)
    vpn_server = ThreadingHTTPServer(vpn_server,VPNHandler)

    #Tor server in a backgrounf thread, VPN server in the main thread
    threading.Thread(target=httpd.serve_forever,daemon=True).start()
    vpn_server.serve_forever()
    print('Server in esecuzione...')


run()