# Helper dimensions
A = stated or drawn in a report. B = measured from a map or photo. C = estimate.

## Borders, WTC 5 (`helper/wtc5/build_borders.py`)
| Item | Value | Conf. | Reason |
|---|---|---|---|
| Column grid, first line from the edge | 30 ft, 15 ft | A | H1 |
| Stair core beside the shop | 256-301 ft east, 75-105 ft south of the NW corner | B | H1 |
| Shop is unit 86, corner of Church and Vesey | | A- | H3, H6 |
| Shop glass on the outer column line | | B | H6 |
| West and south walls | 301 ft east, 145 ft south | C | Core face; end of the block on H3 |
| Opening, escalators | about 20 ft wide, along Church St; up escalator climbs north | B | H2 and H6 agree |
| Opening length | 67 ft | C | H2 plus 30 degree escalators |
| Plaza floor to mezzanine | 17 ft | C | Scaled on people in H6 |
| Mezzanine ceiling | 11 ft | C | Lift door in H2 |
| Arched windows | sill at floor, crown 9.4 ft | C | H2, H6 |
| Red beam, green beam, grey duct, mural, tube lamps | | B look, C size | H2 |
| Whole plaza floor, cash desk, shelves, cafe tables, floor finishes | | C | Not visible in any photo found |
| NOT modelled | Concourse unit 73, stairs, 5 WTC office lobby | | No interior photo found |

## Interiors of 5, 6 and 4 WTC, complete floors (`build_wtc5.py`, `build_wtc6.py`, `build_wtc4.py`)
| Item | Value | Conf. | Why |
|---|---|---|---|
| Glass line | on the outer columns, 15 ft inside the outline | A for 5 WTC, C for 4 and 6 | H1; same type of building |
| 5 WTC: which shop is where, halls, escalators | | B | H3, read by eye, about 5 to 10 ft |
| 5 WTC: exact shop walls | | C | Set on the column grid |
| 4 WTC: lobby, passage, Church/Liberty hall, Gemelli, Xando Cosi, unit 80 | | B place, C walls | H3 |
| 4 WTC: use of unit 80 | news and gifts | C | Number has no name on H3; invented, neutral name |
| 4 WTC lobby finishes | | A look, C sizes | H12. The same finish is used in the halls of 5 and 6 WTC: C |
| Trading floor | 208.7 x 127 ft = 26,505 sq ft (south wall kept inside the building outline), 90 ft above the plaza, 24 ft high | B- area and floor, C the rest | H13; heights divided from the 118 ft building height |
| 8 rings, booths, quote boards, entrance | | C | Type from H15. Prices on the screens are random, not real |
| 6 WTC south hall with escalator and lifts | | B place, C sizes | H3 |
| 6 WTC all other rooms | lobby, cashier hall, entry office, specialists' office, examination room, conference room | C | Invented from the building's known use |
| Hall height 14 ft, shops 11 to 12 ft, offices 10.5 ft | | C | |
| All furniture, notices, screens, pictures | | C | Usual US types of about 1995 to 2000. Some free scanned chairs are older or home-like styles. Book titles are invented ones that come with the free set |
| People | | C | Invented scenery, not real persons. Traders wear suits or shirts; the coloured trading jackets are missing |

## Signs
Pylon 4.2 x 13.5 x 1.2 ft (C, proportion from H7). Overhead board 16 x 3 ft (C). Map stand (C, form invented; map content from H3).
Plaza map is drawn from `source/layout.py`; Concourse map positions are read off H3 by eye. Shop numbers were hard to read; each number occurs once, which supports the reading.

## Plaza (`helper/plaza/measure.py`)
Camera of H9 solved from the fountain, lamps and tower corners; average error 11 pixels, roughly 3 to 4 ft on the ground.
| Item | Value | Conf. |
|---|---|---|
| Two bench rings | 74 and 86 ft from the fountain centre, every 10 degrees | B where visible (17 of 36), C elsewhere |
| Flower tubs between them | 80 ft, every 10 degrees | B / C as above |
| Stage front edge | x 23-28, y 73-121 ft | B |
| Stage depth, roof, chairs, banner art | | C |

## Open question for WTC Rebuild
H6 shows the Borders doors level with the pavement. H3 calls that floor "Plaza Level". The project has the plaza at 22 ft and Church Street at 18 ft (18 is an estimate). One of the two needs changing at that corner.
