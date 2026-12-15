#!/usr/bin/env python3
"""Standalone pure-Python SVG generator for Google Research Contrails architecture diagram.

Generates `docs/diagrams/contrails_unet_architecture.svg` in Sebastian Raschka's
Apple Keynote aesthetic (explicit white rounded canvas, restrained pastel
palette, orthogonal rounded connectors, zero external dependencies).
"""

from __future__ import annotations

import html
import math
import pathlib
from typing import Iterable, List, Optional, Sequence, Tuple


FONT_STACK = "Inter, -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"

PALETTE = {
    "io":        ("#E8F1FD", "#3B82F6", "#0F172A"),
    "norm":      ("#FEF3C7", "#D97706", "#78350F"),
    "attn":      ("#D9F5EE", "#0D9488", "#0F172A"),
    "ffn":       ("#E8EAFC", "#4F46E5", "#0F172A"),
    "accent":    ("#F1E8FF", "#7C3AED", "#2E1065"),
    "highlight": ("#FFEDD5", "#EA580C", "#431407"),
    "green":     ("#DCFCE7", "#16A34A", "#14532D"),
    "rose":      ("#FFE4E6", "#E11D48", "#881337"),
    "slate":     ("#EEF2F6", "#475569", "#0F172A"),
    "container": ("#F8FAFC", "#CBD5E1", "#475569"),
    "white":     ("#FFFFFF", "#CBD5E1", "#0F172A"),
}

ARROW_MARKERS = {
    "arrow":       "#334155",
    "arrowTeal":   "#0D9488",
    "arrowPurple": "#7C3AED",
    "arrowOrange": "#EA580C",
    "arrowBlue":   "#3B82F6",
    "arrowGreen":  "#16A34A",
    "arrowIndigo": "#4F46E5",
}


class SVGCanvas:
    """Minimal pure-Python vector canvas for Keynote/Raschka-style diagrams."""

    def __init__(self, width: int, height: int, bg_rx: int = 16):
        self.width = int(width)
        self.height = int(height)
        self.bg_rx = int(bg_rx)
        self.elements: List[str] = []

    def add(self, snippet: str) -> None:
        self.elements.append(snippet)

    def header(
        self,
        title: str,
        subtitle: Optional[str] = None,
        x: float = 32,
        y: float = 34,
    ) -> None:
        self.text(x, y, title, size=17.5, weight=700, color="#0F172A", anchor="start")
        if subtitle:
            self.text(x, y + 22, subtitle, size=11.5, weight=500, color="#64748B", anchor="start")

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 13,
        weight: int = 600,
        color: str = "#0F172A",
        anchor: str = "middle",
    ) -> None:
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'dominant-baseline="central" font-family="{FONT_STACK}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">'
            f'{html.escape(content)}</text>'
        )

    def box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        style: str = "slate",
        sublabel: Optional[str] = None,
        rx: float = 8,
        font_size: float = 12.2,
        stroke_width: float = 1.5,
        dashed: bool = False,
        shadow: bool = True,
    ) -> Tuple[float, float, float, float]:
        fill, stroke, fg = PALETTE[style]
        dash = ' stroke-dasharray="5,4"' if dashed else ""
        filt = ' filter="url(#softShadow)"' if shadow else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{stroke_width}"{dash}{filt}/>'
        )
        cx = x + w / 2.0
        if sublabel:
            self.text(cx, y + h * 0.36, label, size=font_size, weight=600, color=fg)
            self.text(cx, y + h * 0.72, sublabel, size=font_size - 2.3, weight=500, color="#64748B")
        else:
            self.text(cx, y + h / 2.0, label, size=font_size, weight=600, color=fg)
        return (x, y, w, h)

    def container(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: Optional[str] = None,
        badge: Optional[str] = None,
        fill: str = "#F8FAFC",
        stroke: str = "#CBD5E1",
        rx: float = 12,
        dashed: bool = False,
        title_color: str = "#475569",
    ) -> Tuple[float, float, float, float]:
        dash = ' stroke-dasharray="6,4"' if dashed else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"{dash}/>'
        )
        if title:
            self.text(x + 12, y + 16, title, size=11, weight=700, color=title_color, anchor="start")
        if badge:
            bw = max(38, len(badge) * 6.8 + 14)
            bx = x + w - bw - 10
            by = y + 6
            self.add(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="20" '
                f'rx="10" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.2"/>'
            )
            self.text(bx + bw / 2.0, by + 10, badge, size=10.0, weight=700, color=title_color)
        return (x, y, w, h)

    def arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = "#334155",
        width: float = 1.6,
        dashed: bool = False,
        marker: Optional[str] = "arrow",
    ) -> None:
        dash = ' stroke-dasharray="4,3"' if dashed else ""
        m_attr = f' marker-end="url(#{marker})"' if marker else ""
        self.add(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"{dash}{m_attr}/>'
        )

    def path(
        self,
        d: str,
        color: str = "#334155",
        width: float = 1.6,
        dashed: bool = False,
        marker: Optional[str] = "arrow",
    ) -> None:
        dash = ' stroke-dasharray="4,3"' if dashed else ""
        m_attr = f' marker-end="url(#{marker})"' if marker else ""
        self.add(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{dash}{m_attr}/>'
        )

    def elbow(
        self,
        points: Sequence[Tuple[float, float]],
        radius: float = 8.0,
        color: str = "#334155",
        width: float = 1.6,
        dashed: bool = False,
        marker: Optional[str] = "arrow",
    ) -> None:
        if len(points) < 2:
            return
        if len(points) == 2:
            self.arrow(
                points[0][0], points[0][1], points[1][0], points[1][1],
                color=color, width=width, dashed=dashed, marker=marker,
            )
            return

        cmds = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
        for i in range(1, len(points) - 1):
            p0, p1, p2 = points[i - 1], points[i], points[i + 1]
            v1 = (p1[0] - p0[0], p1[1] - p0[1])
            v2 = (p2[0] - p1[0], p2[1] - p1[1])
            len1 = math.hypot(*v1)
            len2 = math.hypot(*v2)
            r = min(radius, len1 * 0.45, len2 * 0.45)
            if r < 0.5 or len1 < 1e-6 or len2 < 1e-6:
                cmds.append(f"L {p1[0]:.1f} {p1[1]:.1f}")
                continue
            sx = p1[0] - (v1[0] / len1) * r
            sy = p1[1] - (v1[1] / len1) * r
            ex = p1[0] + (v2[0] / len2) * r
            ey = p1[1] + (v2[1] / len2) * r
            cmds.append(f"L {sx:.1f} {sy:.1f} Q {p1[0]:.1f} {p1[1]:.1f} {ex:.1f} {ey:.1f}")
        cmds.append(f"L {points[-1][0]:.1f} {points[-1][1]:.1f}")
        self.path(" ".join(cmds), color=color, width=width, dashed=dashed, marker=marker)

    def pill_label(
        self,
        cx: float,
        cy: float,
        label: str,
        color: str = "#475569",
        bg: str = "#FFFFFF",
        stroke: str = "#CBD5E1",
        font_size: float = 9.8,
    ) -> None:
        w = max(40, len(label) * 6.0 + 14)
        h = 19
        self.add(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" '
            f'rx="9.5" fill="{bg}" stroke="{stroke}" stroke-width="1.1"/>'
        )
        self.text(cx, cy, label, size=font_size, weight=600, color=color)

    def legend(
        self,
        items: Iterable[Tuple[str, str]],
        y: float,
        x: float = 32,
        gap: float = 42,
    ) -> None:
        lx = x
        for st, lbl in items:
            fill, stroke, _ = PALETTE[st]
            self.add(
                f'<rect x="{lx:.1f}" y="{y - 6:.1f}" width="12" height="12" '
                f'rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
            )
            self.text(lx + 18, y, lbl, size=10.5, weight=500, color="#64748B", anchor="start")
            lx += len(lbl) * 6.6 + gap

    def render(self) -> str:
        markers = []
        for mid, col in ARROW_MARKERS.items():
            markers.append(
                f'    <marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" '
                f'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">\n'
                f'      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{col}"/>\n'
                f'    </marker>'
            )
        defs = (
            '  <defs>\n'
            '    <filter id="softShadow" x="-8%" y="-8%" width="116%" height="122%">\n'
            '      <feDropShadow dx="0" dy="1.5" stdDeviation="2.0" flood-color="#0F172A" flood-opacity="0.06"/>\n'
            '    </filter>\n'
            + "\n".join(markers)
            + '\n  </defs>'
        )
        bg = (
            f'  <rect x="1" y="1" width="{self.width - 2}" height="{self.height - 2}" '
            f'rx="{self.bg_rx}" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5"/>'
        )
        body = "\n  ".join(self.elements)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}">\n'
            f'{defs}\n{bg}\n  {body}\n</svg>\n'
        )

    def save(self, path: str | pathlib.Path) -> pathlib.Path:
        out = pathlib.Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(self.render(), encoding="utf-8")
        return out


def build_contrails_architecture(out_path: pathlib.Path) -> None:
    c = SVGCanvas(width=1140, height=472)
    c.header(
        "Contrails Semantic Segmentation Pipeline (U-Net & FLAIR-1 Transfer)",
        "GOES-16 Ash Composite · ResNeSt-26d / EfficientNet-B1 · Multi-Scale Skip Decoder · 4-Fold CV & RLE",
    )

    # Column section labels (y = 92)
    c.text(120, 92, "1. GOES-16 Input", size=11.5, weight=700, color="#475569")
    c.text(350, 92, "2. Multi-Scale Encoder", size=11.5, weight=700, color="#0F766E")
    c.text(672, 92, "3. U-Net Decoder", size=11.5, weight=700, color="#4338CA")
    c.text(965, 92, "4. Mask, CV & RLE", size=11.5, weight=700, color="#1D4ED8")

    # ---- 1. Draw ALL outer containers FIRST ----
    c.container(28, 114, 184, 152, title="Satellite Input", badge="256²")
    c.container(
        28, 278, 184, 120,
        title="Transfer Init",
        badge="FLAIR-1",
        fill="#FAF5FF",
        stroke="#C4B5FD",
        dashed=True,
        title_color="#6D28D9",
    )
    c.container(246, 114, 208, 284, title="smp Encoder", badge="4 Stages")
    c.container(568, 114, 208, 284, title="smp Decoder", badge="U-Net")
    c.container(
        822, 114, 286, 130,
        title="Output & Objective",
        badge="DiceLoss",
        fill="#FFF7ED",
        stroke="#FDBA74",
        dashed=True,
        title_color="#C2410C",
    )
    c.container(
        822, 262, 286, 136,
        title="4-Fold CV & Submission",
        badge="k = 4",
        fill="#F0FDF4",
        stroke="#86EFAC",
        title_color="#15803D",
    )

    # ---- 2. Column 1: GOES-16 Input + FLAIR-1 Domain Transfer ----
    c.box(
        40, 148, 160, 48,
        "GOES-16 Ash RGB",
        style="io",
        sublabel="3-Ch Composite · Norm",
        font_size=11.8,
    )
    c.box(
        40, 210, 160, 44,
        "D4 Augmentations",
        style="slate",
        sublabel="HFlip · VFlip · Rot90",
        font_size=11.5,
    )
    c.box(
        40, 308, 160, 46,
        "FLAIR-1 Pretrain",
        style="accent",
        sublabel="13-Class Aerial Imagery",
        font_size=11.6,
    )
    c.text(120, 376, "Transfer ckpt (strict=False)", size=9.6, weight=500, color="#6D28D9")

    # ---- 3. Column 2: Multi-Scale Encoder (Downsampling Top → Bottom) ----
    c.box(262, 152, 176, 38, "Stage 1 · 128×128", style="attn", font_size=11.6)
    c.box(262, 204, 176, 38, "Stage 2 · 64×64", style="attn", font_size=11.6)
    c.box(262, 256, 176, 38, "Stage 3 · 32×32", style="attn", font_size=11.6)
    c.box(
        262, 308, 176, 46,
        "Bottleneck · 16×16",
        style="attn",
        sublabel="ResNeSt-26d / EffNet-B1",
        font_size=11.4,
    )
    c.text(350, 376, "timm-resnest26d · efficientnet-b1", size=9.4, weight=500, color="#64748B")

    # ---- 4. Column 3: U-Net Decoder (Upsampling Bottom → Top) ----
    c.box(584, 152, 176, 38, "Decoder 1 · 256×256", style="ffn", font_size=11.6)
    c.box(584, 204, 176, 38, "Decoder 2 · 64→128", style="ffn", font_size=11.6)
    c.box(584, 256, 176, 38, "Decoder 3 · 32→64", style="ffn", font_size=11.6)
    c.box(
        584, 308, 176, 46,
        "Decoder 4 · 16→32",
        style="ffn",
        sublabel="Upsample + Conv",
        font_size=11.4,
    )
    c.text(672, 376, "U-Net primary · FPN variant", size=9.6, weight=500, color="#64748B")

    # ---- 5. Column 4: Output Mask, Loss, 4-Fold CV & RLE ----
    c.box(
        836, 148, 258, 46,
        "Contrail Prob Mask",
        style="io",
        sublabel="1×1 Conv → Sigmoid · 256×256",
        font_size=12.0,
    )
    c.box(
        836, 205, 258, 27,
        "Smooth DiceLoss · AdamW · CosineLR",
        style="highlight",
        rx=6,
        font_size=10.3,
        shadow=False,
    )
    c.box(
        836, 294, 258, 38,
        "4-Fold CV Ensemble",
        style="green",
        sublabel="PyTorch Lightning · Val IoU",
        font_size=11.5,
    )
    c.box(
        836, 348, 258, 38,
        "Fortran-Order RLE",
        style="io",
        sublabel="utils.py · Global Dice Metric",
        font_size=11.5,
    )

    # ---- 6. Draw ALL connectors & arrows ON TOP ----
    # Col 1 internal & into Col 2
    c.arrow(120, 196, 120, 207, color="#334155")
    c.elbow([(200, 232), (228, 232), (228, 171), (259, 171)], radius=7, color="#334155")
    # Straight horizontal transfer arrow at y = 331 (zero kink!)
    c.arrow(200, 331, 259, 331, color="#7C3AED", width=1.6, dashed=True, marker="arrowPurple")

    # Col 2 internal downsampling arrows
    c.arrow(350, 190, 350, 201, color="#0D9488", marker="arrowTeal")
    c.arrow(350, 242, 350, 253, color="#0D9488", marker="arrowTeal")
    c.arrow(350, 294, 350, 305, color="#0D9488", marker="arrowTeal")

    # Skip connections across spacious 114px gutter (zero crossings & generous pill margin!)
    c.pill_label(511, 134, "Skip Features", color="#0F766E", bg="#F0FDFA", stroke="#5EEAD4")
    c.arrow(438, 171, 581, 171, color="#0D9488", width=1.5, dashed=True, marker="arrowTeal")
    c.arrow(438, 223, 581, 223, color="#0D9488", width=1.5, dashed=True, marker="arrowTeal")
    c.arrow(438, 275, 581, 275, color="#0D9488", width=1.5, dashed=True, marker="arrowTeal")
    # Solid bottleneck bridge
    c.arrow(438, 331, 581, 331, color="#4F46E5", width=1.7, marker="arrowIndigo")

    # Col 3 internal upsampling arrows (Bottom → Top)
    c.arrow(672, 308, 672, 297, color="#4F46E5", marker="arrowIndigo")
    c.arrow(672, 256, 672, 245, color="#4F46E5", marker="arrowIndigo")
    c.arrow(672, 204, 672, 193, color="#4F46E5", marker="arrowIndigo")

    # Col 3 top exit → Col 4 Contrail Prob Mask (straight horizontal!)
    c.arrow(760, 171, 833, 171, color="#3B82F6", width=1.7, marker="arrowBlue")

    # Col 4 vertical progression
    c.arrow(965, 244, 965, 259, color="#16A34A", width=1.6, marker="arrowGreen")
    c.arrow(965, 332, 965, 345, color="#3B82F6", width=1.5, marker="arrowBlue")

    # Bottom Legend
    c.legend(
        [
            ("io", "Inputs & RLE Output"),
            ("accent", "FLAIR-1 Transfer Init"),
            ("attn", "Multi-Scale Encoder"),
            ("ffn", "U-Net / FPN Decoder"),
            ("highlight", "Smooth DiceLoss"),
            ("green", "4-Fold CV Ensemble"),
        ],
        y=436,
        x=32,
        gap=46,
    )

    c.save(out_path)


if __name__ == "__main__":
    repo_root = pathlib.Path(__file__).resolve().parent.parent
    out_file = repo_root / "docs" / "diagrams" / "contrails_unet_architecture.svg"
    build_contrails_architecture(out_file)
    print(f"Generated {out_file}")
