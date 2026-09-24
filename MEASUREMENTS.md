# Fellow Opus output gear: measurement sheet

Fill in the blanks (mm) and push, or paste the answers in chat.
"Top" = the burr side (the side with the dowel pins), as in the photos.

## What the photos already tell us

| Item                   | Value                                              | Confidence                                                                  |
|------------------------|----------------------------------------------------|-----------------------------------------------------------------------------|
| Tooth form             | straight spur                                      | high                                                                        |
| Tooth count            | 56                                                 | high: counted by image analysis on two photos; please count once to confirm |
| Outside diameter       | ~72.5                                              | low: photo estimate, perspective skews it                                   |
| Module (implied)       | 1.25 (56 × 1.25 = 70 pitch dia, 72.5 tip dia)      | medium, confirmed once A2 is measured                                       |
| Hub-to-ring connection | 3 spokes at ~120°, broken at the ring's inner wall | medium                                                                      |

## Rough cross-section (not to scale)

```
            top (burr side)
                 B2
               ┌─────┐           pins (B5) stick up from two of the 8 pockets (B4)
          ┌────┘     └────┐  B1
          │  hub disk     │
          └──┐         ┌──┘
    spoke ___ \  B6   / ___ spoke        (broken)
   ┌──┐    ┌─────────────────┐    ┌──┐
   │A4│    │                 │    │  │  top collar
 ┌─┘  └─┐  │    ring bore    │  ┌─┘  └─┐
 │ A3   │  │      (A7)       │  │teeth │  tooth band, tip dia A2
 └─┐  ┌─┘  │                 │  └─┐  ┌─┘
   │A5│    │                 │    │  │  bottom collar
   └──┘    └─────────────────┘    └──┘
            bottom (gearbox side)
```

## A. Outer ring (the toothed part)

- A1. Tooth count (please count, mark a starting tooth with a marker): 56
- A2. Outside diameter across tooth tips: 72.25 ... 72.40
  - measure across two opposite teeth; with 56 (even) teeth it's tip-to-tip
- A3. Tooth face width (axial thickness of the toothed band): 12.05
- A4. Top collar: outer diameter 50, height above the tooth band 5.30, height above step 4.35 (re-measured: 4.25), height of step 1.00, outer diameter of step 52.6
- A5. Bottom collar: outer diameter 50, height below the tooth band 8.25, height above step 7.05 (re-measured: 6.95), height of step 1.00, outer diameter of step 52.85
- A6. Overall ring height, top collar face to bottom collar face: 25.1, step to step: 13.95 (re-measured: 13.9)
- A7. Bore inner diameter at top 46, at bottom 46.8
  - if there's an internal step or lip (the lighter grey ring in photo 4): its diameter goes from 46 (top) to 46.4 (bottom) and depth from the top face 5.45 (this is where spokes begin on top side)
- A8. Spoke stubs: width (tangential) wider at top -- roughly 4mm after radius (radius being 1.5) -- and 2.5 at bottom before coming to a rounded end, thickness (axial) thicker nearer the outside (gear side) something like 12 after radius (radius still looking like 1.5, only at bottom, right angle where it meets bore at top), something like 10 where it connects to inner hub, distance from the ring's bottom face to the stub's underside 6 where radius begins, 7 at the spoke proper
- A9. Optional, helps verify tooth geometry: caliper measurement across 7 teeth (jaws touching tooth flanks, spanning 7 teeth): 24.95 (the flanks are slightly arched, so the measured flanks look parallel to each other 7-across at their tips and 6-across as a whole (measuring 21.3))

## B. Inner hub

- B1. Main disk: diameter 26.75, thickness 13.8 flat-to-flat, about 6 widest band
- B2. Top boss (around the center hole): diameter 10, height above the disk 5.15
- B3. Center hole diameter 6.5 at the hex end, 6.1 at the boss end; bolt shank 5.95 (a bit loose, not an issue)
  - bottom recess (looks hex-ish in photo 6): shape hex, across flats 9.90, depth 4.55
  - does the bolt head sit in it? Yes
- B4. The 8 pockets on top: diameter 5.15, depth 6.55, ~~center-to-center~~ opposite-to-opposite distance between two opposite pockets 24.05
- B5. Dowel pins: diameter 5.00, length 8.00 sticking out above the top face 2.70 (sticking out above flat face of burr 3.90)
  - which pockets are they in (e.g. "opposite each other", "3 pockets apart")? opposite each other
  - pressed into small holes at the bottom of the pockets? ignore, probably injection molding artefacts
- B6. Lower flared/conical section: diameter at its widest 26.75, height something like 8, can't measure precisely; flat bottom face ~13 dia with a smooth transition from the cone
- B7. Overall hub height (boss top to lowest point): 18.8

## C. How the hub and ring sit together (most important for the rebuild)

- C1. If you can hold the broken pieces in their original position: distance from the ring's bottom face to the hub's top disk face 
  (positive if the hub face is above the ring's bottom face) Best I can tell, the ring's top face is coplanar with the hub top disk face (the face with dowel holes)
- C2. Is the hub centered on the ring axis with no offset? (it should be; just confirm nothing looks asymmetric) Yes

## D. Surroundings

- D1. Mating gear (pinion) tooth count  , outside diameter  -- can get to later
- D2. What the collars ride on/in (bushing, bearing, a housing bore)? two bearings, one on each collar
- D3. Burr underside: does it have two holes the dowel pins go into? Yes, hole spacing 24.05 opposite-to-opposite

## E. Printing

- Printer type & nozzle: Not sure yet
- Materials available: Not sure yet

## F. Fixes to original design

- The grinder has received criticism for excessive grind retention. Looking at the spokes that are rounded on the bottom but flat on top, I think I can see where the problem may come from. Maybe we can fix that?
