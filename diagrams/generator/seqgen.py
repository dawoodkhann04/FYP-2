"""
Tiny UML sequence-diagram generator.

One model (lifelines + ordered interactions) is turned into:
  * a native, editable draw.io file  (.drawio)
  * a PNG preview                     (.png, via matplotlib)
  * a step-by-step draw.io prompt      (.md, also contains PlantUML code)

Because all three outputs come from the same model, they always match.
"""
import html
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

# ---------------------------------------------------------------- layout constants
ROW = 34          # vertical space per message
SELF_H = 18       # height of a self-call loop
TOP = 44          # top of lifeline headers (below the sd frame tag)
START = 164       # y of first interaction
COL = 175         # horizontal distance between lifelines
X0 = 95           # x of first lifeline
FONT = 11         # px
BAR_W = 10        # activation bar width
BOX_W = 130       # width of a box lifeline header
GAP = ROW * 3.2   # max gap that still merges activation into one bar


# ---------------------------------------------------------------- model DSL
class Msg:
    def __init__(self, a, b, text, kind):
        self.a, self.b, self.text, self.kind = a, b, text, kind


def call(a, b, text):
    return Msg(a, b, text, "sync")


def reply(a, b, text):
    return Msg(a, b, text, "reply")


def async_(a, b, text):
    return Msg(a, b, text, "async")


def create(a, b, text):
    return Msg(a, b, text, "create")


class Frag:
    """Combined fragment. operands = [(guard, [items]), ...]"""

    def __init__(self, op, *operands):
        self.op, self.operands = op, list(operands)


def alt(*operands):
    return Frag("alt", *operands)


def opt(guard, items):
    return Frag("opt", (guard, items))


def loop(guard, items):
    return Frag("loop", (guard, items))


def par(*operands):
    return Frag("par", *operands)


class Ref:
    def __init__(self, a, b, text):
        self.a, self.b, self.text = a, b, text


class Note:
    def __init__(self, a, b, text):
        self.a, self.b, self.text = a, b, text


class Section:
    def __init__(self, text):
        self.text = text


class Diagram:
    def __init__(self, title, lifelines, items):
        """lifelines: list of (key, label, kind); kind in actor|boundary|control|entity|box"""
        self.title = title
        # optional 4th element: (fill, stroke) colour of a box header
        self.color = {t[0]: (t[3] if len(t) > 3 else ("#e1d5e7", "#9673a6")) for t in lifelines}
        self.lifelines = [tuple(t[:3]) for t in lifelines]
        lifelines = self.lifelines
        self.items = items
        self.idx = {k: i for i, (k, _, _) in enumerate(lifelines)}
        self.kind = {k: kd for k, _, kd in lifelines}
        self.label = {k: lb for k, lb, _ in lifelines}

    # ------------------------------------------------------------ layout
    def x(self, key):
        return X0 + self.idx[key] * COL

    def layout(self):
        self.msgs, self.frames, self.refs, self.notes = [], [], [], []
        self.inv = {k: [] for k, _, _ in self.lifelines}
        self.n = 0
        self.width = X0 + (len(self.lifelines) - 1) * COL + 140
        y = self._lay(self.items, START, 0)[0]
        self.height = y + 40
        self._bars()

    def _span(self, keys):
        ids = [self.idx[k] for k in keys]
        return min(ids), max(ids)

    def _lay(self, items, y, depth):
        lo, hi, self_right = 10 ** 9, -1, False
        for it in items:
            if isinstance(it, Msg):
                y += ROW
                self.n += 1
                m = dict(n=self.n, a=it.a, b=it.b, text=it.text, kind=it.kind, y=y)
                self.msgs.append(m)
                self.inv[it.a].append(y)
                if it.a == it.b:
                    self.inv[it.a].append(y + SELF_H)
                    y += SELF_H
                    self_right = True
                else:
                    self.inv[it.b].append(y)
                a, b = self._span([it.a, it.b])
                lo, hi = min(lo, a), max(hi, b)
            elif isinstance(it, Frag):
                y += 14
                top = y
                y += 22
                divs = []
                f_lo, f_hi, f_self = 10 ** 9, -1, False
                for i, (guard, sub) in enumerate(it.operands):
                    if i > 0:
                        y += 12
                        divs.append((guard, y))
                        y += 14
                    else:
                        divs.append((guard, None))
                    y, a, b, s = self._lay(sub, y, depth + 1)
                    f_lo, f_hi, f_self = min(f_lo, a), max(f_hi, b), f_self or s
                y += 14
                pad = 78 - 11 * depth
                fx = X0 + f_lo * COL - pad
                fw = (f_hi - f_lo) * COL + 2 * pad + (40 if f_self and depth == 0 else 0)
                fw = max(fw, 240)
                self.frames.append(dict(op=it.op, x=fx, y=top, w=fw, h=y - top, divs=divs, depth=depth))
                lo, hi, self_right = min(lo, f_lo), max(hi, f_hi), self_right or f_self
                y += 4
            elif isinstance(it, Ref):
                y += 16
                a, b = self._span([it.a, it.b])
                self.refs.append(dict(x=X0 + a * COL - 50, y=y, w=(b - a) * COL + 100, h=36, text=it.text))
                y += 36
                lo, hi = min(lo, a), max(hi, b)
            elif isinstance(it, (Note, Section)):
                y += 16
                if isinstance(it, Section):
                    a, b = 0, len(self.lifelines) - 1
                    x, w, sec = X0 - 70, (b - a) * COL + 140, True
                else:
                    a, b = self._span([it.a, it.b])
                    x, w, sec = X0 + a * COL - 45, (b - a) * COL + 90, False
                h = 26 if sec else 18 + 14 * it.text.count("\n") + 12
                self.notes.append(dict(x=x, y=y, w=w, h=h, text=it.text, section=sec))
                y += h
                if not sec:
                    lo, hi = min(lo, a), max(hi, b)
        return y, lo, hi, self_right

    def _bars(self):
        self.bars = []
        for key, ys in self.inv.items():
            if self.kind[key] == "actor" or not ys:
                continue
            ys = sorted(ys)
            s = e = ys[0]
            for v in ys[1:]:
                if v - e <= GAP:
                    e = v
                else:
                    self.bars.append((key, s - 10, e + 10))
                    s = e = v
            self.bars.append((key, s - 10, e + 10))

    def _end_x(self, key, toward_right):
        cx = self.x(key)
        if self.kind[key] == "actor":
            return cx
        return cx + BAR_W / 2 if toward_right else cx - BAR_W / 2

    def endpoints(self, m):
        ax, bx = self.x(m["a"]), self.x(m["b"])
        right = bx > ax
        return self._end_x(m["a"], right), self._end_x(m["b"], not right)

    # ------------------------------------------------------------ draw.io
    def to_drawio(self, path):
        cells, nid = [], [2]

        def new_id():
            nid[0] += 1
            return f"c{nid[0]}"

        def esc(t):
            return html.escape(t, quote=True).replace("\n", "&lt;br&gt;")

        def vertex(value, style, x, y, w, h):
            cells.append(
                f'<mxCell id="{new_id()}" value="{esc(value)}" style="{style}" vertex="1" parent="1">'
                f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>'
            )

        def edge(value, style, sx, sy, tx, ty, pts=()):
            p = "".join(f'<mxPoint x="{px:.1f}" y="{py:.1f}"/>' for px, py in pts)
            arr = f'<Array as="points">{p}</Array>' if pts else ""
            cells.append(
                f'<mxCell id="{new_id()}" value="{esc(value)}" style="{style}" edge="1" parent="1">'
                f'<mxGeometry relative="1" as="geometry"><mxPoint x="{sx:.1f}" y="{sy:.1f}" as="sourcePoint"/>'
                f'<mxPoint x="{tx:.1f}" y="{ty:.1f}" as="targetPoint"/>{arr}</mxGeometry></mxCell>'
            )

        H = self.height - TOP
        base = ("perimeter=lifelinePerimeter;html=1;container=1;dropTarget=0;collapsible=0;"
                "recursiveResize=0;outlineConnect=0;portConstraint=eastwest;fontSize=11;")
        # outer UML interaction frame:  sd <name>
        sd = "sd " + self.title
        vertex(sd, f"shape=umlFrame;whiteSpace=nowrap;html=1;pointerEvents=0;fillColor=none;width={int(len(sd) * 7.2 + 24)};height=26;fontStyle=1;fontSize=13;align=left;spacingLeft=6;",
               8, 4, self.width - 16, self.height + 6)
        for key, label, kind in self.lifelines:
            cx = self.x(key)
            if kind == "box":
                fc, sc = self.color[key]
                vertex(label, "shape=umlLifeline;" + base + f"whiteSpace=wrap;size=52;fillColor={fc};strokeColor={sc};",
                       cx - BOX_W / 2, TOP, BOX_W, H)
            else:
                w = 50 if kind == "boundary" else 40
                part = {"actor": "umlActor", "boundary": "umlBoundary",
                        "control": "umlControl", "entity": "umlEntity"}[kind]
                vertex(label, f"shape=umlLifeline;participant={part};" + base +
                       "whiteSpace=nowrap;verticalAlign=top;spacingTop=42;size=40;labelBackgroundColor=#ffffff;fontStyle=1;",
                       cx - w / 2, TOP, w, H)
        for key, y0, y1 in self.bars:
            vertex("", "html=1;points=[];perimeter=orthogonalPerimeter;outlineConnect=0;targetShapes=umlLifeline;portConstraint=eastwest;fillColor=#f5f5f5;",
                   self.x(key) - BAR_W / 2, y0, BAR_W, y1 - y0)
        for f in sorted(self.frames, key=lambda f: f["depth"]):
            wlab = 40 if f["op"] in ("alt", "opt", "par", "ref") else 48
            vertex(f["op"], f"shape=umlFrame;whiteSpace=wrap;html=1;pointerEvents=0;fillColor=none;width={wlab};height=22;fontStyle=1;fontSize=11;",
                   f["x"], f["y"], f["w"], f["h"])
            for guard, dy in f["divs"]:
                if dy is None:
                    vertex(f"[{guard}]", "text;html=1;align=left;verticalAlign=middle;fontSize=11;fontStyle=2;",
                           f["x"] + wlab + 6, f["y"], 420, 22)
                else:
                    edge("", "endArrow=none;dashed=1;html=1;dashPattern=8 4;", f["x"], dy, f["x"] + f["w"], dy)
                    vertex(f"[{guard}]", "text;html=1;align=left;verticalAlign=middle;fontSize=11;fontStyle=2;",
                           f["x"] + 8, dy + 1, 420, 16)
        for r in self.refs:
            vertex("ref", "shape=umlFrame;whiteSpace=wrap;html=1;pointerEvents=0;width=40;height=20;fontStyle=1;fillColor=#ffffff;fontSize=11;",
                   r["x"], r["y"], r["w"], r["h"])
            vertex(r["text"], "text;html=1;align=center;verticalAlign=middle;fontSize=11;", r["x"] + 40, r["y"] + 4, r["w"] - 50, r["h"] - 6)
        for nt in self.notes:
            if nt["section"]:
                vertex(nt["text"], "shape=note;whiteSpace=wrap;html=1;size=12;fillColor=#dae8fc;strokeColor=#6c8ebf;fontStyle=1;fontSize=12;align=left;spacingLeft=8;",
                       nt["x"], nt["y"], nt["w"], nt["h"])
            else:
                vertex(nt["text"], "shape=note;whiteSpace=wrap;html=1;size=12;fillColor=#fff2cc;strokeColor=#d6b656;fontSize=11;",
                       nt["x"], nt["y"], nt["w"], nt["h"])
        styles = {
            "sync": "html=1;verticalAlign=bottom;endArrow=block;endFill=1;fontSize=11;labelBackgroundColor=#ffffff;",
            "create": "html=1;verticalAlign=bottom;endArrow=block;endFill=1;fontSize=11;labelBackgroundColor=#ffffff;",
            "reply": "html=1;verticalAlign=bottom;endArrow=open;endFill=0;dashed=1;endSize=8;fontSize=11;labelBackgroundColor=#ffffff;",
            "async": "html=1;verticalAlign=bottom;endArrow=open;endFill=0;endSize=10;fontSize=11;labelBackgroundColor=#ffffff;",
        }
        for m in self.msgs:
            text = f"{m['n']}: {m['text']}"
            if m["a"] == m["b"]:
                cx = self.x(m["a"]) + BAR_W / 2
                edge(text, "html=1;align=left;spacingLeft=4;endArrow=block;endFill=1;rounded=0;fontSize=11;labelBackgroundColor=#ffffff;",
                     cx, m["y"], cx, m["y"] + SELF_H, [(cx + 32, m["y"]), (cx + 32, m["y"] + SELF_H)])
            else:
                sx, tx = self.endpoints(m)
                edge(text, styles[m["kind"]], sx, m["y"], tx, m["y"])
        xml = (
            '<mxfile host="app.diagrams.net"><diagram name="' + html.escape(self.title, quote=True) + '" id="d1">'
            f'<mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{int(self.width) + 40}" pageHeight="{int(self.height) + 40}" math="0" shadow="0">'
            '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>"
        )
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(xml)

    # ------------------------------------------------------------ PNG preview
    def to_png(self, path, dpi=110):
        W, H = self.width, self.height
        fig = plt.figure(figsize=(W / 100, H / 100), dpi=dpi)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W)
        ax.set_ylim(H, 0)
        ax.axis("off")
        fs = FONT * 0.72
        sd = "sd " + self.title
        tw = len(sd) * 7.2 + 24
        ax.add_patch(Rectangle((8, 4), W - 16, H + 6 - 10, fc="none", ec="black", lw=1.1, zorder=2))
        ax.add_patch(Polygon([[8, 4], [8 + tw, 4], [8 + tw, 20], [tw - 2, 30], [8, 30]], closed=True,
                             fc="white", ec="black", lw=1.1, zorder=2))
        ax.text(14, 17, sd, va="center", fontsize=fs * 1.2, fontweight="bold", zorder=3)
        t = TOP
        for key, label, kind in self.lifelines:
            cx = self.x(key)
            ax.plot([cx, cx], [t + (52 if kind == "box" else 40), H - 10], ls=(0, (5, 4)), color="#555", lw=0.8, zorder=1)
            if kind == "box":
                fc, sc = self.color[key]
                ax.add_patch(Rectangle((cx - BOX_W / 2, t), BOX_W, 52, fc=fc, ec=sc, lw=1, zorder=3))
                ax.text(cx, t + 26, label, ha="center", va="center", fontsize=fs, zorder=4, linespacing=1.15)
                continue
            c = t + 20
            if kind == "actor":
                ax.add_patch(Circle((cx, t + 7), 6, fc="white", ec="black", lw=1, zorder=3))
                ax.plot([cx, cx], [t + 13, t + 26], color="k", lw=1, zorder=3)
                ax.plot([cx - 10, cx + 10], [t + 17, t + 17], color="k", lw=1, zorder=3)
                ax.plot([cx - 9, cx, cx + 9], [t + 37, t + 26, t + 37], color="k", lw=1, zorder=3)
            elif kind == "boundary":
                ax.add_patch(Circle((cx + 6, c), 14, fc="white", ec="black", lw=1, zorder=3))
                ax.plot([cx - 20, cx - 20], [c - 13, c + 13], color="k", lw=1, zorder=3)
                ax.plot([cx - 20, cx - 8], [c, c], color="k", lw=1, zorder=3)
            elif kind == "control":
                ax.add_patch(Circle((cx, c), 14, fc="white", ec="black", lw=1, zorder=3))
                ax.add_patch(Polygon([[cx - 1, c - 14], [cx + 6, c - 19], [cx + 6, c - 9]], closed=True, fc="k", zorder=4))
            elif kind == "entity":
                ax.add_patch(Circle((cx, c), 14, fc="white", ec="black", lw=1, zorder=3))
                ax.plot([cx - 14, cx + 14], [c + 16, c + 16], color="k", lw=1, zorder=3)
            ax.text(cx, t + 44, label, ha="center", va="top", fontsize=fs, fontweight="bold", zorder=4,
                    bbox=dict(fc="white", ec="none", pad=1))
        for f in sorted(self.frames, key=lambda f: f["depth"]):
            ax.add_patch(Rectangle((f["x"], f["y"]), f["w"], f["h"], fc="none", ec="black", lw=0.9, zorder=2))
            wl = 40 if f["op"] in ("alt", "opt", "par") else 48
            ax.add_patch(Polygon([[f["x"], f["y"]], [f["x"] + wl, f["y"]], [f["x"] + wl, f["y"] + 14],
                                  [f["x"] + wl - 8, f["y"] + 22], [f["x"], f["y"] + 22]], closed=True,
                                 fc="white", ec="black", lw=0.9, zorder=2))
            ax.text(f["x"] + 5, f["y"] + 11, f["op"], va="center", fontsize=fs, fontweight="bold", zorder=4)
            for guard, dy in f["divs"]:
                if dy is None:
                    ax.text(f["x"] + wl + 6, f["y"] + 11, f"[{guard}]", va="center", fontsize=fs, style="italic", zorder=4)
                else:
                    ax.plot([f["x"], f["x"] + f["w"]], [dy, dy], ls=(0, (6, 4)), color="black", lw=0.8, zorder=2)
                    ax.text(f["x"] + 8, dy + 8, f"[{guard}]", va="center", fontsize=fs, style="italic", zorder=4)
        for r in self.refs:
            ax.add_patch(Rectangle((r["x"], r["y"]), r["w"], r["h"], fc="white", ec="black", lw=0.9, zorder=5))
            ax.add_patch(Polygon([[r["x"], r["y"]], [r["x"] + 36, r["y"]], [r["x"] + 36, r["y"] + 13],
                                  [r["x"] + 29, r["y"] + 20], [r["x"], r["y"] + 20]], closed=True, fc="white", ec="black", lw=0.9, zorder=5))
            ax.text(r["x"] + 5, r["y"] + 10, "ref", va="center", fontsize=fs, fontweight="bold", zorder=6)
            ax.text(r["x"] + r["w"] / 2, r["y"] + r["h"] / 2, r["text"], ha="center", va="center", fontsize=fs, zorder=6)
        for nt in self.notes:
            fc, ec = ("#dae8fc", "#6c8ebf") if nt["section"] else ("#fff2cc", "#d6b656")
            x, y, w, h = nt["x"], nt["y"], nt["w"], nt["h"]
            ax.add_patch(Polygon([[x, y], [x + w - 12, y], [x + w, y + 12], [x + w, y + h], [x, y + h]], closed=True,
                                 fc=fc, ec=ec, lw=1, zorder=5))
            if nt["section"]:
                ax.text(x + 8, y + h / 2, nt["text"], va="center", fontsize=fs * 1.1, fontweight="bold", zorder=6)
            else:
                ax.text(x + w / 2, y + h / 2, nt["text"], ha="center", va="center", fontsize=fs, zorder=6)
        for key, y0, y1 in self.bars:
            ax.add_patch(Rectangle((self.x(key) - BAR_W / 2, y0), BAR_W, y1 - y0, fc="#f5f5f5", ec="black", lw=0.8, zorder=2.5))
        for m in self.msgs:
            text = f"{m['n']}: {m['text']}"
            y = m["y"]
            if m["a"] == m["b"]:
                cx = self.x(m["a"]) + BAR_W / 2
                ax.plot([cx, cx + 32, cx + 32], [y, y, y + SELF_H], color="k", lw=0.9, zorder=7)
                ax.annotate("", xy=(cx, y + SELF_H), xytext=(cx + 32, y + SELF_H), zorder=7,
                            arrowprops=dict(arrowstyle="-|>", color="k", lw=0.9, mutation_scale=9))
                ax.text(cx + 36, y + SELF_H / 2, text, va="center", fontsize=fs, zorder=8,
                        bbox=dict(fc="white", ec="none", pad=0.5))
                continue
            sx, tx = self.endpoints(m)
            if m["kind"] == "reply":
                ap = dict(arrowstyle="->", color="k", lw=0.9, ls=(0, (4, 3)), mutation_scale=10)
            elif m["kind"] == "async":
                ap = dict(arrowstyle="->", color="k", lw=0.9, mutation_scale=12)
            else:
                ap = dict(arrowstyle="-|>", color="k", lw=0.9, mutation_scale=10)
            ax.annotate("", xy=(tx, y), xytext=(sx, y), arrowprops=dict(ap, shrinkA=0, shrinkB=0), zorder=7)
            ax.text((sx + tx) / 2, y - 3, text, ha="center", va="bottom", fontsize=fs, zorder=8,
                    bbox=dict(fc="white", ec="none", pad=0.5))
        fig.savefig(path, dpi=dpi)
        plt.close(fig)

    # ------------------------------------------------------------ prompt + PlantUML
    def to_prompt(self, path, intro):
        kinds = {
            "actor": "UML Actor lifeline (stick-figure head, dashed lifeline below)",
            "boundary": "UML Boundary lifeline (circle with a vertical bar on its left, dashed lifeline below)",
            "control": "UML Control lifeline (circle with an arrowhead on top, dashed lifeline below)",
            "entity": "UML Entity lifeline (circle with a line underneath, dashed lifeline below)",
            "box": "UML Lifeline with a rectangular header box (fill colour given in brackets) and dashed lifeline below",
        }
        L = [f"# draw.io prompt — {self.title}", "", intro, "",
             "## Prompt (copy everything inside the box into draw.io → *Generate* / AI assistant)", "", "```text"]
        L.append(f'Create a UML 2.5 sequence diagram titled "{self.title}" using draw.io\'s UML sequence shapes. '
                 f"Follow this specification exactly. Do not add, remove, merge or rename anything.")
        L += ["", "LIFELINES (left to right, all heads aligned on one row at the top, equal horizontal spacing of about "
              f"{COL} px, every lifeline is a dashed vertical line running to the bottom of the diagram):"]
        for i, (k, lab, kd) in enumerate(self.lifelines, 1):
            col = f" [fill {self.color[k][0]}, border {self.color[k][1]}]" if kd == "box" else ""
            L.append(f'  L{i}. "{lab.replace(chr(10), " ")}" - {kinds[kd]}{col}')
        L += ["",
              "NOTATION RULES:",
              "  - Synchronous call: solid line with a FILLED triangular arrowhead.",
              "  - Reply / return: DASHED line with an OPEN arrowhead.",
              "  - Asynchronous message: solid line with an OPEN (stick) arrowhead.",
              "  - Self call: arrow leaving the lifeline to the right, going down and returning to the same lifeline.",
              "  - Activation bars: thin white/grey rectangles on a lifeline while it is processing (not on actors).",
              "  - Combined fragments: rectangular frame with the operator (alt, opt, loop, par) in a pentagon tag in the top-left corner;",
              "    guard conditions in square brackets [ ] next to the tag; operands of alt/par separated by a horizontal dashed line",
              "    with the next guard written under that line. Nested fragments sit inside their parent frame.",
              "  - ref fragment: frame with the tag 'ref' and the referenced interaction name centred inside.",
              "  - Section headers: light-blue UML note spanning the full width. Comments: yellow UML note.",
              "  - Every message label starts with its sequence number exactly as written below.",
              "  - Messages are drawn strictly top-to-bottom in the order listed.",
              "",
              "INTERACTIONS (top to bottom; arrow format is  number. FROM -> TO : label  [type]):"]
        lab = {k: f"L{self.idx[k] + 1} {self.label[k].replace(chr(10), ' ')}" for k in self.idx}
        counter = [0]

        def walk(items, ind):
            for it in items:
                p = "  " * ind
                if isinstance(it, Msg):
                    counter[0] += 1
                    typ = "self call" if it.a == it.b else {"sync": "synchronous", "reply": "reply, dashed",
                                                             "async": "asynchronous", "create": "synchronous"}[it.kind]
                    L.append(f"{p}{counter[0]}. {lab[it.a]} -> {lab[it.b]} : \"{counter[0]}: {it.text}\"  [{typ}]")
                elif isinstance(it, Frag):
                    for i, (g, sub) in enumerate(it.operands):
                        if i == 0:
                            L.append(f"{p}BEGIN {it.op.upper()} fragment, first operand guard [{g}]")
                        else:
                            L.append(f"{p}-- dashed operand separator, guard [{g}]")
                        walk(sub, ind + 1)
                    L.append(f"{p}END {it.op.upper()}")
                elif isinstance(it, Ref):
                    L.append(f"{p}REF fragment spanning {lab[it.a]} to {lab[it.b]} with text \"{it.text}\"")
                elif isinstance(it, Section):
                    L.append(f"{p}SECTION NOTE (full width, light blue): \"{it.text}\"")
                elif isinstance(it, Note):
                    L.append(f"{p}NOTE (yellow) spanning {lab[it.a]} to {lab[it.b]}: \"{it.text.replace(chr(10), ' ')}\"")

        walk(self.items, 1)
        L += ["```", "", "## Exact copy via PlantUML (optional)", "",
              "In draw.io choose **Arrange → Insert → Advanced → PlantUML…**, paste the code below and click *Insert*. "
              "It renders the same lifelines, messages and fragments with the standard UML icons.", "", "```plantuml"]
        L += self._plantuml()
        L += ["```", ""]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(L))

    def _plantuml(self):
        P = ["@startuml", f"title {self.title}", "skinparam sequenceMessageAlign center",
             "skinparam responseMessageBelowArrow false", "skinparam shadowing false", ""]
        kw = {"actor": "actor", "boundary": "boundary", "control": "control", "entity": "entity", "box": "participant"}
        for k, lab, kd in self.lifelines:
            extra = f" {self.color[k][0]}" if kd == "box" else ""
            P.append(f'{kw[kd]} "{lab.replace(chr(10), chr(92) + "n")}" as {k}{extra}')
        P.append("")
        counter = [0]

        def walk(items, ind):
            for it in items:
                p = "  " * ind
                if isinstance(it, Msg):
                    counter[0] += 1
                    arrow = {"sync": "->", "create": "->", "reply": "-->", "async": "->>"}[it.kind]
                    P.append(f"{p}{it.a} {arrow} {it.b} : {counter[0]}: {it.text}")
                elif isinstance(it, Frag):
                    for i, (g, sub) in enumerate(it.operands):
                        P.append(f"{p}{it.op if i == 0 else 'else'} {g}")
                        walk(sub, ind + 1)
                    P.append(f"{p}end")
                elif isinstance(it, Ref):
                    P.append(f"{p}ref over {it.a}, {it.b} : {it.text}")
                elif isinstance(it, Section):
                    P.append(f"{p}== {it.text} ==")
                elif isinstance(it, Note):
                    P.append(f"{p}note over {it.a}, {it.b} : {it.text.replace(chr(10), chr(92) + 'n')}")

        walk(self.items, 0)
        P.append("@enduml")
        return P


def build(diagram, out_dir, stem, intro):
    os.makedirs(out_dir, exist_ok=True)
    diagram.layout()
    diagram.to_drawio(os.path.join(out_dir, stem + ".drawio"))
    diagram.to_png(os.path.join(out_dir, stem + ".png"))
    diagram.to_prompt(os.path.join(out_dir, stem + " - drawio prompt.md"), intro)
    return diagram
