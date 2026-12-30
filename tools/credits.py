"""python tools/credits.py [index of ABO names]   -> CREDITS.md and src/data/credits.json
Every outside thing that is in the game: collected from the art scripts, so that nothing is forgotten."""
import glob, json, os, pickle, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = ROOT + "/tools/art/"
IX = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/544605272764/scratchpad/dl/abo/ix.pkl"; NAMES = ROOT + "/tools/scan/names.json"
src = {os.path.basename(f): open(f, encoding="utf8").read() for f in sorted(glob.glob(ART + "*.py"))}; code = "\n".join(re.sub(r"#[^\n\"']*$", "", s, flags=re.M) for s in src.values())
abo = sorted(set(re.findall(r'"(B0[0-9A-Z]{8})"', code))); names = json.load(open(NAMES)) if os.path.exists(NAMES) else {}
if os.path.exists(IX):
    d = pickle.load(open(IX, "rb")); names.update({k: re.sub(r"\s+", " ", d[k]["name"])[:110] for k in abo if k in d}); os.makedirs(os.path.dirname(NAMES), exist_ok=True); json.dump({k: names[k] for k in sorted(names) if k in abo}, open(NAMES, "w"), indent=1, ensure_ascii=False)
ph = sorted(set(re.findall(r'"((?:art|bench|chair|decor|light|plant|planter)\.[a-z0-9-]+)"', code)))
acg = sorted(set(re.findall(r"\b((?:Wood|WoodFloor|Bricks|Fabric|Marble|PaintedPlaster|PaintedWood|Metal|Tiles|PavingStones|Rock|Concrete|Ground|Grass|Leather|Carpet|Moss|Bark|Plastic|Rubber|Rust|Paper|Wallpaper|Facade|Gravel|Snow|Terrazzo|Asphalt|Road|SurfaceImperfections|DiamondPlate)\d{3}[A-Z]?)(?=[_/\"' ])", code)))
PHT = "rock_05 sandstone_cracks forrest_ground_01 forrest_ground_03 bark_brown_02 brown_planks_04 clean_asphalt plaster_grey_04 brown_mud_leaves_01 rocky_trail coast_sand_01 mossy_rock leafy_grass concrete_pavement_02 rock_face_03 aerial_grass_rock".split()
pht = sorted(set(re.findall(r'(?:PolyHaven/|H \+ ")([a-z0-9_]+)[/"]', code)) | {n for n in PHT if n in code}); pic = json.load(open(ART + "paintings.json"))
SI = "1979-91-908 1939-33-17 1980-73-26 1973-42-50 1979-91-605-a 1974-27-4 1979-91-827 1979-91-611 1970-26-4 1979-91-1342 1979-91-682 1979-91-1049 1952-147-2 1970-16-1 1952-166-41 1902-1-963 1967-20-14 1981-65-42".split()
extra = json.load(open(ROOT + "/tools/scan/extra.json")) if os.path.exists(ROOT + "/tools/scan/extra.json") else []       # [{what, by, licence, url}]
L = ["# Credits", "", "2:15 AM. Directed by Yogya Jain.", "", "Most of the house, its people, sounds and code were made for this game. These things come from others. Everything was changed: simplified, recoloured, made older, joined into shared picture sheets. None of these people or institutions endorses this game.", "",
     "## Scanned furniture and objects", "", "**Amazon Berkeley Objects (ABO) dataset**, https://amazon-berkeley-objects.s3.amazonaws.com/index.html, licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Data, images and 3D models: Amazon.com. Dataset: Matthieu Guillaumin, Thomas Dideriksen, Kenan Deng, Himanshu Arora, Arnab Dhua, Xi (Brian) Zhang, Tomas Yago-Vicente (Amazon.com), Jasmine Collins, Shubham Goel, Jitendra Malik (UC Berkeley). Changes: fewer triangles, new colours, wear and dirt, joined picture sheets.", ""]
L += [f"- {k}: {names.get(k, '')}" for k in abo]
L += ["", "**Poly Haven** models, https://polyhaven.com, CC0 1.0 (through the npm package `fitout-assets`): " + ", ".join(ph) + ".", "", "## Surfaces", "", "**ambientCG**, https://ambientcg.com, CC0 1.0: " + ", ".join(acg) + ".", "", "**Poly Haven**, https://polyhaven.com, CC0 1.0: " + ", ".join(pht) + ".", "", "(through the npm packages `aframe-enviropacks` and `com.mavrodiev.asset-library`)", "",
      "## Wallpapers and textiles", "", "Cooper Hewitt, Smithsonian Design Museum, Smithsonian Open Access, CC0. Object numbers: " + ", ".join(SI) + ".", "", "## Paintings on the walls", "", "Smithsonian American Art Museum, Smithsonian Open Access, CC0:", ""]
L += [f"- {v['by']}, *{v['title']}*, {v['date']}" for v in pic.values()]
L += ["", "## People", "", "Bodies, skins, hair and clothes start from **MakeHuman** (CC0: Data Collection AB, Joel Palmius, Jonas Hauquier) and its community packs (CC0: Margaret Toigo, Elvaerwyn, culturalibre, RehmanPolanski, aethelraed, mindfront, wdg), through the npm package `ara3d-data`.", "",
      "## Voices", "", "Prototype voices are made with Piper. The Hindi voice models allow only non-commercial use; they must be replaced by actors before a commercial release.", "", "## Code", "", "three.js (MIT), Vite (MIT), Basis Universal transcoder (Apache 2.0), meshoptimizer (MIT)."]
if extra: L += ["", "## More", ""] + [f"- {e['what']}: {e['by']}, {e['licence']}, {e['url']}" for e in extra]
open(ROOT + "/CREDITS.md", "w", encoding="utf8").write("\n".join(L) + "\n")
json.dump(dict(abo=[names.get(k, k) for k in abo], models=ph, surfaces=acg + pht, si=SI, art=[[v["by"], v["title"], v["date"]] for v in pic.values()], extra=extra), open(ROOT + "/src/data/credits.json", "w"), ensure_ascii=False)
print(len(abo), "ABO,", len(ph), "Poly Haven models,", len(acg), "ambientCG,", len(pht), "Poly Haven textures,", len(pic), "paintings; no name:", [k for k in abo if k not in names])
