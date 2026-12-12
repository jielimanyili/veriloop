# Requirements Specification: Protocol Emulator ASIC Competition (Jane Street / Tiny Tapeout)

## 1. Objective
Design an **open-source, general-purpose protocol emulator ASIC**: a small, reprogrammable chip (e.g., tiny CPU with pin-oriented, cycle-accurate instruction set) that implements hardware protocols in firmware ("bit-banging") rather than fixed logic. It must support new protocols *after* fabrication, within timing and I/O constraints. Selected designs are fabricated on a Tiny Tapeout shuttle.

## 2. Hard Constraints

| Item | Requirement |
|---|---|
| Process | IHP 130nm CMOS5L via Tiny Tapeout |
| Template | Tiny Tapeout IHP Verilog template (main branch now targets CMOS5L; the `cmos5l` branch is no longer needed) |
| Tile size | `info.yaml` set to **8x4** (32 tiles), confirmed for March 2027 shuttle; sizes are final |
| Area | Max 8x4 tiles; smaller allowed, but each winner occupies a full 8x4 slot, so larger use of area is favored |
| Tile geometry / budget | ~202 µm × 155 µm per tile → ~1.0 mm² nominal; ~1K logic cells per tile (rough estimate) |
| Pins | 24 digital pins: 8 inputs, 8 outputs, 8 bidirectional, plus clock and reset (`rst_n`). No analog pads |
| Analog/mixed-signal | Allowed inside the design (e.g., PLL) if it passes precheck |
| Supply | 1.2 V only (8x4 tiles); demo-board I/O is 3.3 V |
| I/O speed (estimates, not measured; no CMOS5L silicon yet) | ~10 ns round trip through pads and mux; max output frequency ~66 MHz |
| Clock | No fixed target; must close timing after place-and-route. Demo board RP2350 generates clock; 60 MHz confirmed OK. Measured 60 MHz, 50% duty, jitter below measurable, +92 ppm on the measured board (crystal-dependent); mux/pads add a few ns jitter on outputs. Dedicated oscillator may drive the clock pin if tight accuracy is needed (e.g., ±100 ppm for 10BASE-T) |
| Reset | Must use `rst_n` to reach a known state (flops don't start at 0). Design loses state when deselected → program must be reloaded after reselection |
| SDC | Custom SDC allowed via `PNR_SDC_FILE` and `SIGNOFF_SDC_FILE` in `src/config.json`; replaces defaults entirely (must define clocks and I/O constraints); affects only internal timing, not mux/pads |
| SRAM macros | IHP SRAM macros allowed, multiple allowed, no limit beyond area; must pass TT precheck. Must use TT's `ExtendPowerStripes` step (custom `pdn_cfg.tcl` OK but still needs it); do not edit only the LEF; verify LVS matches and the IR-drop report shows all VPWR/VGND shapes connected |
| Magic DRC | Errors inside SRAM macro are acceptable (precheck/sign-off uses KLayout DRC); Magic DRC may be non-fatal if all markers are inside the macro |
| Flow | Must use the Tiny Tapeout flow. If GitHub Actions' 6-hour limit is hit, run locally and submit via TT's custom GDS action (latest ttihp27a release; must still pass precheck) |
| Open source | Submission must be open source |
| External parts | Allowed (pull-ups, transceivers, level shifters on a Pmod); must be documented |
| Program loading | Part of the design; demo-board microcontroller is the natural host, but any documented host works |

## 3. Functional Requirements

**Core**
- Reprogrammable after fabrication to support protocols not originally designed for. Need not be a CPU (eFPGA, multiple engines sharing a pipeline, etc. allowed).
- Baseline protocols: **UART, SPI, I2C**.
- Suggested target settings (not fixed requirements): common UART baud rates, SPI modes 0–3, I2C at 100 kHz and 400 kHz. No fixed speed requirements.

**Stretch / plus**
- Low-speed USB and 10 Mbit Ethernet (more on-chip protocol work — line coding, CRC, clock recovery — is better).
- Other protocols suggested: JTAG, SWD, PS/2, CAN bus.
- Concurrent protocols, and both controller and target roles: a plus, not required.
- Demonstrating anything else the architecture enables.
- Test on an FPGA before the ASIC flow (suggested).

**Verification (encouraged)**
- Formal methods, random constrained tests, AI-assisted verification; gate-level simulation strongly recommended. Hardcaml is used by Jane Street, but language choice is open (Verilog template is the baseline).

## 4. Submission Requirements
- Link to a **public repository** containing:
  - RTL
  - Tests (cocotb tests that run on open-source tools are helpful but not required)
  - Passing GDS/precheck from the Tiny Tapeout flow (clean run + precheck; no extra sign-off required)
  - Documentation of architecture and instruction set
  - Assembler/toolchain (or bitstream flow) with example programs for supported protocols
  - Write-up of the verification approach (including any custom tools used)
  - AI-tool usage description, if AI was used
  - Documentation of any external board/Pmod needs
- Video/demo: optional.
- One entry per team; no team size limit. Repo may stay private until submission.
- The final submission form will be added closer to the deadline.

## 5. Judging Criteria
No fixed weighting. Stated, roughly in order:
1. **Flexibility** (main factor): can it be reprogrammed to support protocols it wasn't designed for?
2. Which protocols are demonstrated.
3. Unique capabilities the architecture enables.
4. How it was designed and verified (novel approaches to design and verification methodology are of particular interest).
5. **Write-up quality** (weighed heavily): readability and clarity in explaining new techniques or flows.

Also noted: favor designs that make good use of the full 8x4 area, and "most novel designs" are the ones funded. Fewer protocols with strong architecture and verification can be competitive.

## 6. Deadlines and Logistics
- **Submission deadline:** 11:59pm AoE, **January 18, 2027**.
- Selected designs announced: early February 2027 (target).
- Tapeout: **March 2027 CMOS5L shuttle** (subject to foundry schedule); ~**4 designs** planned.
- Post-deadline: small non-functional fixes with winners (e.g., re-hardening for a newer flow).
- Prize: Fabrication paid by Jane Street; winners receive a fabricated chip mounted on a Tiny Tapeout demo board.
- Sign-up form: for updates only, not a commitment; no confirmation email is sent.
- Eligibility: students and professionals; solo or team.
- Contact: asic-competition@janestreet.com; Tiny Tapeout Discord has a competitions channel. Designs cannot be reviewed before the deadline, but specific questions may be emailed.
- Shipping: Tiny Tapeout ships worldwide (email if unsure).
- AI tools permitted (describe usage in write-up).
- Challenge announced Sep 10, 2026.

## 7. Open Questions / Ambiguities
- **Judging weights:** None specified; the relative importance of protocols vs. architecture vs. verification vs. write-up is unclear.
- **"Novelty"** is the funding criterion but is undefined.
- **Area utilization:** "Favor designs that make the most of the area" gives no minimum or metric.
- **I/O and timing numbers** (10 ns round trip, ~66 MHz) are estimates; no silicon exists.
- **Clock accuracy:** Board clock is crystal-dependent (+92 ppm measured); 10BASE-T needs ±100 ppm, which may need an external oscillator.
- **Pin allocation:** Which of the 24 pins/clock are usable for the protocols, and whether the demo-board host consumes some, is not specified.
- **Program loading mechanism and host interface:** Left to the designer; no required interface.
- **Protocol demonstration:** How demonstration is evidenced (simulation vs. silicon vs. FPGA) and the minimum conformance level for UART/SPI/I2C are unspecified.
- **Stretch goal scope:** "Low-speed USB" and "10 Mbit Ethernet" lack any definition of required completeness (e.g., a transmit-only path vs. full stack).
- **Hardcaml:** Encouraged but not required; the template is Verilog, and how generated RTL fits into the flow is unspecified.
- **Gate-level simulation:** "Strongly recommended" but not required.
- **Number of tiles in the shuttle schedule:** "Subject to foundry schedule" — the risk of slipping beyond March 2027 is unquantified.
- **Date inconsistency:** The article is dated Sep 10, 2026 but refers to a "Latest update" with confirmed 8x4 tiles; the update's own date is not given.
- **SRAM:** The area/power budget for SRAM macros isn't given (only that it must fit and pass precheck).
- **Prize:** Nothing beyond fabrication and a dev board is stated (no cash prize).