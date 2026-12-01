import subprocess, os
def svg_doc(body, W, H, bg=None):
    b = f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}{body}</svg>'
def rasterize(svg, png, W=None, H=None):
    p = png[:-4] + ".svg"
    open(p, "w").write(svg)
    cmd = ["rsvg-convert", p, "-o", png]
    if W: cmd += ["-w", str(W)]
    if H: cmd += ["-h", str(H)]
    subprocess.run(cmd, check=True)
    os.remove(p)
