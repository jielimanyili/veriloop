# Requirements Specification: Protocol Emulator ASIC Competition

## 1. Objective

Design an open-source, general-purpose **protocol emulator ASIC**: a reprogrammable chip (e.g., a tiny CPU with an ISA for pin I/O, cycle counting, and precise timing) that can implement hardware protocols in firmware rather than fixed logic. The chip must be reprogrammable **after fabrication** to support new protocols within its timing and I/O constraints.

## 2. Hard Constraints

- **Process:** IHP 130nm **CMOS5L** via Tiny Tapeout; start from the Tiny Tapeout IHP Verilog template (main branch targets CMOS5L; `cmos5l` branch no longer needed).
- **Area:** Maximum **8x4 tiles** per design (32 tiles; ~202 µm × 155 µm per tile ≈ **1.0 mm²** nominal; ~**1K logic cells per tile** as a rough budget). Smaller designs allowed but favorites maximize area use. 8x4 confirmed for the March 2027 shuttle; tile sizes final.
- **Pins:** **24 digital pins**: 8 inputs, 8 outputs, 8 bidirectional, plus clock and reset. No analog pads (internal analog/mixed-signal like a PLL is fine if it passes precheck).
- **Supply:** 8x4 tiles get only a **1.2V supply**; 3.3V I/O on the demo board.
- **I/O speed (estimates, not measured):** ~**10 ns** round trip through pads/mux; max output frequency ~**66 MHz**.
- **Clock:** No target frequency; must close timing post-P&R. Demo board RP2350 clock confirmed OK at **60 MHz**.
- **Tooling/flow:** Must use the **Tiny Tapeout flow** (RTL→GDS) and pass **precheck**. Custom GDS flow only permitted via Tiny Tapeout's custom GDS action (use latest **ttihp27a** release) if hitting GitHub Actions' 6-hour limit. Config in `info.yaml` (tile size 8x4); custom SDC via `PNR_SDC_FILE` and `SIGNOFF_SDC_FILE` in `src/config.json` (replaces defaults entirely).
- **Open source:** Submission must be open source.
- **Reset:** Design must use `rst_n` to reach a known state (flops don't start at 0); design is powered down and loses state when deselected—must reload program after reselection.

## 3. Functional Requirements

**Baseline (must support):**
- **UART, SPI, I2C.**
- Reprogrammability after fabrication for new protocols within timing/I/O constraints.
- Include software side: assembler/toolchain (or bitstream flow) and example programs.

**Suggested targets:** Standard settings—common UART baud rates, SPI modes 0–3, I2C at 100 and 400 kHz.

**Stretch goals:**
- Low-speed USB and 10 Mbit Ethernet (more protocol work done on-chip—line coding, CRC, clock recovery—is better).
- Other protocols to consider: JTAG, SWD, PS/2, CAN bus.
- Concurrent protocol operation and/or both controller and target roles (a plus, not required).
- Anything else the architecture enables.

**Architecture is open:** CPU-style is most common but not required (eFPGA, multiple engines sharing a pipeline, etc. acceptable).

**Program loading:** Part of the design; demo-board microcontroller is the natural host, any documented host works.

## 4. Submission Requirements

- Link to a **public repository** containing:
  - RTL
  - Tests
  - **Passing GDS/precheck** from the Tiny Tapeout flow
  - Documentation of architecture and instruction set
  - Assembler or toolchain with example programs
  - Write-up of verification approach (describe tools used; describe AI tool usage if any)
- Video/demo optional but will be viewed if provided.
- Sign-off: clean Tiny Tapeout flow + precheck (no extra sign-off expected; gate-level simulation strongly recommended).
- One entry per team.

## 5. Judging Criteria

No fixed weighting. In stated order of emphasis:
1. **Flexibility** — main criterion: can the chip be reprogrammed for protocols it wasn't designed for?
2. Which protocols are demonstrated.
3. Anything unique the architecture makes possible.
4. How it was designed and verified (a design with fewer protocols but strong architecture/verification can be competitive).
5. **Write-up weighed heavily** — readability and clarity explaining new techniques/flows.

Also noted: favorites favor designs that make the most of the 8x4 area.

## 6. Deadlines and Logistics

- **Deadline:** 11:59pm **AoE (Anywhere on Earth) on January 18th, 2027**.
- **Sign-up:** Via sign-up form (not a commitment; for updates only; no confirmation email). Final submission form to be added to the page closer to the deadline.
- **Selection announced:** early February (target).
- **Tapeout:** ~**four designs** planned, on the **March 2027 CMOS5L shuttle** (subject to foundry schedule); winners receive chip on a Tiny Tapeout demo board after fabrication. Post-deadline, winners work with organizers on small non-functional fixes (e.g., re-hardening for a newer flow).
- **Prize:** Jane Street pays tapeout costs for most novel designs.
- **Teams:** Recommended; no limit on team size; students and professionals welcome.
- **Contact:** asic-competition@janestreet.com; Tiny Tapeout Discord has a competitions channel.
- **Shipping:** Tiny Tapeout ships worldwide.
- **Repo privacy:** May develop privately and make public at submission, or build in public.

## 7. Open Questions / Ambiguities

- **Judging rubric:** "No fixed weighting" leaves relative importance of protocol coverage vs. architecture vs. verification vs. write-up unquantified.
- **"Most novel designs" / "~four designs":** Selection criteria beyond flexibility are qualitative; exact number subject to change ("currently plan to tape out around four").
- **No fixed speed requirements:** Minimum acceptable performance for UART/SPI/I2C and stretch protocols is undefined.
- **I/O timing numbers are estimates:** ~10 ns round trip and ~66 MHz max output are unmeasured (no CMOS5L silicon back yet).
- **Clock accuracy:** Demo board measured at +92 ppm on one board; boards will differ—acceptable tolerance for protocols is not specified (e.g., 10BASE-T needs ±100 ppm, requiring an external oscillator).
- **Program loading mechanism:** Explicitly left to the designer; no required host interface specified.
- **"Passing precheck" details:** Exact precheck criteria referenced only via Tiny Tapeout documentation; consequences of edge-case failures ("Tiny Tapeout will reach out and work out a fix") are undefined.
- **SRAM usage:** Permitted (multiple macros, no count limit beyond area), but exact area tradeoffs and required `ExtendPowerStripes` handling are documented externally; compliance expectations (LVS match, IR-drop report showing all VPWR/VGND connected) are stated but pass thresholds are not.
- **Magic DRC errors inside SRAM macros:** Acceptable if markers are inside the macro and Magic DRC is made non-fatal—boundary conditions not fully specified.
- **Demo board external parts:** Allowed on a Pmod, must be documented, but no constraints on what may be assumed present.
- **Re-harden risk:** Tiny Tapeout "isn't planning" 8x4 changes (pin positions, power grid, floorplan)—not an absolute guarantee.