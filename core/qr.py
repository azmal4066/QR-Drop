import io, re
from urllib.parse import parse_qs, urlparse
import cv2
import numpy as np
import qrcode
from PIL import Image, ImageDraw, ImageFont
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles import colormasks as cm, moduledrawers as md

ID_RE = re.compile(r"^[A-Za-z0-9_-]{22}$")
SHAPES = {"Rounded": md.RoundedModuleDrawer, "Classic": md.SquareModuleDrawer,
          "Dots": md.CircleModuleDrawer, "Gapped": md.GappedSquareModuleDrawer,
          "V-bars": md.VerticalBarsDrawer, "H-bars": md.HorizontalBarsDrawer}
EYES = {"Rounded": 0.3, "Square": 0.0, "Soft": 0.5}
# name: (color 1, color 2, eye color)
THEMES = {"🟩 Teal": ("#00695C", "#00796B", "#083D36"), "🔵 Cobalt": ("#2A22C9", "#0B6FB8", "#17153B"), "⚫ Black": ("#000000",) * 3,
          "🟣 Grape": ("#4B1D95", "#A21C74", "#3B0764"), "🔴 Sunset": ("#9F1239", "#B45309", "#7F1D1D"),
          "🟢 Forest": ("#065F46", "#3F6212", "#052E21"), "🌊 Ocean": ("#1E3A8A", "#0F766E", "#172554")}
FILLS = {"Solid": None, "Radial": cm.RadialGradiantColorMask,
         "Left-right": cm.HorizontalGradiantColorMask, "Top-bottom": cm.VerticalGradiantColorMask}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def make_qr(text, d):
    size, border = d["size"], d["border"]
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=size, border=border)
    qr.add_data(text)
    qr.make(fit=True)
    bg, c1, c2, eye = (rgb(d[k]) for k in ("bg", "c1", "c2", "eye"))
    mask = FILLS[d["fill"]](bg, c1, c2) if FILLS[d["fill"]] else cm.SolidFillColorMask(bg, c1)
    img = qr.make_image(image_factory=StyledPilImage, module_drawer=SHAPES[d["shape"]](),
                        color_mask=mask).get_image().convert("RGB")
    # redraw the three corner eyes in their own shape and colour
    draw, far = ImageDraw.Draw(img), border + qr.modules_count - 7
    for col, row in ((border, border), (far, border), (border, far)):
        x, y = col * size, row * size
        for inset, side, color in ((0, 7, eye), (1, 5, bg), (2, 3, eye)):
            a, b, n = x + inset * size, y + inset * size, side * size
            draw.rounded_rectangle((a, b, a + n - 1, b + n - 1), n * EYES[d["eyes"]], fill=color)
    box, badge = img.width // 5, None
    if d["logo"]:
        logo = Image.open(io.BytesIO(d["logo"].getvalue())).convert("RGBA")
        logo.thumbnail((box, box))
        badge = Image.new("RGBA", (logo.width + size * 2, logo.height + size * 2), bg + (255,))
        badge.alpha_composite(logo, (size, size))
    elif d["label"]:
        font = ImageFont.load_default(size=box // 3)
        l, t, r, bt = font.getbbox(d["label"])
        badge = Image.new("RGBA", (min(r - l + 16, img.width // 3), bt - t + 16), bg + (255,))
        ImageDraw.Draw(badge).text((8 - l, 8 - t), d["label"], font=font, fill=c1)
    if badge:
        img.paste(badge, ((img.width - badge.width) // 2, (img.height - badge.height) // 2), badge)
    if d["frame"]:  # printable frame with a caption under the code
        pad, w = size * 2, img.width
        card = Image.new("RGB", (w + pad * 2, w + pad * 2 + w // 7), c1)
        card.paste(img, (pad, pad))
        ImageDraw.Draw(card).text((card.width // 2, w + pad + (pad + w // 7) // 2), d["frame"],
                                  font=ImageFont.load_default(size=w // 13), fill=bg, anchor="mm")
        img = card
    out = io.BytesIO()
    img.save(out, format="PNG")
    return out.getvalue()


def read_qr(file):
    img = cv2.imdecode(np.frombuffer(file.getvalue(), np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return ""
    img = cv2.copyMakeBorder(img, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    return cv2.QRCodeDetector().detectAndDecode(img)[0]


def extract_id(text):
    text = text.strip()
    found = parse_qs(urlparse(text).query).get("id", [text])[0]
    return found if ID_RE.match(found) else None


