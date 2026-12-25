# Sources
Baseline date: **about 2000** (after the 1999-2000 plaza refurbishment, before 11 Sept 2001). Accessed 2026-12-23.

| ID | Source | Used for |
|---|---|---|
| S1 | NIST NCSTAR 1-1 (2005), ch. 2, Figs 2-1 to 2-4, 2-8, 2-9, 2-20, 2-21. https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-1.pdf | Tower geometry, floor heights, facade, tree panels, WTC 7 |
| S2 | NIST NCSTAR 1-2A (2005), ch. 1-3. https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-2a.pdf | Elevations 329 ft 3 in, 350 ft 3 in, 363 ft; core size |
| S3 | FEMA 403 (2002) ch. 1, Fig 1-1 site map, Fig 1-9A aerial photo. https://www.fema.gov/pdf/library/fema403_ch1.pdf | Site plan, footprints, plaza features, storey counts |
| S4 | FEMA 403 ch. 3 (WTC 3). https://www.fema.gov/pdf/library/fema403_ch3.pdf | Hotel size, storey height, elevations |
| S5 | FEMA 403 ch. 4 (WTC 4, 5, 6), Fig 4-1. https://www.fema.gov/pdf/library/fema403_ch4.pdf | WTC 5 plan shape, 30 ft grid |
| S6 | FEMA 403 ch. 5 (WTC 7). https://www.fema.gov/pdf/library/fema403_ch5.pdf | Bridges to WTC 7, granite facade |
| S7 | Skyscraper Museum, WTC architecture page (read as a search extract only, page not opened). https://old.skyscraper.org/EXHIBITIONS/WTC_MONUMENT/CONTENT/html/main_architecture.html | 18 in clad columns, 22 in windows |
| S8 | NIST NCSTAR 1-7 (2005), ch. 2, Figs 2-4, 2-5, Table 2-2; Figs 8-1, 8-2 (photos by John Labriola, studied only). https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-7.pdf | Lobby plans of both towers, mezzanine voids, escalators, railings, planters |
| S9 | Plaza photos by Charlie Brewer (public domain, before Sept 2001) and Mandy (CC BY 2.0): https://commons.wikimedia.org/wiki/File:Austin_Tobin_Plaza_1WTC_Sphere.jpg , https://commons.wikimedia.org/wiki/File:North_Tower_and_6_World_Trade_Center_from_WTC_Plaza.jpg , https://commons.wikimedia.org/wiki/File:5_World_Trade_Center_from_WTC_Plaza.jpg . Also K. Raschke 1998 and zombieite 1995 (CC BY 2.0) | Grey and pink paving, planters, benches, flowers, lamps, low-building arcades, facade tone |
| S10 | Metro Centric, 2 WTC street entrance (CC BY 2.0): https://commons.wikimedia.org/wiki/File:2WTC_South_Tower_entrance.jpg ; Balthazar Korab, Library of Congress LCCN 2021636619, 2021637339, 2021636620, 2021638448 (1976, listed as public domain) | Base column profile, arched bands, joint heights, doors, drum lights; plaza ring measured from 2021637339 with `source/tools/rectify.py` |
| S11 | NIST NCSTAR 1-3E (2005), ch. 8, p. 117. https://nvlpubs.nist.gov/nistpubs/Legacy/NCSTAR/ncstar1-3e.pdf | Facade pieces fit round the column and are one story long; aluminium alloy consistent with AA 3003 |
| S12 | Wikipedia, Austin J. Tobin Plaza (read as a search extract, page not opened). https://en.wikipedia.org/wiki/Austin_J._Tobin_Plaza | 1999 refurbishment: over 40,000 grey and pink granite stones, new benches and planters |
| S25 | Photos of the hotel (Commons, licences in `reference/photos_v05/licences.txt`) | Marriott facade colour, dark and silvery window panes, sign position |
| S26 | Lobby photo, 1996, Mewwiii (CC BY-SA 4.0), Wikimedia Commons | Marriott lobby: two levels, round opening, curved stair, white column, glass and brass rail, stacked-disc lamps, marble with dark insets |
| S27 | FEMA TR-076, plan of the hotel's street level | Positions of the street entrance, stair and lifts |
| S28 | FEMA 403 ch. 3, Figs 3-1 and 3-2 (SOM elevations, 1979) | Hotel: 27 bays, 18 window rows, slot row, street entrance, stepped plaza side |
| S29 | Wikipedia, Marriott World Trade Center. https://en.wikipedia.org/wiki/Marriott_World_Trade_Center | The large skylight looking up at the towers belonged to the plaza-level Greenhouse Cafe; golden sail sculpture in the lobby; Tall Ships Bar on Liberty St |
| S30 | Wikipedia, The Sphere. https://en.wikipedia.org/wiki/The_Sphere ; Commons photos by Heribert Pohl (CC BY-SA 2.0), Imagyst (CC BY-SA 4.0), ChicagoGeek 1979 (public domain) | Sphere: 25 ft high, 17 ft across, cut lines, dark blocks, foot |
| S31 | https://www.waymarking.com/waymarks/WMJ78H_The_Sphere_New_York_City_NY_USA and https://portfolio.panynj.gov/2017/11/29/wtcs-koenig-sphere-back-where-it-belongs/ | The Sphere was designed to turn slowly, once in 24 hours |
| S32 | FEMA 403 ch. 3, Fig 3-4 (structural plan of WTC 3) and text; FEMA 403 ch. 1, Fig 1-9A (overhead photo) | v0.6 hotel: bent plan shape from the 26 ft bays; place next to the towers. The full SOM drawing set was NOT found in public |
| S33 | Photo of the hotel sent by the project owner (Dec 2026) and period photos in `reference/hotel_v06/` | v0.6 hotel outside and entrance, by eye |
| S34 | NYC Open Data, Building Footprints (heights, year built), Borough Boundaries, shoreline. Terms: https://www.nyc.gov/html/data/terms.html | v0.6 city: 1,047,778 outlines, buildings finished after 2000 left out, 67,541 modelled |
| S35 | USGS 3DEP elevation (public domain); US Census TIGER (public domain) | Ground height, water, New Jersey shore |
| S36 | Wikipedia pages of the bridges and large buildings | Tower heights and spans of bridges, WFC heights |
| S37 | WTC architectural drawings, 1 WTC, 1967 onwards, public since 2007: https://911research.wtc7.net/wtc/evidence/plans/index.html (sheets A-A-153, 163 to 166, 173, 176, 177, 180) | v0.7 floor plans, core walls, lifts, stairs, floor heights, raised floor of 107, roof shape. Studied and redrawn, never shipped |
| S38 | Wikipedia, World Trade Center (1973-2001): https://en.wikipedia.org/wiki/World_Trade_Center_(1973%E2%80%932001) ; Windows on the World: https://en.wikipedia.org/wiki/Windows_on_the_World | 107th-floor windows, deck and platform heights, deck features, restaurant history and layout in words |
| S39 | SVA / Milton Glaser archives: https://glaserarchives.org/post/the-world-of-windows-on-the-world | 1996 dining room and bar photos: folded ceiling, tiers, glowing banquettes, ring ceiling, floor pattern |
| S40 | Commons category: https://commons.wikimedia.org/wiki/Category:Top_of_the_World_Trade_Center_Observatories | Deck interior (Jan 2001) and roof platform (1998, 1999): sunken window row, white rails, green globes, blue floor, viewers, benches, beacon, antennas |
| S41 | Commons: "World Trade Center lobby, 08-19-2000", uploader Smurfy, CC BY-SA 3.0 | v0.9 lobby of 1 WTC: white marble walls, high arched windows, lamp rows, desk and turnstile look. Sizes of desks and turnstiles are estimates |
| S42 | SkyscraperCity threads https://www.skyscrapercity.com/threads/the-original-3-world-trade-center-the-vista-marriott-hotel.2297951/ and https://www.skyscrapercity.com/threads/top-of-the-world-observation-deck.2298067/ (pictures posted by members, rights belong to their makers) | Ground-floor plan of the Marriott from the late complex drawings, typical hotel floor, lobby, entrance, bar and cafe photos; deck photos 1996 to 2001. Used in v1.0. Study only, `reference/ssc_hotel`, `reference/ssc_deck`, never shipped |

Also downloaded, not yet used: NCSTAR 1-1A, FEMA 403 ch. 2.

## Rights
- Reports are kept in `reference/` for study only. Some NIST figures are marked "Reproduced with permission of The Port Authority", so none are shipped.
- Photos S9 and S10 are in `reference/photos/` with a licence list, for study only.
- Buildings, plaza objects, their textures and the sounds are original and made by scripts in `source/`. No photos are shipped.
- People and their animations: Microsoft Rocketbox Avatar Library, MIT licence, https://github.com/microsoft/Microsoft-Rocketbox (shrunk and re-exported). Licence text ships with both versions.
- Browser version uses three.js, three-mesh-bvh and ws (MIT), n8ao (CC0), the Draco decoder (Apache 2.0) and Node.js. Texts are in the build's `Licences` folder.
- Songs are not part of this repository. The stand-in piano piece is original.
- The Sphere (Fritz Koenig) is a copyrighted artwork. Since v0.5 the model is a close likeness made from photos: its rights belong to their holders and are not licensed here, see `NOTICE.md`.
- The other plaza sculptures and the hotel sail sculpture are original stand-ins, not copies.
- Plaza rings, banners, signs and map stands (v0.8): made by the interiors part of this project, sources H7, H9, H11 in `SOURCES_INTERIORS.md`. Our own drawings, no photo copied. Banner artwork is invented and the emblem is a simplified stand-in. "World Trade Center", "The Port Authority" and the shop names on the map are trademarks: not licensed here, see `NOTICE.md`. Font on the signs: Hind (SIL Open Font Licence, text in the `Licences` folder).
- "Marriott" is a trademark. The sign uses a plain font, not the real logo.
- The photos in `reference/photos_v05/` are for study only and are not shipped.
- Lobby artworks (v0.9): the real towers held a wood relief by Louise Nevelson and a tapestry after Joan Miro. Ours are own stand-ins of the published size, not copies.
- Voices (v0.9): made by the interiors part of this project with Kokoro-82M (Apache 2.0) and Chatterbox Turbo (MIT). No real person was copied.
- Christmas decoration, winter banners, snow (v0.9): own designs, not copied from a real year.
- 4, 5 and 6 WTC interiors (v1.0): made by the interiors part of this project, sources H1 to H15 in `SOURCES_INTERIORS.md`. Scanned furniture (Poly Haven) and scanned materials (ambientCG) are CC0. Pictures, notices and book covers are own or CC0. Shop names are trademarks: not licensed here, see `NOTICE.md`.
- Observation deck and hotel names (v1.0): "Sbarro", "Nathan's", "Tall Ships Bar & Grill" are trademarks, in plain fonts: not licensed here, see `NOTICE.md`. What stood on the food boards is invented.
- Looked for and NOT found (v1.0): a public floor plan of the 1996 Windows on the World or of the Top of the World deck. Both layouts stay estimates on the known floor outline and core.
- Scanned surfaces (v1.1), all CC0 from ambientCG: Facade001, 006, 018A to 025A (walls of the surrounding buildings), Carpet012, Carpet016, Concrete034, Fabric030, Fabric036, Footsteps004, Leather026, Metal009, Plaster001, Snow006, Terrazzo005, Wood026, Wood051, Wood058. Made ready by `source/tools/scans.py`; which surface uses which scan: `source/tools/looks.py`.
- Surrounding buildings (v1.1): outlines and heights from New York City open data (as before). Facade types, shop fronts, cornices, water tanks and awnings are invented scenery in the right style. Buildings marked as built after 2000 are left out where the data shows it.
- Office prints and boards (v1.1): the framed pictures are our own renders of this model, the wall map comes from our own city model (NYC open data), whiteboard and notice board are drawn by `tools/own_pack.py`. No outside pictures.
- Detailed furniture and concert stage (v1.1): modelled by the interiors part of this project (`common-v2`, `stage-v2`), some parts on CC0 scans (Poly Haven, ambientCG). Sizes are ESTIMATES. "Plaza Summer Concerts 2000" is our own banner text, not a real one.
- Rooms of 4, 5 and 6 WTC, second edition (v1.1): `wtc4-v2`, `wtc5-v2`, `wtc6-v2`, `common-v2b` by the interiors part of this project. CC0 scans and own work, see `SOURCES_INTERIORS.md`. New clutter and fittings are ESTIMATES. "New York Board of Trade" and "Deutsche Bank" on signs are real names: not licensed here, see `NOTICE.md`.
