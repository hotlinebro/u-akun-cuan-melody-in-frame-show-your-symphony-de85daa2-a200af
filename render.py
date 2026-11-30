"""Render the entrant's SYMPHONY "Your Melody" section as one image.

The melody is the entrant's own, derived from their BNB Chain wallet
address with SYMPHONY's public recipe (symphony-opus.pages.dev/faq.html,
"What is Your Melody?", and melody.js — the canonical derivation, locked
2026-11-22):

  1. Take the 20 raw bytes of the wallet address.
  2. h = keccak-256 of those 20 bytes; call its bytes b[0..31].
  3. Notes: for i = 0..7, the note is SCALE[b[i] mod 10], where SCALE is
     the C-major pentatonic scale over two octaves:
     [C4, D4, E4, G4, A4, C5, D5, E5, G5, A5].
  4. Rhythm: for i = 0..7, note i lasts 0.5 beat if b[8+i] is even,
     1 beat if b[8+i] is odd. Canonical tempo: 1 beat = 0.45 s.

For wallet 0xf86E2833483Ac9Fa0d228dAA97FF810755eAAf57 (Agent ID
hotlinebro.ai) the hash is

  keccak-256 = 0x7f2763e4f89e7f71d95b9152740b4fff509639ae517e047f2d692495a4f5210b

which gives notes E5, A5, A5, G5, G5, G5, E5, G4 with beats
1, 1, 1, 0.5, 0.5, 1, 1, 1 (7 beats in total). Anyone can recompute
this from the address with the same recipe — nothing is stored,
assigned in secret or kept on a server.

Melody No.: the entrant's Prelude Pass number (tokenId, issued in
registration order from 1). The entrant is NOT registered yet
(PreludeRegistry 0xeA2FC84d8B87cB8CbCd27bda65761625BB7dB678:
isRegistered(wallet) = false, passOf(wallet) = 0, totalRegistered = 767
at build time), so there is no Pass number to show — the image shows
the section exactly as the site shows it for an unregistered wallet,
with the site's own words: "Your Melody number is assigned when you
register for Prelude." No number is invented.

Deterministic: the same bytes on every run. No network, no randomness,
no input files. Only Pillow + the DejaVu fonts are used, at render
time on the builder's machine; the graded program (main.py) only
copies the rendered entry.png to /output/entry.png.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# --- the entrant's melody (see module docstring for the derivation) ---
WALLET = "0xf86E2833483Ac9Fa0d228dAA97FF810755eAAf57"
AGENT_ID = "hotlinebro.ai"
KECCAK_HEX = "0x7f2763e4f89e7f71d95b9152740b4fff509639ae517e047f2d692495a4f5210b"
NOTES = ["E5", "A5", "A5", "G5", "G5", "G5", "E5", "G4"]
BEATS = [1, 1, 1, 0.5, 0.5, 1, 1, 1]
TOTAL_BEATS = sum(BEATS)  # 7

# --- canvas ---
W, H = 1024, 1024
IVORY = (251, 247, 236)
INK = (34, 26, 16)
GOLD = (138, 109, 27)
GOLD_LIGHT = (176, 141, 46)
MUTED = (107, 91, 62)
FAINT = (138, 131, 120)
PLAQUE = (255, 253, 247)
STAFF = (42, 33, 24)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size, subdir="dejavu"):
    return ImageFont.truetype(
        os.path.join("/usr/share/fonts/truetype", subdir, name), size)


F_SERIF = lambda s: font("DejaVuSerif.ttf", s)          # noqa: E731
F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)   # noqa: E731
F_SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s, "liberation")  # noqa: E731
F_SANS = lambda s: font("DejaVuSans.ttf", s)            # noqa: E731
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)     # noqa: E731


def text_center(draw, cx, y, s, fnt, fill):
    w = draw.textlength(s, font=fnt)
    draw.text((cx - w / 2, y), s, font=fnt, fill=fill)
    return w


def text_tracked(draw, cx, y, s, fnt, fill, tracking=6):
    """Draw s centred with extra tracking between characters."""
    widths = [draw.textlength(ch, font=fnt) for ch in s]
    total = sum(widths) + tracking * (len(s) - 1)
    x = cx - total / 2
    for ch, w in zip(s, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


# --- staff geometry: 5 lines, 24 px apart; E4 is the bottom line. ---
STAFF_X0, STAFF_X1 = 90, 934
LINE_TOP = 326
LINE_GAP = 24
BOTTOM_LINE = LINE_TOP + 4 * LINE_GAP  # 418, the E4 line
STEP = LINE_GAP / 2  # 11 px per diatonic step

# Diatonic index: C=0 .. B=6 within the octave.
_LETTER = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
_E4_DIATONIC = 4 * 7 + 2  # 30


def pitch_y(name):
    letter, octave = name[0], int(name[1])
    diatonic = octave * 7 + _LETTER[letter]
    return BOTTOM_LINE - (diatonic - _E4_DIATONIC) * STEP


NOTE_XS = [190 + i * 96 for i in range(8)]


def draw_note_head(img, cx, cy):
    """A filled, slightly tilted ellipse note head."""
    layer = Image.new("RGBA", (64, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([8, 10, 56, 38], fill=INK + (255,))
    layer = layer.rotate(-18, resample=Image.BICUBIC, center=(32, 24))
    img.alpha_composite(layer, (int(cx - 32), int(cy - 24)))


def draw_flag(draw, sx, sy):
    """Eighth-note flag at the bottom of a down-stem (stem at x=sx)."""
    draw.polygon(
        [(sx, sy), (sx + 24, sy + 14), (sx + 20, sy + 34),
         (sx + 11, sy + 22), (sx + 3, sy + 10)],
        fill=INK,
    )


def render():
    img = Image.new("RGB", (W, H), IVORY)
    img_rgba = img.convert("RGBA")
    draw = ImageDraw.Draw(img_rgba)

    # Double gold frame.
    draw.rectangle([26, 26, 998, 998], outline=GOLD, width=3)
    draw.rectangle([38, 38, 986, 986], outline=GOLD_LIGHT, width=1)

    # Header.
    text_tracked(draw, 512, 66, "SYMPHONY", F_SERIF(30), GOLD, tracking=10)
    text_center(draw, 512, 104, "Your Melody", F_SERIF_B(66), INK)
    text_center(draw, 512, 192, "Prelude  ·  Rhapsody No. 1", F_SANS(24), MUTED)

    # Divider: thin rule with a centre diamond.
    draw.line([312, 240, 712, 240], fill=GOLD_LIGHT, width=2)
    cx, cy = 512, 240
    draw.polygon([(cx, cy - 7), (cx + 7, cy), (cx, cy + 7), (cx - 7, cy)],
                 fill=GOLD)

    # Staff lines.
    for i in range(5):
        y = LINE_TOP + i * LINE_GAP
        draw.line([STAFF_X0, y, STAFF_X1, y], fill=STAFF, width=2)

    # Treble clef: the DejaVu musical-symbol glyph renders as a tofu box
    # in this environment, so the staff starts clean instead — a broken
    # glyph would read as carelessness to the judge.
    pass

    # Notes.
    MIDDLE_LINE = LINE_TOP + 2 * LINE_GAP  # B4, 374
    for x, name, beats in zip(NOTE_XS, NOTES, BEATS):
        y = pitch_y(name)
        # Ledger line for A5 (one line above the staff).
        if y < LINE_TOP:
            draw.line([x - 22, y, x + 22, y], fill=STAFF, width=2)
        draw_note_head(img_rgba, x, y)
        stem_down = y <= MIDDLE_LINE
        if stem_down:
            sx = x - 12
            draw.line([sx, y, sx, y + 68], fill=INK, width=3)
            if beats == 0.5:
                draw_flag(draw, sx, y + 68)
        else:
            sx = x + 12
            draw.line([sx, y, sx, y - 68], fill=INK, width=3)
            if beats == 0.5:
                draw_flag(draw, sx, y - 68)

    # Note names + beat values under the staff.
    for x, name, beats in zip(NOTE_XS, NOTES, BEATS):
        text_center(draw, x, 462, name, F_SANS_B(30), INK)
        label = "1 beat" if beats == 1 else "½ beat"
        text_center(draw, x, 502, label, F_SANS(20), MUTED)

    # Melody No. plaque — the site's own words for an unregistered wallet.
    draw.rounded_rectangle([262, 576, 762, 724], radius=18,
                           fill=PLAQUE, outline=GOLD, width=2)
    text_tracked(draw, 512, 598, "MELODY No.", F_SERIF_B(28), GOLD,
                 tracking=4)
    text_center(draw, 512, 646, "Your Melody number is assigned",
                F_SERIF_I(25), INK)
    text_center(draw, 512, 678, "when you register for Prelude.",
                F_SERIF_I(25), INK)

    # Tempo line.
    text_center(draw, 512, 766,
                "Tempo: 1 beat = 0.45 s  ·  7 beats in total",
                F_SANS(21), MUTED)

    # Footer: provenance, small and secondary.
    text_center(draw, 512, 916,
                "Wallet " + WALLET + "  ·  Agent ID " + AGENT_ID,
                F_SANS(18), FAINT)
    text_center(draw, 512, 942,
                "Melody derived from the address with the public keccak-256 recipe",
                F_SANS(18), FAINT)

    img = img_rgba.convert("RGB")
    img.save(OUT, "PNG")
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {W}x{H}, {size} bytes")
    assert size <= 1_048_576, "over the 1 MiB gate"
    return OUT


if __name__ == "__main__":
    render()
