import socket
import curses
import json
import threading
import time

HOST = 'localhost'
PORT = 12345

player_id = None
players = {}
stdscr = None

def receive_updates(client_socket):
    global players
    while True:
        try:
            data = client_socket.recv(1024)
            if not data:
                break
            msg = json.loads(data.decode())
            if msg['type'] == 'new_player':
                if msg['id'] != player_id:
                    players[msg['id']] = {'pos': msg['pos'], 'color': msg['color']}
            elif msg['type'] == 'update':
                if msg['id'] != player_id:
                    players[msg['id']] = {'pos': msg['pos'], 'color': msg['color']}
            elif msg['type'] == 'remove':
                if msg['id'] in players:
                    del players[msg['id']]
        except:
            break

def draw_screen():
    global stdscr, players, player_id
    stdscr.clear()
    height, width = stdscr.getmaxyx()
    
    # Draw borders
    for i in range(width):
        stdscr.addstr(0, i, '-')
        stdscr.addstr(height-1, i, '-')
    for i in range(1, height-1):
        stdscr.addstr(i, 0, '|')
        stdscr.addstr(i, width-1, '|')
    stdscr.addstr(0, 0, '+')
    stdscr.addstr(0, width-1, '+')
    stdscr.addstr(height-1, 0, '+')
    stdscr.addstr(height-1, width-1, '+')
    
    # Draw players inside borders
    for pid, p in players.items():
        x, y = p['pos']
        if 1 <= x < width-1 and 1 <= y < height-1:
            color = p['color']
            curses.init_pair(color, color, curses.COLOR_BLACK)
            stdscr.attron(curses.color_pair(color))
            stdscr.addstr(y, x, '█')
            stdscr.attroff(curses.color_pair(color))
    
    # Show player count
    stdscr.addstr(0, 2, f"Players: {len(players)}")
    
    stdscr.refresh()

def main(stdscr_):
    global stdscr, player_id, players
    stdscr = stdscr_
    curses.curs_set(0)
    curses.start_color()
    # define colors
    curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_BLUE, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(5, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
    curses.init_pair(6, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(7, curses.COLOR_WHITE, curses.COLOR_BLACK)

    # menu
    stdscr.addstr(0, 0, "Choose: 1. Host 2. Join")
    stdscr.refresh()
    choice = stdscr.getch()
    if choice == ord('1'):
        # start server
        import subprocess
        subprocess.Popen([r'D:/projects/cli_garden/.venv/Scripts/python.exe', 'server.py'])
        time.sleep(2)  # wait for server to start

    # pick color
    stdscr.clear()
    stdscr.addstr(0, 0, "Pick color: 1.Red 2.Green 3.Blue 4.Yellow 5.Magenta 6.Cyan 7.White")
    stdscr.refresh()
    color_choice = stdscr.getch() - ord('0')
    if color_choice < 1 or color_choice > 7:
        color_choice = 1

    # connect
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((HOST, PORT))

    # receive id
    player_id = int(client_socket.recv(1024).decode())

    # send color
    client_socket.send(str(color_choice).encode())

    players[player_id] = {'pos': (10, 10), 'color': color_choice}

    # start receive thread
    recv_thread = threading.Thread(target=receive_updates, args=(client_socket,))
    recv_thread.daemon = True
    recv_thread.start()

    # game loop
    pos = [10, 10]
    old_pos = pos[:]
    stdscr.timeout(50)  # 50ms timeout for smoother movement
    while True:
        key = stdscr.getch()
        moved = False
        if key != -1:
            if key == curses.KEY_UP:
                pos[1] -= 1
                moved = True
            elif key == curses.KEY_DOWN:
                pos[1] += 1
                moved = True
            elif key == curses.KEY_LEFT:
                pos[0] -= 1
                moved = True
            elif key == curses.KEY_RIGHT:
                pos[0] += 1
                moved = True
            elif key == ord('q'):
                break
        if moved or pos != old_pos:
            # send move
            client_socket.send(json.dumps({'type': 'move', 'pos': pos}).encode())
            old_pos = pos[:]
        players[player_id]['pos'] = tuple(pos)
        draw_screen()

    client_socket.close()

if __name__ == '__main__':
    curses.wrapper(main)
