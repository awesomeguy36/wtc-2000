# Sources of the interiors, signs and plaza. Accessed 2026-12-23
Photos and maps are for study only and are NOT shipped. "Licence unknown" = treat as copyrighted.

| ID | Source | Licence | Used for |
|---|---|---|---|
| H1 | FEMA 403 ch. 4 (2002), Figs 4-1, 4-4 (after the 1968 structural drawings by Worthington, Skilling, Helle & Jackson) https://www.fema.gov/pdf/library/fema403_ch4.pdf | US government report; the figure's drawings belong to others | WTC 5 plan, 30 ft columns, stair and lift cores |
| H2 | FEMA 403 ch. 4, Fig 4-15 "Unburned bookstore in WTC 5" | US government report | Borders interior: colours, opening, escalators, rails, beams, mural, lamps, cafe windows. Taken after the attacks; only the pre-2001 fit-out is modelled, no damage |
| H3 | "The Mall at the World Trade Center" leaflet, Port Authority. Copy at https://viewing.nyc/vintage-map-shows-layout-of-the-mall-at-the-world-trade-center | Port Authority; copyrighted | Shop units, levels, halls. The site says mid-90s, but it lists Verizon Wireless, a name first used in 2000 |
| H4 | Concourse map about 1989 https://www.flickr.com/photos/allwaysny/2321871087/ | All rights reserved | Lobby of 5 WTC at Concourse level (older layout) |
| H5 | Mall map, late 1990s, found via https://www.pinterest.com/conditioncritic/the-world-trade-center-original/ | Licence unknown | Position of Borders' Concourse unit |
| H6 | Street photo of Borders, Church and Vesey corner https://ca.pinterest.com/pin/borders-bookstore-wtc--491596115586002374/ | Licence unknown | Shop front, arches, doors, banners, heights scaled on people |
| H7 | Sign photos found via the H5 board (overhead signs, red panels, street pylons) | Licence unknown | Sign layout, colours, sizes |
| H8 | "5 World Trade Center" pylon after recovery https://retrologist.com/post/31215494887/ | Copyright of the photographer | Lettering and emblem |
| H9 | Plaza concert from above, World Trade Center Photo Archives https://www.flickr.com/photos/worldtradecenterarchives/49910804866 | All rights reserved | Benches, tubs, banners, stage, all measured. Date not given |
| H10 | Plaza with stage and red pylons https://www.pinterest.com/pin/56224695328259287/ | Licence unknown | Stage, chair block, pylons near the towers |
| H11 | Directional-sign models https://3dwarehouse.sketchup.com/ (search "WTC 5 Plaza Level Interior Directory") | Looked at only | Cross-check of sign wording |
| H12 | "Lobby of 4 World Trade Center", colour photo https://www.reddit.com/r/TwinTowersInPhotos/comments/t2v4ok/ | Licence unknown | Pale stone floor and walls, black runners, dark ceiling with small lamps, warm lit lift opening, black directory |
| H13 | Memoir of a commodities trader https://jj745.substack.com/p/life-before-911-and-after | Copyright of the author | Trading floor on the 8th floor of 4 WTC, 26,500 sq ft, shared from 1977. One person's memory, not checked elsewhere |
| H14 | https://en.wikipedia.org/wiki/4_World_Trade_Center_(1975%E2%80%932001) | CC BY-SA | 4 WTC tenants: Deutsche Bank floors 4 to 6, New York Board of Trade floors 7 to 9 |
| H15 | New York Board of Trade trading floor, stock photos (Alamy B5RC5B, B5M463, B5RNKD) | All rights reserved, study only | Look of the rings: round screen truss on four posts, green steel, phone booths. Undated and very likely the LATER floor used after 2001, so only the type is taken |

Not found: architectural floor plans of WTC 4, 5 or 6 online. Known holders: Archives of Michigan (Yamasaki papers); New-York Historical, Adler & Neilson collection (drawings of 5 and 6 WTC, 1969-73). These would need a request.
Government lease papers for 6 WTC (GSA, LNY15370) are gone from gsa.gov; a web-archive copy exists but every download attempt failed.
Google Images asked for a robot check, so Bing image search was used.
Dropped: tribecacitizen.com "WTC Retail Floor Plans" (they show the 2015 complex, not the original).

No interior photo or plan of the Custom House (6 WTC) was found, only its outline, its use and the south hall with escalator and lift on H3.

## Free assets that may be shipped
| Asset | Licence | Where |
|---|---|---|
| 24 scanned materials, ambientCG.com | CC0 | `helper/lib/mat` (list in `helper/lib/fetch.py`) |
| 38 models and one book set, polyhaven.com | CC0 | `helper/lib/models` |
| 5 more Microsoft Rocketbox people (2 police, 2 security, 1 cook) and 10 more movements | MIT | `helper/people/rocketbox`, licence in `reference/rocketbox/license` |

## Made for this project
Sign, map, mural, banner and book textures: original drawings. The emblem is a simplified stand-in drawn by eye; "World Trade Center", "The Port Authority", "Borders" and shop names are trademarks, so they are not licensed here, see `NOTICE.md`. Font: Hind (SIL OFL, licence in `helper/fonts`).

## Voices v1 (2026-12-24)
`helper/ready/voices-v1`: text written for this project (C). Reference voices: Kokoro-82M, Apache 2.0 (am_michael, am_fenrir, am_onyx, am_puck, am_eric, bm_george, af_kore, af_sarah, af_heart, af_bella, af_nova, bf_emma). Speech: Chatterbox Turbo, MIT. No recording of a real person was used by us.

## Room packages v1 (2026-12-24)
`helper/ready/common-v1`, `wtc5-v1`, `wtc6-v1`, `wtc4-v1`: same sources and licences as the interiors above (H12 to H15 and the free assets table). Lighter copies of the scanned models, textures reduced to 1024 px. New and estimated (C): the closed halls under the escalators and the dark outer skin between windows.

## common-v2 furniture (2026-12-24)
`helper/ready/common-v2`: 38 own models (scripts `helper/lib2/set_a.py`, `set_b.py`, `set_c.py`); every size and look is an estimate (C) from ordinary 1990s furniture, no measured WTC item, no brand names. Surface scans CC0: ambientCG.com and polyhaven.com (list in `helper/lib2/fetch2.py`). One Poly Haven model (CC0): `desk_lamp_arm_01`. Screens, papers and labels: own drawings (`helper/lib2/gfx2.py`).

## stage-v2 (2026-12-24)
`helper/ready/stage-v2`: 20 own models (`helper/lib2/set_s.py`), own prints (`helper/lib2/gfx_stage.py`). Place and direction from H9 (B). Equipment, sizes and all wording invented (C), no sponsors. Surface scans CC0 (ambientCG, Poly Haven).

## common-v2b and rooms v2 (2026-12-24)
`helper/ready/common-v2b`, `wtc4-v2`, `wtc5-v2`, `wtc6-v2`: own models (`helper/lib2/set_d.py`), own pictures for goods, magazines and leaves (`gfx_goods.py`), room surfaces from CC0 scans (ambientCG, Poly Haven) and own patterns (`mats2.py`). Room outlines, tenants and doors as in v1 with the same sources. New clutter, fittings, wear and extra furniture are estimates (C). The remaining v1 pieces keep their licences (CC0).
