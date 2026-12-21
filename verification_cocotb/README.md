# UART cocotb regression

This directory is a self-contained snapshot of the verified GitLab project at commit `efeae0b0`. It is separate from the original FPGA/UVM and ASIC RTL snapshots. The reference pipeline ran 4/4 tests successfully: https://gitlab.com/hanane-group1315252/uart-verification/-/pipelines/3228756447.

## Run on Linux / WSL

Install Python 3.12, Python development headers, venv, Icarus Verilog and make. From the repository root:

```bash
cd verification_cocotb
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash run.sh
```

Generated files: `run.log`, `results.xml` (JUnit), `Rapport_Cocotb.xlsx` and `Rapport_Cocotb.docx`. The reports are generated from the simulation log and XML; the Word report is generated from the Excel workbook. The run fails if the simulator or report validation fails.

## Scope and reference results

- Directed TX/RX and latency tests; randomized response stalls across four byte classes per direction.
- 4 tests passed, 38 byte checks, 8/8 direction/class combinations, 30 successful assertion evaluations, 20 ns TX start latency at 100 MHz in the archived local simulation of 18 December 2026.
- [Archived Excel report](reference_results/Rapport_Cocotb.xlsx) and [Word report](reference_results/Rapport_Cocotb.docx) generated from that archived Excel report.
- The two immediate SystemVerilog assertions check stable responses under AXI backpressure; the Python coverage is functional, not code coverage or exhaustive AXI compliance.
- Original RTL: https://github.com/hananeaouragh-ops/axi-uart-fpga-usbc-board/tree/main/rtl. The snapshot includes the conditional assertion instrumentation.
- Vendor archives include MIT licenses: https://github.com/alexforencich/cocotbext-axi and https://github.com/alexforencich/cocotbext-uart.
- Testbench and reports prepared with ChatGPT.

## CI/CD

The repository's GitHub Actions workflow runs the regression and archives the log, JUnit XML and both reports. The GitLab project already has a passing pipeline (linked above); the root GitLab CI configuration is adapted for the subdirectory if this repository is mirrored.

The root Jenkinsfile is a **prepared configuration, not an executed Jenkins build**. Use a Linux agent labelled `linux` with Pipeline and JUnit support, Python 3.12, venv, Icarus Verilog and make. Configure Pipeline from SCM with script path `Jenkinsfile`. It publishes JUnit and archives the reports. No deployment or production hardware testing.
