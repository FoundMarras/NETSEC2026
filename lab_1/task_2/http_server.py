from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import unquote
import re
import json

#client request handler
class testHTTPServer_RequestHandler(BaseHTTPRequestHandler):
    #the notes shared across all requests
    notes = {}
    #the id counter
    id = 0

    #handles GET requests
    def do_GET(self):
        message = ""

        #check the path
        if self.path == "/":
            self.send_response(200)
        elif re.match(r'^/echo\?msg=',self.path):
            #return msg as JSON
            self.send_response(200)
            message = "{\"msg\":\"" + unquote(self.path.partition("msg=")[2]) + "\"}"
        elif re.match(r'^/notes/',self.path):

            # /notes/<id>, the id must be a number
            if not self.path.partition("/notes/")[2].isdigit():
                self.send_response(404)
                self.send_header('Content-Length','0')
                self.end_headers()
                return

            #Return the note corresponding to this ID
            int_id = int(self.path.partition("/notes/")[2])
            if int_id in type(self).notes:
                self.send_response(200)
                result = {"id": int_id, **type(self).notes[int_id]}
                message = json.dumps(result)
            else:
                self.send_response(404)
        else:
            self.send_response(404)
        
        self.send_header('Content-type','application/json')
        self.end_headers()

        #sending the response
        self.wfile.write(bytes(message, "utf8"))
        return

    #handles POST requests
    def do_POST(self):
        message = ""

        #check the path
        if self.path == "/notes":
            #read the request body
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)

            #the content-type must be JSON
            if self.headers.get("Content-Type","") != "application/json":
                self.send_response(415)
                self.send_header('Content-Length','0')
                self.end_headers()
                return

            #parse the JSON body
            try: 
                data = json.loads(body)
            except json.JSONDecodeError:
                self.send_response(400)
                self.send_header('Content-Length','0')
                self.end_headers()
                return

            #must be an object with a string "text"
            if not isinstance(data,dict) or not isinstance(data.get("text"),str):
                self.send_response(400)
                self.send_header('Content-Length','0')
                self.end_headers()
                return

            #store the note with a new id and return that id
            type(self).id += 1
            type(self).notes[type(self).id] = data
            message = json.dumps({"id": type(self).id})
            self.send_response(201)
        else:
            self.send_response(404)
        
        self.send_header('Content-type','application/json')
        self.end_headers()

        #sending the response
        self.wfile.write(bytes(message, "utf8"))    
        return

    #handles DELETE requests
    def do_DELETE(self):
        message = ""

        #check the path
        if re.match(r'^/notes/',self.path):
            # /notes/<id>, the id must be a number
            if not self.path.partition("/notes/")[2].isdigit():
                self.send_response(404)
                self.send_header('Content-Length','0')
                self.end_headers()
                return

            #delete the note if it exists
            int_id = int(self.path.partition("/notes/")[2])
            if int_id in type(self).notes:
                self.send_response(204)
                del type(self).notes[int_id]
            else:
                self.send_response(404)

        self.send_header('Content-type','application/json')
        self.end_headers()
        return

    #handles not-allowed-method requests
    def method_not_allowed (self):
        self.send_response(405)
        self.send_header('Allowed','GET,POST,DELETE')
        self.send_header('Content-Length','0')
        self.end_headers()


    def __getattr__(self, name):
        if name.startswith("do_"):
            return self.method_not_allowed
        raise AttributeError(name)

def run():
    print('Avvio del server...')
    server_address = ('', 8080)
    httpd = HTTPServer(server_address, testHTTPServer_RequestHandler)
    print('Server in esecuzione...')
    httpd.serve_forever()

run()