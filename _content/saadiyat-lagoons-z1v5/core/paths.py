"""Every folder the project uses, relative to the project root, so it runs from any location. Pure Python."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = lambda *a: os.path.join(ROOT, *a)
ASSETS = p('assets')            # textures/, models/, hdris/ (CC0 downloads), generated/ (made by the scripts), calacatta_veins.jpg
GENERATED = p('assets', 'generated')
BLEND = p('blend')              # every .blend file
CACHE = p('cache')              # light pre-calculation arrays; safe to delete
RENDERS = p('renders')          # numbered PNG frames; safe to delete once the film is encoded
OUT = p('out')                  # finished films, contact sheets, stills
REFS = p('refs')                # Aldar brochure pages and plans (reference only)
BRAND = p('brand')


def ensure(*d):
    for q in d: os.makedirs(q, exist_ok=True)
