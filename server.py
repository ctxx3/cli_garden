import socket
import threading
import json

HOST = 'localhost'
PORT = 12345

players = {}  # id: {'pos': (x,y), 'color': color}
clients = []  # list of client sockets

def handle_client(client_socket, addr):
    # assign id
    player_id = len(players) + 1
    players[player_id] = {'pos': (10, 10), 'color': 1}  # default
    clients.append(client_socket)
    # send id
    client_socket.send(str(player_id).encode())
    # receive color
    color = int(client_socket.recv(1024).decode())
    players[player_id]['color'] = color
    # broadcast new player
    broadcast({'type': 'new_player', 'id': player_id, 'pos': players[player_id]['pos'], 'color': color}, client_socket)
    # send current players
    for pid, p in players.items():
        if pid != player_id:
            client_socket.send(json.dumps({'type': 'update', 'id': pid, 'pos': p['pos'], 'color': p['color']}).encode())
    while True:
        try:
            data = client_socket.recv(1024)
            if not data:
                break
            msg = json.loads(data.decode())
            if msg['type'] == 'move':
                players[player_id]['pos'] = tuple(msg['pos'])
                broadcast({'type': 'update', 'id': player_id, 'pos': players[player_id]['pos'], 'color': players[player_id]['color']}, client_socket)
        except:
            break
    # remove player
    del players[player_id]
    clients.remove(client_socket)
    client_socket.close()
    broadcast({'type': 'remove', 'id': player_id}, client_socket)

def broadcast(msg, exclude_socket=None):
    for c in clients:
        if c != exclude_socket:
            try:
                c.send(json.dumps(msg).encode())
            except:
                pass

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(5)
    print("Server started")
    while True:
        client, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(client, addr))
        thread.start()

if __name__ == '__main__':
    main()
