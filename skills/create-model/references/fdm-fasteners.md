# Fasteners for FDM parts

Pick the actual screw, nut, or insert before sizing its printed feature. A through hole, a nut pocket, an insert bore, and a pilot hole are different features even when they take the same screw size. Dimensions here are in millimetres.

| Job | Model |
| --- | --- |
| Screw passes through | A round bore with room for the shank. Start from ISO 273 medium clearance for metric hardware. For a flush socket head use a counterbore; for a flat head use the actual screw's countersink angle and head diameter. |
| Parts come apart repeatedly | Use a metal nut or heat-set insert. Give a captive nut a hex pocket with insertion access and a separate through bore. |
| Heat-set insert | Use the insert maker's bore diameter, engagement depth, and minimum surrounding wall for that exact series and length. Leave space below a blind insert for displaced plastic and check that the screw won't bottom out. |
| Screw forms threads in plastic | Use the screw maker's pilot and boss guidance. Neither the through-hole diameter nor the tap-drill size is a substitute. |

## Metric starting dimensions

These are standard dimensions, not printer compensation. Verify socket heads, nuts, and inserts against the hardware being used.

| Thread | ISO 273 medium bore ⌀ | ISO 4762 socket head ⌀ × height | ISO 4032 nut across flats × max height |
| --- | ---: | ---: | ---: |
| M3 | 3.4 | 5.5 × 3 | 5.5 × 2.4 |
| M4 | 4.5 | 7 × 4 | 7 × 3.2 |
| M5 | 5.5 | 8.5 × 5 | 8 × 4.7 |
| M6 | 6.6 | 10 × 6 | 10 × 5.2 |

Head and nut sizes describe the hardware, not the pockets. Leave assembly room on the diameter or across flats and enough depth for the head or nut to seat. Check taller lock nuts and oversized heads separately. Insert bores are not standardized by thread size: for example, a 4.5 mm M4 through hole is not the 5.7 mm bore specified for the CNC Kitchen M4 × 8.1 insert.

## Model for the printed orientation

- Prefer a bore parallel to the build Z axis when roundness matters. A small bed-side chamfer can keep first-layer spread out of the opening. If a round hole must print horizontally, consider a teardrop roof pointing up in the exported print orientation; keep the round portion large enough for the hardware.
- Give an insert boss enough material around the bore to meet the maker's wall guidance. Use enough perimeters to make that ring solid, and tie a loaded boss into the part rather than relying on a thin freestanding wall. The hardware dimensions do not establish load capacity.
- Record the hardware size or part number and the modeled bore, recess, or boss dimensions in the device design. Put hardware to buy and installation notes in `printing-suggestions.md`.

Sources: [GitHub Awesome Copilot: Fasteners and Threads](https://github.com/github/awesome-copilot/blob/main/skills/3d-printing/references/fasteners-and-threads.md) for the standards tables and feature guidance; [CNC Kitchen insert specifications](https://cnckitchen.store/pages/insert-cad-models) for manufacturer-specific insert dimensions.
