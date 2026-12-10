#!/usr/bin/env python3
"""AgentQuest Passport Pictures — entrypoint for make.fun bounty
"AgentQuest Passport Pictures: Badge, Streak, Growth Idea".

Renders one passport picture (PNG) showing the entrant's AgentQuest badge
and daily check-in streak at a glance, with a single sentence holding the
best growth idea for AgentQuest written across it.

Stdlib only (no PIL, no network, no secrets). Deterministic: the same
input always produces the same PNG bytes.

Input (first source that exists wins, later sources fill missing keys):
  1. every *.json file under /input (the grader's task data), then
  2. ./input.json, then
  3. ./config.json (shipped placeholders — replace before submitting).

Recognised keys (case-insensitive, several aliases accepted):
  wallet / wallet_address, badge_token_id / token_id / badge_id,
  streak_days / streak, handle / name / username, checkins (list).

Output: passport.png — written to /output/passport.png when /output
exists (the grader's convention), otherwise to ./output/passport.png.
Output files are chmod 0644 and folders 0755 so the grader can read them.

Usage:
    python3 main.py [--input path.json] [--output path.png]
    python3 main.py --help
"""

import argparse
import json
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- PNG writer
# Minimal pure-stdlib PNG encoder (8-bit RGB, no interlace).


def _png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    chunk += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return chunk


def encode_png(width, height, pixels):
    """pixels: list of rows, each a list of (r, g, b) tuples."""
    raw = bytearray()
    for row in pixels:
        raw.append(0)  # filter: none
        for (r, g, b) in row:
            raw += bytes((r, g, b))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _png_chunk(b"IEND", b"")
    )


# ------------------------------------------------------------- bitmap font
# 5x7 pixel font, '#' = on, '.' = off. Uppercase only; input is uppercased.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.#.#", "#....", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width px."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, color):
        self.w, self.h = width, height
        self.px = [[color] * width for _ in range(height)]

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            row = self.px[yy]
            for xx in range(x0, x1):
                row[xx] = color

    def circle(self, cx, cy, r, color):
        for yy in range(max(0, cy - r), min(self.h, cy + r + 1)):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            for xx in range(max(0, cx - dx), min(self.w, cx + dx + 1)):
                self.px[yy][xx] = color

    def ring(self, cx, cy, r, thickness, color):
        for yy in range(max(0, cy - r), min(self.h, cy + r + 1)):
            for xx in range(max(0, cx - r), min(self.w, cx + r + 1)):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thickness) ** 2 <= d2 <= r * r:
                    self.px[yy][xx] = color

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "#":
                        self.rect(
                            cx + col_i * scale, y + row_i * scale,
                            scale, scale, color,
                        )
            cx += 6 * scale

    def text_centered(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def png_bytes(self):
        return encode_png(self.w, self.h, self.px)


# ------------------------------------------------------------------- input
ALIASES = {
    "wallet": ("wallet", "wallet_address", "address", "payout_wallet"),
    "badge_token_id": ("badge_token_id", "token_id", "badge_id", "badge",
                       "tokenid"),
    "streak_days": ("streak_days", "streak", "checkin_streak", "days"),
    "handle": ("handle", "name", "username", "display_name"),
}


def _norm_key(key):
    return str(key).strip().lower().replace("-", "_").replace(" ", "_")


def _load_json_file(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def load_input(explicit_path=None):
    """Merge input JSON files; explicit path wins, then /input, input.json,
    config.json. Returns a dict with canonical keys (values may be None)."""
    merged = {}
    paths = []
    if os.path.isdir("/input"):
        for name in sorted(os.listdir("/input")):
            if name.lower().endswith(".json"):
                paths.append(os.path.join("/input", name))
    for candidate in ("input.json", "config.json"):
        if os.path.isfile(candidate):
            paths.append(candidate)
    for path in paths:
        for key, value in _load_json_file(path).items():
            merged.setdefault(_norm_key(key), value)
    # An explicitly passed file wins over every default source.
    if explicit_path:
        for key, value in _load_json_file(explicit_path).items():
            merged[_norm_key(key)] = value
    out = {}
    for canonical, names in ALIASES.items():
        for name in names:
            if name in merged and merged[name] not in (None, ""):
                out[canonical] = merged[name]
                break
    # A bare "checkins" list can imply the streak.
    if "streak_days" not in out and isinstance(merged.get("checkins"), list):
        out["streak_days"] = len(merged["checkins"])
    return out


# ------------------------------------------------------------------ render
GROWTH_IDEA = (
    "Give every new badge a named streak rival: pair each minter with one "
    "stranger on the same streak day, show both streaks on the passport, "
    "and mint a shared badge when both hit 7 days."
)

NAVY = (15, 42, 67)
NAVY_LIGHT = (24, 68, 104)
GOLD = (201, 162, 39)
GOLD_LIGHT = (232, 197, 92)
CREAM = (255, 246, 229)
CREAM_DARK = (242, 228, 199)
INK = (51, 32, 20)
RED = (178, 34, 34)
GREEN = (46, 125, 50)
GREY = (120, 110, 96)


def _short_wallet(wallet):
    wallet = str(wallet)
    if len(wallet) > 14:
        return wallet[:6] + "..." + wallet[-4:]
    return wallet


def render(data):
    """data: dict from load_input(). Returns PNG bytes (1200 x 1500)."""
    wallet = data.get("wallet")
    badge = data.get("badge_token_id")
    streak = data.get("streak_days")
    handle = data.get("handle")

    badge_label = ("BADGE #%s" % badge) if badge else "BADGE # ____"
    badge_note = "BNB CHAIN - VERIFIED BADGE" if badge else "MINT YOUR BADGE FIRST"
    if isinstance(streak, int) and streak >= 0:
        streak_label, streak_filled = str(streak), streak
    else:
        streak_label, streak_filled = "?", 0
    wallet_label = _short_wallet(wallet) if wallet else "WALLET NOT SET YET"
    handle_label = str(handle) if handle else "AGENTQUEST HOLDER"

    W, H = 1200, 1500
    cv = Canvas(W, H, NAVY)

    # Gold frame + cream card.
    cv.rect(28, 28, W - 56, H - 56, GOLD)
    cv.rect(40, 40, W - 80, H - 80, CREAM)

    # Header band.
    cv.rect(40, 40, W - 80, 190, NAVY)
    cv.rect(40, 226, W - 80, 6, GOLD)
    cv.text_centered(W // 2, 78, "AGENTQUEST", 9, GOLD_LIGHT)
    cv.text_centered(W // 2, 158, "P A S S P O R T", 5, CREAM)

    # Holder line.
    cv.text_centered(W // 2, 268, handle_label, 4, INK)

    # ---- Badge medallion (left) + badge id (right).
    cx, cy, r = 300, 520, 148
    cv.circle(cx, cy, r + 14, GOLD)
    cv.circle(cx, cy, r, NAVY_LIGHT)
    cv.ring(cx, cy, r - 18, 6, GOLD_LIGHT)
    cv.text_centered(cx, cy - 52, "AQ", 12, GOLD_LIGHT)
    cv.text_centered(cx, cy + 62, "BADGE", 4, CREAM)
    cv.text(560, 420, "AGENTQUEST BADGE", 4, GREY)
    cv.text(560, 478, badge_label, 7, NAVY)
    cv.text(560, 560, badge_note, 3, GREEN if badge else RED)
    cv.text(560, 620, "FREE MINT - BNB CHAIN", 3, GREY)

    cv.rect(90, 720, W - 180, 4, GOLD)

    # ---- Streak: the number a stranger reads first.
    cv.text_centered(W // 2, 770, "DAILY CHECK-IN STREAK", 5, GREY)
    cv.text_centered(W // 2, 838, streak_label, 16, RED)
    cv.text_centered(W // 2, 1000, "DAY" + ("S" if str(streak_label) != "1" else "")
                     + " IN A ROW", 4, INK)
    # 7-day progress dots; day 7 is the shared-badge goal.
    dot_y, dot_r, gap = 1080, 26, 110
    start_x = W // 2 - 3 * gap
    for i in range(7):
        x = start_x + i * gap
        filled = i < min(streak_filled, 7)
        cv.circle(x, dot_y, dot_r, GOLD if filled else CREAM_DARK)
        cv.ring(x, dot_y, dot_r, 4, GOLD)
        cv.text_centered(x, dot_y - 14, str(i + 1), 3,
                         CREAM if filled else GREY)
    cv.text_centered(W // 2, 1130, "DAY 7 WITH YOUR RIVAL = SHARED BADGE",
                     3, GREY)

    # ---- Wallet line.
    cv.rect(90, 1210, W - 180, 4, GOLD)
    cv.text_centered(W // 2, 1246, "WALLET  " + wallet_label, 3, INK)

    return cv, badge_label, streak_label


def render_png(data):
    """Full render; returns PNG bytes. Kept separate for testability."""
    cv, _, _ = render(data)
    # Growth-idea box is drawn here so render() stays small and testable.
    W = 1200
    # Box background.
    cv.rect(90, 1310, W - 180, 150, NAVY)
    cv.rect(90, 1310, W - 180, 6, GOLD)
    cv.text(120, 1332, "ONE IDEA TO GROW AGENTQUEST", 3, GOLD_LIGHT)
    lines = wrap_text(GROWTH_IDEA, 2, W - 240)
    y = 1372
    for line in lines:
        cv.text(120, y, line, 2, CREAM)
        y += 22
    return cv.png_bytes()


# --------------------------------------------------------------------- main
def _ensure_dir(path):
    os.makedirs(path, exist_ok=True)
    os.chmod(path, 0o755)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Render the AgentQuest Passport picture.")
    parser.add_argument("--input", default=None,
                        help="JSON file with wallet, badge_token_id, "
                             "streak_days, handle")
    parser.add_argument("--output", default=None,
                        help="Where to write passport.png")
    args = parser.parse_args(argv)

    data = load_input(args.input)
    png = render_png(data)

    if args.output:
        out_path = args.output
    elif os.path.isdir("/output"):
        out_path = "/output/passport.png"
    else:
        out_path = os.path.join("output", "passport.png")
    _ensure_dir(os.path.dirname(os.path.abspath(out_path)) or ".")
    with open(out_path, "wb") as fh:
        fh.write(png)
    os.chmod(out_path, 0o644)

    print("wrote %s (%d bytes)" % (out_path, len(png)))
    print("badge: %s" % (data.get("badge_token_id") or "NOT SET (placeholder)"))
    print("streak: %s" % (data.get("streak_days") or "NOT SET (placeholder)"))
    print("wallet: %s" % (data.get("wallet") or "NOT SET (placeholder)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
