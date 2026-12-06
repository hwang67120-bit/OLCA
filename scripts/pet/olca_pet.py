#!/usr/bin/env python3
"""OLCA 바탕화면 펫.

화면 위에 작은 캐릭터를 띄우고, OLCA 서버가 지금 코딩 과제의 어느 단계에 있는지 말풍선으로 보여 준다.
누가 실행을 시작했는지와 무관하게(예: Codex가 API로 시작한 실행) 서버의 진행 기록을 읽어 표시한다.

표준 라이브러리만 쓴다. 사용법: python olca_pet.py [--url http://localhost:8080]
끌어서 옮기기, 두 번 눌러 앱 창 열기(과제 실행·결과 보기), 오른쪽 버튼으로 메뉴.
"""
import argparse
import json
import queue
import sys
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
import urllib.error
import urllib.request
from pathlib import Path

from olca_window import AppWindow

SPRITES = Path(__file__).with_name("sprites.png")
CELL_W, CELL_H = 96, 100
# build-sprites.py의 ROWS와 같은 순서: (이름, 프레임 수)
ROWS = [("laptop", 8), ("run_a", 8), ("run_b", 8), ("wave", 4), ("cheer", 8), ("think", 8), ("talk", 6), ("idle", 8)]

PHASE_ROW = {
    "RUN_STARTED": "wave", "SEARCHING_EVIDENCE": "think", "ASKING_MODEL": "think", "ANSWER_RECEIVED": "talk",
    "JUDGE_IMAGE": "laptop", "JUDGE_PREPARE": "laptop", "JUDGE_RUN": "laptop", "JUDGE_COMPARE": "laptop",
    "ATTEMPT_RESULT": "talk", "FEEDBACK_SENT": "run_a",
}
PHASE_LABEL = {
    "RUN_STARTED": "시작", "SEARCHING_EVIDENCE": "근거 찾기", "ASKING_MODEL": "답안 요청", "ANSWER_RECEIVED": "본문 확인",
    "JUDGE_IMAGE": "환경 준비", "JUDGE_PREPARE": "입력 준비", "JUDGE_RUN": "컴파일·실행",
    "JUDGE_COMPARE": "기대값 비교", "ATTEMPT_RESULT": "판정", "FEEDBACK_SENT": "실패 내용 전달",
    "RUN_FINISHED": "종료",
}

KEY_COLOR = "#00ff01"  # 창에서 투명하게 뚫리는 색 (Windows)
WINDOW_W, WINDOW_H = 330, 300
BUBBLE_LEFT, BUBBLE_RIGHT = 8, WINDOW_W - 8
BUBBLE_BOTTOM = WINDOW_H - CELL_H - 30
PET_X = WINDOW_W - CELL_W - 26
PET_Y = WINDOW_H - CELL_H - 12
FRAME_MS = 140
POLL_SECONDS = 0.7
MAX_MESSAGE = 150


class Pet:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.events = queue.Queue()
        self.row = "idle"
        self.frame = 0
        self.bubble_visible = True
        self.title = "대기 중이에요."
        self.detail = "펫을 두 번 누르면 창이 열려요."
        self.tone = "idle"

        self.root = tk.Tk()
        self.root.title("OLCA 펫")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=KEY_COLOR)
        try:
            self.root.attributes("-transparentcolor", KEY_COLOR)
        except tk.TclError:
            pass  # Windows가 아니면 배경이 단색으로 보인다.

        screen_w, screen_h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.root.geometry("%dx%d+%d+%d" % (WINDOW_W, WINDOW_H, screen_w - WINDOW_W - 40, screen_h - WINDOW_H - 80))

        self.canvas = tk.Canvas(self.root, width=WINDOW_W, height=WINDOW_H, bg=KEY_COLOR, highlightthickness=0)
        self.canvas.pack()

        family = "Malgun Gothic" if sys.platform.startswith("win") else "TkDefaultFont"
        self.title_font = tkfont.Font(family=family, size=10, weight="bold")
        self.detail_font = tkfont.Font(family=family, size=9)

        self.frames = self.load_frames()
        self.canvas.create_oval(PET_X + 30, PET_Y + CELL_H - 2, PET_X + CELL_W - 30, PET_Y + CELL_H + 6,
                                fill="#15161a", outline="")
        self.pet_item = self.canvas.create_image(PET_X, PET_Y, anchor="nw", image=self.frames["idle"][0])

        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag)
        mono = "Consolas" if sys.platform.startswith("win") else "TkFixedFont"
        self.window = AppWindow(self.root, self.base_url, lambda call: self.events.put(("call", call)),
                                ((family, 10), (mono, 10)))
        self.window.top.withdraw()
        self.canvas.bind("<Double-Button-1>", lambda event: self.window.show())
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="창 열기", command=self.window.show)
        self.menu.add_command(label="말풍선 숨기기/보이기", command=self.toggle_bubble)
        self.menu.add_separator()
        self.menu.add_command(label="종료", command=self.root.destroy)
        self.canvas.bind("<Button-3>", lambda event: self.menu.tk_popup(event.x_root, event.y_root))

        self.draw_bubble()
        threading.Thread(target=self.poll_forever, daemon=True).start()
        self.root.after(FRAME_MS, self.animate)
        self.root.after(100, self.drain_events)

    def load_frames(self):
        sheet = tk.PhotoImage(file=str(SPRITES))
        frames = {}
        for row_index, (name, count) in enumerate(ROWS):
            frames[name] = []
            for column in range(count):
                frame = tk.PhotoImage()
                x, y = column * CELL_W, row_index * CELL_H
                frame.tk.call(frame, "copy", sheet, "-from", x, y, x + CELL_W, y + CELL_H)
                frames[name].append(frame)
        return frames

    # ----- 서버 읽기 (별도 스레드) -----

    def poll_forever(self):
        since = 0
        connected = None
        while True:
            try:
                url = "%s/api/coding/progress?since=%d" % (self.base_url, since)
                with urllib.request.urlopen(url, timeout=3) as response:
                    snapshot = json.loads(response.read().decode("utf-8"))
                if connected is not True:
                    connected = True
                    self.events.put(("connected", None))
                for event in snapshot.get("events", []):
                    self.events.put(("event", event))
                since = snapshot.get("latestSeq", since)
            except (urllib.error.URLError, OSError, ValueError):
                if connected is not False:
                    connected = False
                    since = 0  # 서버가 다시 뜨면 기록 번호가 처음부터 시작한다.
                    self.events.put(("disconnected", None))
            time.sleep(POLL_SECONDS)

    # ----- 화면 갱신 (메인 스레드) -----

    def drain_events(self):
        changed = False
        try:
            while True:
                kind, event = self.events.get_nowait()
                if kind == "call":
                    event()
                    continue
                if kind == "event":
                    self.apply(event)
                    self.window.on_event(event)
                elif kind == "disconnected":
                    self.window.on_disconnected()
                    self.show("idle", "wait", "서버에 연결할 수 없어요.", self.base_url + " 이 떠 있는지 확인해 주세요.")
                else:
                    self.window.on_connected()
                    if self.tone == "wait":
                        self.show("idle", "idle", "대기 중이에요.", "펫을 두 번 누르면 창이 열려요.")
                changed = True
        except queue.Empty:
            pass
        if changed:
            self.draw_bubble()
        self.root.after(100, self.drain_events)

    def apply(self, event):
        phase = event.get("phase", "")
        message = event.get("message", "")
        attempt = event.get("attempt", 0)
        parts = [event.get("taskId", "")]
        if phase == "RUN_FINISHED":
            parts.append("시도 %d회" % attempt)
            if "PASS_" in message:
                row, tone = "cheer", "ok"
            elif "ENV_UNVERIFIABLE" in message:
                row, tone = "wave", "wait"
            else:
                row, tone = "run_b", "bad"
        else:
            if attempt > 0:
                parts.append("%d차 시도" % attempt)
            parts.append(PHASE_LABEL.get(phase, phase))
            row, tone = PHASE_ROW.get(phase, "idle"), "run"
        if len(message) > MAX_MESSAGE:
            message = message[:MAX_MESSAGE] + "…"
        self.show(row, tone, message, " · ".join(part for part in parts if part))

    def show(self, row, tone, title, detail):
        if row != self.row:
            self.frame = 0
        self.row, self.tone, self.title, self.detail = row, tone, title, detail

    def draw_bubble(self):
        self.canvas.delete("bubble")
        if not self.bubble_visible:
            return
        text_width = BUBBLE_RIGHT - BUBBLE_LEFT - 28
        accent = {"ok": "#1f9d68", "bad": "#d1435b", "wait": "#b7791f", "run": "#4f7cf7"}.get(self.tone, "#6b7285")

        title = self.canvas.create_text(0, 0, text=self.title, font=self.title_font, fill="#1f2430",
                                        width=text_width, anchor="nw", tags="bubble")
        detail = self.canvas.create_text(0, 0, text=self.detail, font=self.detail_font, fill="#6b7285",
                                         width=text_width, anchor="nw", tags="bubble")
        title_box, detail_box = self.canvas.bbox(title), self.canvas.bbox(detail)
        title_h, detail_h = title_box[3] - title_box[1], detail_box[3] - detail_box[1]
        height = min(title_h + detail_h + 26, BUBBLE_BOTTOM - 4)
        top = BUBBLE_BOTTOM - height

        tail_x = PET_X + CELL_W // 2
        outline = self.rounded(BUBBLE_LEFT, top, BUBBLE_RIGHT, BUBBLE_BOTTOM, 12)
        shape = self.canvas.create_polygon(outline, smooth=True, fill="#ffffff", outline="#2b2f3a", width=2,
                                           tags="bubble")
        tail = self.canvas.create_polygon(tail_x - 9, BUBBLE_BOTTOM - 2, tail_x + 9, BUBBLE_BOTTOM - 2,
                                          tail_x + 2, BUBBLE_BOTTOM + 13, fill="#ffffff", outline="#2b2f3a",
                                          width=2, tags="bubble")
        cover = self.canvas.create_line(tail_x - 7, BUBBLE_BOTTOM - 1, tail_x + 7, BUBBLE_BOTTOM - 1,
                                        fill="#ffffff", width=3, tags="bubble")
        bar = self.canvas.create_line(BUBBLE_LEFT + 11, top + 12, BUBBLE_LEFT + 11, BUBBLE_BOTTOM - 12,
                                      fill=accent, width=4, capstyle="round", tags="bubble")
        self.canvas.coords(title, BUBBLE_LEFT + 21, top + 11)
        self.canvas.coords(detail, BUBBLE_LEFT + 21, top + 15 + title_h)
        for item in (shape, tail, cover, bar, title, detail):
            self.canvas.tag_raise(item)
        self.canvas.tag_raise(self.pet_item)

    @staticmethod
    def rounded(x1, y1, x2, y2, r):
        # smooth=True 다각형에서 같은 점을 두 번 주면 그 구간이 직선이 되고, 모서리 점만 곡선이 된다.
        return [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
                x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
                x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
                x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]

    def animate(self):
        frames = self.frames[self.row]
        self.frame = (self.frame + 1) % len(frames)
        self.canvas.itemconfigure(self.pet_item, image=frames[self.frame])
        self.root.after(FRAME_MS, self.animate)

    def toggle_bubble(self):
        self.bubble_visible = not self.bubble_visible
        self.draw_bubble()

    def start_drag(self, event):
        self.drag_offset = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def drag(self, event):
        self.root.geometry("+%d+%d" % (event.x_root - self.drag_offset[0], event.y_root - self.drag_offset[1]))

    def run(self):
        self.root.mainloop()


def main():
    parser = argparse.ArgumentParser(description="OLCA 바탕화면 펫")
    parser.add_argument("--url", default="http://localhost:8080", help="OLCA 서버 주소")
    Pet(parser.parse_args().url).run()


if __name__ == "__main__":
    main()
