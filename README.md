# WTC 2000: Explore What Was Lost

A free, walkable 1:1 recreation of the World Trade Center complex in New York as it stood around the year 2000. Walk the plaza, the lobbies, the hotel and the top floors in your browser, alone or with up to 7 friends. Made as a tribute, for everyone who never had the chance to visit.

![The skyline](docs/pictures/overview.webp)
![The plaza](docs/pictures/plaza.webp)
![The plaza at Christmas](docs/pictures/christmas.webp)

*Pictures from the Windows version. The browser game shows the same place with simpler light.*

## Play it on your computer
You need [Node.js](https://nodejs.org) 20 or newer and a computer with a keyboard and mouse.

```
cd source/web
npm install
node server.mjs --open
```

Your browser opens the game at `http://localhost:8123`. Add `--lan` so that others on your home network can join.

| Key | Action |
|---|---|
| W A S D + mouse | Walk and look |
| Shift / Space | Faster / jump |
| V | Fly through everything, on or off |
| C | See yourself |
| B | Summer or Christmas with snow |
| N | Sunrise, day, sunset, night |
| T | Chat in a room |
| E or click | Press the elevator button you aim at |
| Esc | Menu: room code, invite link, time, music, graphics |

**Music:** no songs are included. Put your own files in `source/Music` (see the note there). Without them, an original piano piece plays.

## What is in here
| Folder | Contents |
|---|---|
| `source/web` | The complete browser game: code (`src`), models, pictures, sounds (`public`) and the room server |
| `source/blender` | `wtc_parts.blend` (all building models) and the Python scripts that made them |
| `source/layout.py` | The measured site plan, in feet |
| `source/export` | Positions, lights, seats and crowd data |
| `source/unreal` | C++ code, settings and import scripts of the Windows version (Unreal Engine 5.4) |
| `source/tools` | Makers of textures, sounds, city data and test walks |
| `docs` | Dimensions with confidence levels, and all sources |

## Change it
- **Game code:** edit `source/web/src`, then `npm run build` in `source/web`.
- **Models:** edit `source/blender/wtc_parts.blend` in Blender 5.x, then
  `blender -b source/blender/wtc_parts.blend -P source/blender/export_web.py -- source/web/public`
- **Room tests:** `node test_rooms.mjs` in `source/web`.

**Limits, so you know before you start**
- Pictures of the scanned furniture are not packed in the `.blend`, so those surfaces look plain or pink in Blender. The browser game has its own copies and looks right.
- `build_exterior.py` and the Unreal project cannot be rebuilt from this repository alone: they also need the large FBX, texture and scan files, which are not included. The Windows version is therefore here for reading and reuse, not ready to build.

## Help improve it
Fork the repository, make your change in your fork and open a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md). Better sources, plans and dated photos are as welcome as code.

## Accuracy
Tower geometry comes from public NIST and FEMA reports. Every size in `docs/DIMENSIONS.md` is marked **A** (stated in a report), **B** (traced or measured from pictures) or **C** (estimate). Many interiors are estimates.

## Licence
Code and original assets: [MIT](LICENSE). Third-party parts keep their own licences, and artworks and brand names are not covered: see [NOTICE.md](NOTICE.md).

Not affiliated with the Port Authority, the 9/11 Memorial & Museum, Marriott or any other company or institution shown.
