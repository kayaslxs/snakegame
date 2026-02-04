import curses
import random
import os
import time

# --- YÜKSEK SKOR SİSTEMİ ---
def get_high_score():
    if not os.path.exists("highscore.txt"):
        return 0
    with open("highscore.txt", "r") as f:
        try: return int(f.read())
        except: return 0

def save_high_score(score):
    if score > get_high_score():
        with open("highscore.txt", "w") as f:
            f.write(str(score))

# --- GİRİŞ FONKSİYONLARI ---
def get_input_value(stdscr, prompt):
    curses.echo()
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    stdscr.addstr(h//2, (w - len(prompt))//2 - 5, prompt)
    stdscr.refresh()
    val_str = ""
    while True:
        ch = stdscr.getch()
        if ch in [10, 13]: break
        if ch in [8, 127, curses.KEY_BACKSPACE]: val_str = val_str[:-1]
        elif ord('0') <= ch <= ord('9'): val_str += chr(ch)
        stdscr.clear()
        stdscr.addstr(h//2, (w - len(prompt))//2 - 5, prompt + val_str)
        stdscr.refresh()
    curses.noecho()
    return int(val_str) if val_str else 20

def get_menu_selection(stdscr, title, options):
    selection = None
    while selection is None:
        stdscr.clear()
        h, w = stdscr.getmaxyx()
        stdscr.addstr(h//2 - 5, (w - len(title))//2, title, curses.A_BOLD)
        for idx, opt in enumerate(options):
            stdscr.addstr(h//2 - 2 + idx, (w - len(opt))//2, opt)
        stdscr.refresh()
        key = stdscr.getch()
        for idx in range(len(options)):
            if key == ord(str(idx + 1)): selection = options[idx]
    return selection

# --- ANA OYUN DÖNGÜSÜ ---
def game_loop(stdscr):
    # Renk Paleti
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)  # Yılan
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)    # Normal Elma
    curses.init_pair(3, curses.COLOR_CYAN, curses.COLOR_BLACK)   # Skor/Bilgi
    curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK) # Kafa / Altın Elma
    curses.init_pair(5, curses.COLOR_BLUE, curses.COLOR_BLACK)   # Hız Elması
    
    curses.curs_set(0)
    stdscr.nodelay(1)
    curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)

    high_score = get_high_score()

    # Menüler
    mode_choice = get_menu_selection(stdscr, "1. MOD SECIN", ["1 - Normal", "2 - Sınırsız"])
    mode = 'NORMAL' if '1' in mode_choice else 'SINIRSIZ'

    size_choice = get_menu_selection(stdscr, "2. BOYUT SECIN", ["1 - 16x16", "2 - 32x32", "3 - 64x64", "4 - Özel"])
    max_h, max_w = stdscr.getmaxyx()
    if "16x16" in size_choice: sh, sw = 16, 16
    elif "32x32" in size_choice: sh, sw = 32, 32
    elif "64x64" in size_choice: sh, sw = 64, 64
    else:
        sh = get_input_value(stdscr, "Yukseklik: ")
        sw = get_input_value(stdscr, "Genislik: ")

    get_menu_selection(stdscr, "3. KONTROL YONTEMI", ["1 - Varsayılan (WASD/OK/NUM/P:DURAKLAT)"])

    # Pencere Ayarı
    sh, sw = min(sh, max_h-2), min(sw, max_w-2)
    start_y, start_x = (max_h - sh)//2, (max_w - sw)//2
    win = curses.newwin(sh, sw, start_y, start_x)
    win.keypad(1)

    # Oyun Başlangıç Durumu
    snake = [[sh//2, sw//4], [sh//2, sw//4-1], [sh//2, sw//4-2]]
    food = [sh//2, sw//2]
    food_type = "NORMAL"
    current_key = curses.KEY_RIGHT
    score = 0
    paused = False
    speed_boost_until = 0

    while True:
        if not paused:
            # Dinamik Hız Dengesi
            is_boosted = speed_boost_until > time.time()
            base_speed = 150 if is_boosted else 100
            # Dikeyde %70 gecikme ekleyerek yatay hıza eşitleme
            if current_key in [curses.KEY_UP, curses.KEY_DOWN]:
                win.timeout(int(base_speed * 1.7))
            else:
                win.timeout(base_speed)

        event = win.getch()

        # Duraklatma Mantığı
        if event in [ord('p'), ord('P')]:
            paused = not paused
            if paused:
                stdscr.addstr(start_y + sh//2, start_x + (sw//2)-7, " DURAKLATILDI ", curses.A_REVERSE)
                stdscr.refresh()
            continue

        if paused:
            time.sleep(0.1)
            continue

        # Kontrol Atamaları (Numlock 8-4-6-2 dahil)
        if event in [ord('w'), ord('W'), ord('8')]: event = curses.KEY_UP
        elif event in [ord('s'), ord('S'), ord('2')]: event = curses.KEY_DOWN
        elif event in [ord('a'), ord('A'), ord('4')]: event = curses.KEY_LEFT
        elif event in [ord('d'), ord('D'), ord('6')]: event = curses.KEY_RIGHT
        elif event in [ord('q'), ord('Q')]: break

        # Yön Değişimi
        if event != -1:
            if (event == curses.KEY_UP and current_key != curses.KEY_DOWN) or \
               (event == curses.KEY_DOWN and current_key != curses.KEY_UP) or \
               (event == curses.KEY_LEFT and current_key != curses.KEY_RIGHT) or \
               (event == curses.KEY_RIGHT and current_key != curses.KEY_LEFT):
                current_key = event

        # Hareket Hesaplama
        new_head = [snake[0][0], snake[0][1]]
        if current_key == curses.KEY_UP:    new_head[0] -= 1
        elif current_key == curses.KEY_DOWN:  new_head[0] += 1
        elif current_key == curses.KEY_LEFT:  new_head[1] -= 1
        elif current_key == curses.KEY_RIGHT: new_head[1] += 1

        # Sınır ve Çarpışma Kontrolü
        if mode == 'SINIRSIZ':
            if new_head[0] >= sh - 1: new_head[0] = 1
            elif new_head[0] <= 0:      new_head[0] = sh - 2
            if new_head[1] >= sw - 1: new_head[1] = 1
            elif new_head[1] <= 0:      new_head[1] = sw - 2
        else:
            if new_head[0] <= 0 or new_head[0] >= sh - 1 or \
               new_head[1] <= 0 or new_head[1] >= sw - 1: break

        if new_head in snake: break
        snake.insert(0, new_head)

        # Yemek Yeme ve Bonuslar
        if snake[0] == food:
            curses.beep()
            if food_type == "GOLD": score += 5
            elif food_type == "SPEED": 
                score += 2
                speed_boost_until = time.time() + 10
            else: score += 1
            
            food = None
            while food is None:
                nf = [random.randint(1, sh-2), random.randint(1, sw-2)]
                food = nf if nf not in snake else None
                # Artırılmış Olasılıklar
                r = random.random()
                if r < 0.20: food_type = "GOLD"     # %20 Altın
                elif r < 0.35: food_type = "SPEED"  # %15 Hız
                else: food_type = "NORMAL"          # %65 Normal
        else:
            tail = snake.pop()
            win.addch(tail[0], tail[1], ' ')

        # --- GÖRSEL ÇİZİM ---
        win.border(0)
        # Elma Çizimi (Efektli)
        f_char = "G" if food_type == "GOLD" else "S" if food_type == "SPEED" else "O"
        f_pair = 4 if food_type == "GOLD" else 5 if food_type == "SPEED" else 2
        win.addch(food[0], food[1], f_char, curses.color_pair(f_pair) | curses.A_BOLD | curses.A_BLINK)
        
        # Yılan Çizimi
        for part in snake[1:]:
            win.addch(part[0], part[1], "#", curses.color_pair(1))
        win.addch(snake[0][0], snake[0][1], "@", curses.color_pair(4) | curses.A_BOLD)
        
        # Üst Bilgi Paneli
        time_left = int(speed_boost_until - time.time())
        boost_msg = f" | HIZ: {time_left}s" if time_left > 0 else ""
        status = f" SKOR: {score}{boost_msg} | REKOR: {max(score, high_score)} "
        stdscr.addstr(start_y - 1, start_x, status, curses.color_pair(3))
        win.refresh()

    # Oyun Sonu Ekranı
    save_high_score(score)
    stdscr.clear()
    msg = f"OYUN BITTI! SKORUN: {score}"
    if score > high_score: msg += " - YENI REKOR!"
    stdscr.addstr(max_h//2, (max_w - len(msg))//2, msg, curses.A_REVERSE)
    stdscr.refresh()
    time.sleep(2)

if __name__ == "__main__":
    curses.wrapper(game_loop)