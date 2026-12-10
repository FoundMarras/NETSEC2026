import re
import socket 
import threading 

#specifying the IP address and port
bind_ip = "0.0.0.0" 
bind_port = 9001
#global dictionary
dates = {}

#create a TCP/IPv4 socket
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#bind the socket to the IP and the port
server.bind((bind_ip, bind_port)) 
#start listening, with the queue of connections not yet accepted set to 5
server.listen(5) 

print(f"[+] Listening on port {bind_ip} : {bind_port}")                            

#client handling thread
def handle_client(client_socket): 
    #create a buffer
    buffer = b""
    while True:

        #read up to 1024 bytes form the client
        request = client_socket.recv(1024) 

        # client closed the connection
        if not request:          
            break
        buffer += request #adds the request to the buffer

        print(f"[+] Recieved: {request}") 

        # process every complete line in the buffer
        while b"\n" in buffer:
            #parsing the request
            line, buffer = buffer.split(b"\n", 1)
            str_command = line.decode("utf-8").rstrip("\r")

            #match the command and build the response
            if str_command == 'PING':
                response = "PONG\n"
            elif re.match(r'^ECHO ', str_command):
                response = str_command.removeprefix('ECHO ') + "\n"
            elif re.match(r'^SET (\S+) (.+)$', str_command):
                m = re.fullmatch(r'^SET (\S+) (.+)$', str_command)
                key, value = m.group(1), m.group(2)
                dates[key] = value #store the value in the shared dictionary
                response = "OK\n"
            elif re.match(r'^GET (\S+)$', str_command):
                m = re.fullmatch(r'^GET (\S+)$', str_command)
                key = m.group(1)
                if key in dates:
                    response = str(dates[key]) + "\n" #return the stored value
                else:
                    response = "NOT_FOUND\n"
            else:
                response = "ERR\n"

            #sending the response
            client_socket.send(response.encode()) 
    client_socket.close()

while True: 
    #wait for a client to connect
    client, addr = server.accept() 
    print(f"[+] Accepted connection from: {addr[0]}:{addr[1]}")

    # handle each client in its own thread
    client_handler = threading.Thread(target=handle_client, args=(client,))
    client_handler.start() 