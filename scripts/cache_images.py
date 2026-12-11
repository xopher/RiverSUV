#!/usr/bin/env python3
"""Cache the RiverSUV catalog photos locally for reliable GitHub Pages delivery.

Use only photographs you own or have permission to reproduce on a public site.
Outputs assets/vehicles/<model>.webp; rewrites successful entries in index.html.
Failed downloads retain their existing URL and appear in IMAGE_STATUS.md.
"""
from __future__ import annotations
import io
import json
import re
import os
import time
import pathlib
import urllib.parse
import urllib.request
from PIL import Image, ImageOps, UnidentifiedImageError

ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"
ASSETS = ROOT / "assets" / "vehicles"
REPORT = ROOT / "IMAGE_STATUS.md"
RE = re.compile(r"(const VEHICLES = )(\[[^\n]*\])(;)")
SOURCE = ROOT / "image_sources.json"

def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")

def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; RiverSUVImageCache/1.0)",
        "Accept": "image/avif,image/webp,image/png,image/jpeg,image/*;q=0.8",
        "Accept-Encoding": "identity",
    })
    with urllib.request.urlopen(req, timeout=24) as resp:
        mime = resp.headers.get("Content-Type", "")
        data = resp.read(12_000_001)
        if len(data) > 12_000_000:
            raise RuntimeError("image exceeds 12 MB")
        if "html" in mime or "json" in mime:
            raise RuntimeError(f"not an image: {mime}")
        return data

def save_image(data: bytes, path: pathlib.Path):
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        if im.width < 300 or im.height < 180:
            raise RuntimeError(f"image too small ({im.width}x{im.height})")
        im = ImageOps.exif_transpose(im)
        if "A" in im.getbands():
            alpha=im.convert("RGBA")
            white=Image.new("RGBA", alpha.size, (255,255,255,255))
            white.alpha_composite(alpha)
            im=white.convert("RGB")
        else:
            im=im.convert("RGB")
        im.thumbnail((1350, 1050), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        im.save(buffer, "WEBP", quality=85, method=5)
        path.write_bytes(buffer.getvalue())
        return f"{im.width}x{im.height}, {len(buffer.getvalue())//1024} KB"

def main():
    content=HTML.read_text(encoding="utf-8")
    match=RE.search(content)
    if not match:
        raise RuntimeError("could not locate one-line VEHICLES catalog in index.html")
    cars=json.loads(match.group(2))
    if len(cars)!=41:
        raise RuntimeError(f"expected 41 vehicles; found {len(cars)}")
    ASSETS.mkdir(parents=True, exist_ok=True)
    source_map=json.loads(SOURCE.read_text()) if SOURCE.exists() else {}
    results=[]
    changed=False
    for i,(name,url) in enumerate(cars):
        key=slugify(name)
        path=ASSETS/(key+".webp")
        local="assets/vehicles/"+key+".webp"
        original=source_map.get(name, url if url.startswith("http") else None)
        if original:
            source_map[name]=original
        if path.exists() and path.stat().st_size > 1024:
            cars[i][1]=local
            results.append((name,"OK","Already local"))
            continue
        if not original:
            results.append((name,"MISSING","No source URL"))
            continue
        tries=[original,
            "https://images.weserv.nl/?url="+urllib.parse.quote(original, safe="")+"&output=jpg"]
        reason=""
        for candidate in tries:
            try:
                detail=save_image(fetch(candidate), path)
                cars[i][1]=local
                changed=True
                results.append((name,"OK",detail))
                print(f"OK {i+1:02d}/41 {name}: {detail}", flush=True)
                break
            except Exception as exc:
                reason=str(exc).replace("|","/")[:140]
                time.sleep(.15)
        else:
            results.append((name,"FAILED",reason))
            print(f"FAILED {i+1:02d}/41 {name}: {reason}", flush=True)
    SOURCE.write_text(json.dumps(source_map,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    output=content[:match.start(2)]+json.dumps(cars,ensure_ascii=False,separators=(",",":"))+content[match.end(2):]
    if output!=content:
        HTML.write_text(output,encoding="utf-8")
    lines=["# Vehicle image cache status","",
       "These photos are copied into the repository when accessible. **Review usage rights before public redistribution.**",
       "Vehicles marked FAILED remain linked to their external sources and may not display reliably.","",
       "| Vehicle | Status | Detail |","|---|---|---|"]
    lines += [f"| {n} | {status} | {detail} |" for n,status,detail in results]
    lines += ["",f"Local files available: **{sum(x[1]=='OK' for x in results)} / 41**",""]
    REPORT.write_text("\n".join(lines),encoding="utf-8")
    print(f"Local cache: {sum(x[1]=='OK' for x in results)} / {len(results)}",flush=True)

if __name__=="__main__":
    main()
