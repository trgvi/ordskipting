#!/usr/bin/env python3
"""Smíðar macOS-uppsetningarpakka (.pkg) úr möppunni uppsetning/, án Apple-tóla.

Notkun: python3 tools/smida_pkg.py uppsetning utgafa/hyph_is_IS.dic Islensk-ordskipting-InDesign-X.pkg

Pakkinn er xar-safn með Distribution, Resources/ og ordskipting.pkg/ (PackageInfo og
Scripts). Scripts er gzip-þjappað cpio (odc) með postinstall, dictionary/ og scripts/.
Engin Payload: allt er sett upp með postinstall.
"""
import gzip, hashlib, io, os, struct, sys, zlib
from datetime import datetime, timezone
from xml.sax.saxutils import escape


def cpio_odc(root, extra):
    """root: mappa; extra: {afstæð slóð: bæti} sem bætast við (t.d. orðskiptiskráin)."""
    items = {}
    for d, dirs, files in os.walk(root):
        dirs.sort()
        rel = os.path.relpath(d, root)
        items["." if rel == "." else "./" + rel] = None
        for f in sorted(files):
            if f.startswith("."):
                continue
            p = os.path.join(d, f)
            r = "./" + os.path.relpath(p, root)
            items[r] = open(p, "rb").read()
    for r, data in extra.items():
        items["./" + r] = data
    out = io.BytesIO()
    ino = 1
    for name in sorted(items, key=lambda n: (n != ".", n)):
        data = items[name]
        if data is None:
            mode, data = 0o040755, b""
        elif name in ("./postinstall", "./preinstall"):
            mode = 0o100755
        else:
            mode = 0o100644
        nb = name.encode("utf-8") + b"\0"
        hdr = b"070707" + b"%06o%06o%06o%06o%06o%06o%06o%011o%06o%011o" % (
            0, ino, mode, 0, 0, 1, 0, 0, len(nb), len(data))
        out.write(hdr + nb + data)
        ino += 1
    nb = b"TRAILER!!!\0"
    out.write(b"070707" + b"%06o%06o%06o%06o%06o%06o%06o%011o%06o%011o" % (
        0, 0, 0, 0, 0, 1, 0, 0, len(nb), 0) + nb)
    return gzip.compress(out.getvalue(), 9, mtime=0)


def xar(entries):
    """entries: listi af (slóð, bæti, þjappa?) — möppur verða til út frá slóðunum."""
    heap = io.BytesIO()
    heap.write(b"\0" * 20)  # pláss fyrir sha1 af TOC
    tree = {}
    fid = [0]

    def nid():
        fid[0] += 1
        return fid[0]

    for path, data, compress in entries:
        stored = zlib.compress(data, 9) if compress else data
        off = heap.tell()
        heap.write(stored)
        node = tree
        parts = path.split("/")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = (data, stored, off, compress)

    def owner(mode):
        return (f"<mode>{mode}</mode><uid>0</uid><gid>0</gid>"
                f"<user>root</user><group>wheel</group>")

    def render(node):
        s = ""
        for name, v in node.items():
            if isinstance(v, dict):
                s += (f'<file id="{nid()}"><type>directory</type><name>{escape(name)}</name>'
                      + owner("0755") + render(v) + "</file>")
            else:
                data, stored, off, comp = v
                enc = "application/x-gzip" if comp else "application/octet-stream"
                s += (f'<file id="{nid()}"><data><length>{len(stored)}</length>'
                      f"<offset>{off}</offset><size>{len(data)}</size>"
                      f'<encoding style="{enc}"/>'
                      f'<extracted-checksum style="sha1">{hashlib.sha1(data).hexdigest()}</extracted-checksum>'
                      f'<archived-checksum style="sha1">{hashlib.sha1(stored).hexdigest()}</archived-checksum>'
                      f"</data><type>file</type><name>{escape(name)}</name>" + owner("0644") + "</file>")
        return s

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    toc = ('<?xml version="1.0" encoding="UTF-8"?>\n<xar><toc>'
           f"<creation-time>{now}</creation-time>"
           '<checksum style="sha1"><offset>0</offset><size>20</size></checksum>'
           + render(tree) + "</toc></xar>").encode("utf-8")
    ctoc = zlib.compress(toc, 9)
    h = heap.getvalue()
    h = hashlib.sha1(ctoc).digest() + h[20:]
    header = b"xar!" + struct.pack(">HHQQI", 28, 1, len(ctoc), len(toc), 1)
    return header + ctoc + h


def main():
    src, hyph, out = sys.argv[1:4]
    rd = lambda p: open(os.path.join(src, p), "rb").read()
    scripts = cpio_odc(os.path.join(src, "scripts"),
                       {"dictionary/is_IS/hyph_is_IS.dic": open(hyph, "rb").read()})
    entries = [
        ("ordskipting.pkg/PackageInfo", rd("PackageInfo"), True),
        ("ordskipting.pkg/Scripts", scripts, False),
        ("Resources/conclusion.html", rd("Resources/conclusion.html"), False),
        ("Resources/welcome.html", rd("Resources/welcome.html"), False),
        ("Distribution", rd("Distribution"), True),
    ]
    open(out, "wb").write(xar(entries))
    print(out, os.path.getsize(out), "bæti")


if __name__ == "__main__":
    main()
