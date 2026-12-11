# Proteus — Requirements Specification (SPEC)

**Status: FROZEN (Phase 1 gate, signed off 2026-12-11).**
Source: Jane Street "protocol emulator ASIC competition" blog post
(https://blog.janestreet.com/protocol-emulator-asic-competition/), fetched 2026-12-11.
Consolidated by the orchestrator from multi-model extractions; facts verified against
the source. This is the reference for all later phases.

## 1. Objective

Design an **open-source, general-purpose protocol emulator ASIC**: a small chip that
implements hardware protocols in firmware — reading pins, writing pins, counting cycles,
and hitting timing precisely — instead of fixed protocol logic. It **must be
reprogrammable after fabrication** to support new protocols within its timing and I/O
constraints.

## 2. Hard Constraints

### 2.1 Process & flow
- Process: IHP **130nm CMOS5L**, via **Tiny Tapeout**.
- Start from the Tiny Tapeout IHP Verilog template (main branch now targets CMOS5L).
- Set tile size **8x4** in `info.yaml`.
- Must use the Tiny Tapeout flow and pass **precheck**. Precheck/shuttle sign-off use
  **KLayout DRC** (not Magic).
- If the design exceeds GitHub Actions' 6-hour limit, run locally and submit via the
  custom GDS action using the latest **ttihp27a** release.
- Gate-level simulation is strongly recommended (not required).

### 2.2 Area
- Max: **8x4 tiles = 32 tiles** (confirmed for the March 2027 shuttle; tile sizes final).
- ~**202 µm × 155 µm** per tile ≈ **1.0 mm²** nominal.
- Rough budget: ~**1K logic cells per tile** (~32K total), before clock tree/routing.
- SRAM macros allowed (IHP), including multiple; limited only by area + precheck.

### 2.3 Pins / I/O / supply
- **24 digital pins**: 8 input, 8 output, 8 bidirectional, plus clock and reset (`rst_n`).
- No analog pads. Internal analog/mixed-signal (e.g. PLL) OK if it passes precheck.
- Demo board I/O: **3.3V**. Core supply: **1.2V** only.
- I/O: ~**10 ns** round trip through pads/mux; ~**66 MHz** max output (both estimates).

### 2.4 Clock & timing
- No fixed target clock; must close timing post-P&R and meet the chosen protocols.
- Demo board clock from **RP2350**: **60 MHz** confirmed OK (50% duty, low jitter).
- Frequency accuracy ≈ crystal; measured board **+92 ppm**. For **±100 ppm (10BASE-T)**,
  drive the clock pin from a dedicated oscillator.
- Custom SDC allowed via `PNR_SDC_FILE` / `SIGNOFF_SDC_FILE` in `src/config.json`
  (fully replaces defaults; internal timing only, not mux/pads).

### 2.5 Reset & state
- Flops don't start at 0 → use `rst_n` to reach a known state.
- Design is powered down when deselected → reload the program after reselect.

### 2.6 Open source
- Submission must be open source (repo may be private during dev, public at submission).

## 3. Functional Requirements

- **Reprogrammable after fabrication** (flexibility is the whole point). NOT fixed
  UART/SPI/I2C blocks. CPU-style is common, but eFPGA / multi-engine / other is fine.
  References: RP2040 PIO, TI Sitara PRU.
- Include the software side: assembler/toolchain (or bitstream flow) + example programs.
- Program loading is part of the design (any documented host; RP2350 is natural).
- **Baseline:** UART (common bauds), SPI (modes 0-3), I2C (100 & 400 kHz). No fixed speeds.
- **Stretch:** low-speed USB, 10 Mbit Ethernet (10BASE-T). The more line coding / CRC /
  clock recovery the chip does itself, the better.
- **Others:** JTAG, SWD, PS/2, CAN bus.
- **Pluses:** concurrent protocols; controller + target roles; anything novel.
- FPGA testing of RTL before the ASIC flow is encouraged.

## 4. Submission Requirements

Required: public repo link; RTL; tests; passing GDS/precheck.

Also include: architecture + instruction-set documentation; assembler/toolchain +
example programs; verification write-up (incl. tools); description of AI-tool usage
(if any); documentation of external parts/Pmods (if any).

Optional: video/demo. One entry per team. Final submission form posted closer to deadline.

## 5. Judging Criteria (no fixed weighting)

1. **Flexibility** (main): can it be reprogrammed for protocols it wasn't designed for?
2. Protocols demonstrated.
3. Unique capabilities the architecture makes possible.
4. Design & verification methodology.
5. Write-up quality (weighed heavily) — readability, clarity of new techniques/flows.

Fewer protocols + strong architecture/verification can still be competitive. Designs
that use the full 8x4 area are favored. The "most novel designs" win.

## 6. Deadlines & Logistics

- **Deadline: 11:59pm AoE, January 18, 2027** (2027-01-18).
- Winners announced ~early Feb 2027; ~**four** designs taped out.
- **March 2027 CMOS5L** shuttle (subject to foundry schedule).
- Prize: paid tapeout; winners get the chip on a Tiny Tapeout demo board (ships worldwide).
- Contact: asic-competition@janestreet.com. Tiny Tapeout Discord competitions channel.
- Sign-up form = updates only (no commitment, no confirmation email).
- No pre-deadline design review; specific questions by email OK.

## 7. Open Questions

1. Final submission form not yet published (fields/format unknown).
2. Are documentation/toolchain/write-up strictly mandatory, or "please also include"?
3. How will "flexibility" be tested by judges (will they try a new protocol on it)?
4. Trade-off between "novelty" and "flexibility" unspecified.
5. Upper clock limit (vs 60 MHz) unspecified for external/dedicated oscillator.
6. I/O figures (10 ns, 66 MHz) are unmeasured estimates.
7. 10BASE-T oscillator routing feasibility on the demo board unclear.
8. Open-source license not specified.
9. Scope of "small non-functional fixes" post-deadline undefined.
10. Exact flow version (ttihp27a) at final submission may need confirmation.
