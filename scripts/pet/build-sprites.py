#!/usr/bin/env python3
"""원본 스프라이트 시트를 바탕화면 펫용 PNG로 다시 묶는다. (Pillow 필요, 그림을 바꿀 때만 실행)

원본은 가로 8칸이고 줄마다 높이가 다르다. 펫 프로그램은 표준 라이브러리만 쓰므로,
여기서 모든 프레임을 같은 크기 칸에 아래쪽 가운데 정렬로 넣고 투명도를 0/255로 정리해 둔다.

사용법: build-sprites.py [원본.webp] [출력.png]
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "src/main/resources/static/pet/sprites.webp"
OUTPUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name("sprites.png")

COLUMNS = 8
# (이름, 원본 y, 원본 높이, 프레임 수). 순서가 olca_pet.py의 ROWS와 같아야 한다.
ROWS = [
    ("laptop", 35, 128, 8), ("run_a", 170, 160, 8), ("run_b", 337, 159, 8), ("wave", 504, 159, 4),
    ("cheer", 673, 157, 8), ("think", 837, 159, 8), ("talk", 1004, 159, 6), ("idle", 1337, 159, 8),
]
CELL_W, CELL_H = 96, 100
SCALE = 0.6


def main():
    sheet = Image.open(SOURCE).convert("RGBA")
    source_cell = sheet.width / COLUMNS
    packed = Image.new("RGBA", (CELL_W * COLUMNS, CELL_H * len(ROWS)), (0, 0, 0, 0))
    for row_index, (_, top, height, count) in enumerate(ROWS):
        for column in range(count):
            left = round(column * source_cell)
            frame = sheet.crop((left, top, round(left + source_cell), top + height))
            frame = frame.resize((round(frame.width * SCALE), round(frame.height * SCALE)), Image.LANCZOS)
            alpha = frame.getchannel("A").point(lambda value: 255 if value >= 128 else 0)
            frame.putalpha(alpha)
            x = column * CELL_W + (CELL_W - frame.width) // 2
            y = row_index * CELL_H + (CELL_H - frame.height)
            packed.paste(frame, (x, y), frame)
    packed.save(OUTPUT)
    print(OUTPUT, packed.size)


if __name__ == "__main__":
    main()
