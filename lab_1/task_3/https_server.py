from http.server import BaseHTTPRequestHandler, HTTPSServer, HTTPServer
from http.cookies import SimpleCookie, CookieError
import ssl
import threading
from urllib.parse import unquote
import re
import json
import secrets

#client request handler
class HTTPSServer_RequestHandler(BaseHTTPRequestHandler):
    #shared across all requests: session token -> username
    users = {}

    #helper: send a status code with an empty body
    def send_response_status(self,status):
        self.send_response(status)
        self.send_header("Content-Length","0")
        self.end_headers()

    #handles GET requests 
    def do_GET(self):

        #check the path
        if self.path == "/":
            self.send_response_status(200)
            return
        elif self.path == "/whoami":
            #read the client certificate and extract its commonName
            cert = self.connection.getpeercert()
            cn = None
            for rdn in cert["subject"]:
                for key,value in rdn:
                    if key == "commonName":
                        cn = value

            body = cn.encode("utf-8")
            self.send_response(200)
            self.send_header('Content-type','application/json')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            
            self.wfile.write(body)
            return
        elif self.path != "/me":
            self.send_response_status(404)
            return

        #try to read the session cookie, 401 if it is missing or malformed
        try: 
            cookie = SimpleCookie(self.headers.get('Cookie'))
        except CookieError:
            self.send_response_status(401)
            return

        if "session" not in cookie:
            self.send_response_status(401)
            return

        token = cookie["session"].value #token value from the session cookie
        user = type(self).users.get(token) #user for that token, stored in the dictionary

        body = json.dumps({"user": user}).encode("utf-8")
        self.send_response(200)
        self.send_header('Content-type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
       
        self.wfile.write(body)
        return

    #handles POST requests
    def do_POST(self):

        if(self.path != "/login"):
            self.send_response_status(404)
            return

        #require a JSON body
        if self.headers.get("Content-Type","") != "application/json":
            self.send_response_status(415)
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        #parse the JSON body
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            self.send_response_status(400)
            return

        #must be an object with a "user" field
        if not isinstance(data,dict) or not isinstance(data.get("user"),str):
            self.send_response_status(400)
            return

        #check the password
        if data.get("password") != "netsec" :
            self.send_response_status(401)
            return

        #create a random session token and store it in the dictionary
        token = secrets.token_hex()
        type(self).users[token] = data["user"]

        #build the session cookie
        cookie = SimpleCookie()
        cookie["session"] = token
        cookie["session"]["secure"] = True
        cookie["session"]["httponly"] = True
        cookie["session"]["path"] = "/"


        self.send_response(200)
        self.send_header('Content-type','application/json')
        self.send_header('Content-Length','0')
        self.send_header('Set-Cookie',cookie["session"].OutputString())
        self.end_headers()
        return

#requests handler for the mTLS server
class mTLSServer_RequestHandler(BaseHTTPRequestHandler):

    #helper: send a status code with an empty body
    def send_response_status(self,status):
        self.send_response(status)
        self.send_header("Content-Length","0")
        self.end_headers()

    #handles GET requests
    def do_GET(self):

        if self.path != "/whoami":
            self.send_response_status(404)
            return

        #read the client certificate and extract its commonName
        cert = self.connection.getpeercert()
        cn = None
        for rdn in cert["subject"]:
            for key,value in rdn:
                if key == "commonName":
                    cn = value

        body = cn.encode("utf-8")
        self.send_response(200)
        self.send_header('Content-type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        
        self.wfile.write(body)
        return
        

def run():
    print('Avvio dei server...')


    login_server = HTTPSServer(('',8443),HTTPSServer_RequestHandler,certfile="server.crt",keyfile="server.key")

    mtls_server = HTTPServer(('',8444),mTLSServer_RequestHandler)

    #TLS context that requires a valid client certificate
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile="server.crt",keyfile="server.key")
    context.load_verify_locations(cafile="ca.crt")
    context.verify_mode = ssl.CERT_REQUIRED

    mtls_server.socket = context.wrap_socket(mtls_server.socket, server_side=True)

    #run the login server in background thread, the mTLS server in the main one
    threading.Thread(target=login_server.serve_forever, daemon=True).start()
    print('Server in esecuzione...')
    mtls_server.serve_forever()

run()