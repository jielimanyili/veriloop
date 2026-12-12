## 1. Objective
Design an **open-source, general-purpose protocol emulator ASIC**: a chip programmable after fabrication to read/write pins, count cycles, and hit timing precisely enough to implement real protocols in firmware rather than fixed logic. It must remain flexible enough to support new protocols after fabrication within its timing and I/O constraints. Start with **UART, SPI, and I2C**; stretch goals include **low-speed USB and 10 Mbit Ethernet**.

## 2. Hard Constraints

### Process / Flow / Tooling
- Process: **IHP’s 130nm CMOS5L** through **Tiny Tapeout**.
- Start from the **Tiny Tapeout IHP Verilog template**; its main branch now targets **CMOS5L**; the `cmos5l` branch is no longer needed.
- Set tile size in `info.yaml` to **8x4**.
- Must stick to the **Tiny Tapeout flow** and pass **precheck**.
- If the design hits GitHub Actions’ **6-hour limit**, run locally and submit using Tiny Tapeout’s custom GDS action; use the latest **ttihp27a** release; it still needs to pass precheck.
- Tiny Tapeout is not planning changes to 8x4 pin positions, power grid, or floorplan that would require re-hardening.

### Area / Tiles
- Maximum area: **8x4 tiles per design** = **32 tiles**.
- Approximate tile size: **202um × 155um per tile**; total about **1.0 mm² nominal tile area**.
- Rough budget: about **1K logic cells per tile**.
- Smaller designs are allowed, but each winner takes up a full **8x4** slot, so designs that make the most of the area are favored.
- Tiny Tapeout says tile sizes are final; **8x4** is confirmed for the **March 2027** shuttle.

### SRAM / Macro Constraints
- IHP SRAM macros are allowed, including **more than one**, as long as everything fits in the tiles and passes Tiny Tapeout precheck; no limit beyond area.
- Power grid generator cuts stripes around macros, which can leave macros unpowered; Tiny Tapeout’s CMOS5L SRAM example has an `ExtendPowerStripes` step that fixes this.
- A custom `pdn_cfg.tcl` is fine but still needs that step.
- Do not edit only the LEF to get past precheck; a LEF that does not match the GDS can leave the design unpowered.
- Check LVS matches and that the IR-drop report says all **VPWR/VGND** shapes are connected.
- Magic DRC errors inside the SRAM macro are not a problem; precheck and shuttle sign-off use **KLayout DRC**, not Magic. It is fine to make Magic DRC non-fatal as long as markers are inside the macro.

### Pins / I/O / Supply
- **24 digital pins**: **8 inputs**, **8 outputs**, **8 bidirectional**, plus **clock and reset**.
- No analog pads; analog or mixed-signal circuits inside the design, such as a PLL, are fine as long as they pass precheck.
- The **8x4** tiles only get a **1.2V supply**.
- Demo board I/O is **3.3V**.
- External parts are allowed on a Pmod, e.g. pull-ups, transceivers, level shifting; document anything the design needs.

### Clock / Timing
- There is **no target clock frequency**. Pick one that closes timing after place-and-route and meets the protocols you want to support.
- The RP2350 on the demo board generates the clock; Tiny Tapeout has confirmed **60 MHz is OK**.
- Demo board clock measured at **60 MHz**; RP2350 runs at **120 MHz** from a **12 MHz crystal** through the PLL with integer dividers only; PWM divides by exactly **2**; duty cycle is **50%**; jitter is below what they could measure.
- Frequency accuracy is only as good as the crystal: the measured board ran at **+92 ppm**, and other boards will differ. For tight accuracy, e.g. **±100 ppm for 10BASE-T**, drive the clock pin from a dedicated oscillator.
- The path through the chip’s mux and pads adds a few ns of jitter to outputs.
- Tiny Tapeout estimates about **10 ns round trip** through pads and mux, and max output frequency around **66 MHz**; these are not measured numbers because there is no CMOS5L silicon back yet.
- Custom SDC constraints are allowed: add `PNR_SDC_FILE` and `SIGNOFF_SDC_FILE` to `src/config.json`, pointing at the SDC file. This replaces the default constraints completely, so it must define clocks and I/O constraints too. It only affects timing inside the design, not through the chip’s mux and pads.

### Reset / Reprogrammability
- Flops do not start at 0; the design needs to use the reset signal `rst_n` to get into a known state.
- On the demo board, reset is triggered by a button or from software.
- When the design is deselected it is powered down and loses its state, so plan to reload the program after it is selected again.

### Other Rules
- Submission should be **open source** so others can use and build on it.
- Teams are strongly recommended; there is no limit on team size; each team submits one entry.
- Students and professionals are both welcome; solo entries are allowed.

## 3. Functional Requirements

### Baseline / Core
- Design a general-purpose protocol emulator chip that can be **reprogrammed after fabrication** to support new protocols within its timing and I/O constraints.
- It should support reading pins, writing pins, counting cycles, and hitting timing precisely enough to implement real protocols in firmware.
- “Start with **UART, SPI, and I2C**.”
- It does **not** have to be a CPU: a CPU-style design is most common, but an eFPGA, multiple engines sharing a pipeline, or something else is fine as long as it is reprogrammable after fabrication.
- Program loading is part of the design; any documented host works. The microcontroller on the demo board is the natural host.
- Include the software side: an assembler or toolchain, or bitstream flow, and example programs for the protocols supported.

### Stretch / Additional
- Stretch goals: **low-speed USB** and **10 Mbit Ethernet**.
- For USB and Ethernet, the more protocol work the chip does itself—line coding, CRC, clock recovery—the better.
- Other interesting protocols: **JTAG, SWD, PS/2, CAN bus**.
- Running protocols concurrently, or supporting both controller and target roles, is a plus but not required.
- If you have access to an FPGA, consider using it to test RTL before the ASIC flow.
- Show anything else the architecture makes possible that the challenge authors have not thought of.

### Protocol Speed
- No fixed speed requirements.
- Standard settings are a good target: common UART baud rates, **SPI modes 0-3**, **I2C at 100 and 400 kHz**.

## 4. Submission Requirements
- Submit a link to your **public repository** with:
  - RTL
  - Tests
  - A passing **GDS/precheck** from the Tiny Tapeout flow
- Also include:
  - Documentation of architecture and instruction set
  - Assembler or toolchain with example programs
  - Write-up of the verification approach
- A video or demo is not required, but will be looked at if provided.
- Need a clean run through the Tiny Tapeout flow and precheck; no extra sign-off is expected beyond that.
- Gate-level simulation is strongly recommended to catch design and occasionally tool errors.
- If something slips past precheck, Tiny Tapeout will reach out and work out a fix.
- Use whatever verification tools you like; describe them in the write-up. If some tests also run on open-source tools, such as cocotb tests in the template, that helps the judges run them, but it is not required.
- AI tools are allowed; describe how they were used in the write-up.
- The repo may be private during development and made public when submitting, or built in public.
- Document anything external the design needs.

## 5. Judging Criteria
- There is **no fixed weighting**.
- The main thing is **flexibility**: can the chip be reprogrammed to support protocols it was not designed for?
- Beyond that, judges will look at:
  - Which protocols you demonstrate
  - Anything unique your architecture makes possible
  - How you designed and verified it
- A design with fewer protocols but a strong architecture and verification approach can definitely be competitive.
- The write-up is weighed heavily: how easy it is to read, and how clearly it explains any new techniques or flows introduced.
- The announcement says they are particularly interested in projects with **unique functionality** and **novel approaches to design and verification methodologies**.
- They will pay to tape out the **most novel designs**; winners receive a fabricated chip on a Tiny Tapeout demo board.
- The rules also state they will favor designs that make the most of the **8x4** area.

## 6. Deadlines and Logistics
- Deadline: **11:59pm AoE (Anywhere on Earth) on January 18th, 2027**.
- Target shuttle: **March 2027 CMOS5L shuttle**, subject to foundry schedule.
- Selected designs are aimed to be announced in **early February**.
- They currently plan to tape out around **four designs**.
- After the deadline, they will work with winners on small non-functional fixes, such as re-hardening for a newer flow.
- Prize: Jane Street pays to tape out the most novel designs on a Tiny Tapeout shuttle; winners receive their chip on a Tiny Tapeout demo board after fabrication.
- Sign-up form is for updates and is **not a commitment**; no confirmation email is sent; if submitted, you are on the list.
- A final submission form will be added closer to the deadline.
- Contact: **asic-competition@janestreet.com**.
- Tiny Tapeout Discord has a competitions channel for teammates/chat.
- Tiny Tapeout ships worldwide; if unsure about a country, email them.
- No individual architecture reviews before the deadline; specific questions can be emailed.

## 7. Open Questions / Ambiguities
- The final submission form/link is not yet posted; the text says it will be added closer to the deadline.
- “Start with UART, SPI, and I2C” is not explicitly stated as a strict minimum, while judging says a design with fewer protocols but strong architecture/verification can be competitive. Clarify whether all three must be demonstrated.
- No open-source license is specified.
- Protocol speed requirements are not fixed; only examples are given: common UART baud rates, SPI modes **0-3**, and I2C at **100 and 400 kHz**.
- “Early February” in the announcement does not explicitly state the year in that sentence; “around four designs” is approximate.
- “Small non-functional fixes” after the deadline are not defined in detail.
- Usable logic capacity is approximate: “about **1K logic cells per tile**” and “about **1.0 mm²** nominal tile area” may depend on synthesis, place-and-route, SRAM use, and routing.
- I/O timing numbers—**~10 ns** round trip and **~66 MHz** max output—are estimates, not measured CMOS5L silicon results.
- Program loading mechanism is intentionally unspecified: “part of your design” and “any documented host works.”
- The text says the Tiny Tapeout Verilog template main branch targets CMOS5L and, for custom GDS, to use the latest **ttihp27a** release; the exact flow version expected at final submission may need confirmation.