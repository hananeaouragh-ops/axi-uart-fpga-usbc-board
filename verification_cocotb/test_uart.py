import cocotb, yaml
from pathlib import Path
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, Timer, FallingEdge, RisingEdge, with_timeout
from cocotb.utils import get_sim_time
from cocotbext.axi import AxiLiteBus, AxiLiteMaster
from cocotbext.uart import UartSource, UartSink

cfg = yaml.safe_load(Path('config.yaml').read_text())
assert cfg['data'] and all(0 <= x <= 255 for x in cfg['data'])

async def setup(dut):
    clk, rst = dut.s_axi_aclk, dut.s_axi_aresetn
    rst.value = 0
    cocotb.start_soon(Clock(clk, 10, unit="ns").start())
    master = AxiLiteMaster(AxiLiteBus.from_prefix(dut, "s_axi"), clk, rst, reset_active_level=False)
    src = UartSource(dut.rx, baud=cfg['baud'])
    sink = UartSink(dut.tx, baud=cfg['baud'])
    await ClockCycles(clk, 10)
    await FallingEdge(clk)
    rst.value = 1
    await ClockCycles(clk, 5)
    return master, src, sink

@cocotb.test(timeout_time=2000, timeout_unit="us")
async def axi_to_tx(dut):
    master, _, sink = await setup(dut)
    for value in cfg['data']:
        response = await master.write(0, value.to_bytes(4, 'little'))
        assert response.resp == 0
        data = await with_timeout(sink.read(1), 150, 'us')
        assert data == bytes([value]), (value, data)
        dut._log.info('TX OK %02X', value)

@cocotb.test(timeout_time=2000, timeout_unit="us")
async def rx_to_axi(dut):
    master, src, _ = await setup(dut)
    for value in cfg['data']:
        await src.write(bytes([value]))
        await Timer(100, unit='us')
        response = await master.read(0, 4)
        assert response.resp == 0 and response.data[0] == value, (value, response)
        dut._log.info('RX OK %02X', value)

async def measure_start(dut):
    # This DUT accepts address and data together. Sample before NBA updates.
    while True:
        await RisingEdge(dut.s_axi_aclk)
        if all(int(s.value) for s in (dut.s_axi_awvalid, dut.s_axi_awready,
                                       dut.s_axi_wvalid, dut.s_axi_wready)):
            break
    start = get_sim_time('ns')
    await FallingEdge(dut.tx)
    return float(get_sim_time('ns') - start)

@cocotb.test(timeout_time=2000, timeout_unit="us")
async def tx_start_latency(dut):
    master, _, sink = await setup(dut)
    for value in cfg['data']:
        await Timer(15, unit='us')  # idle between frames
        task = cocotb.start_soon(measure_start(dut))
        response = await master.write(0, value.to_bytes(4, 'little'))
        assert response.resp == 0
        delay = await with_timeout(task, 100, 'us')
        assert await with_timeout(sink.read(1), 150, 'us') == bytes([value])
        dut._log.info('DELAY %02X %.1f ns', value, delay)

import random

# Two boundaries and two disjoint ranges. Exercise each in both directions.
BINS = {'ZERO': (0,0), 'LOW': (1,127), 'HIGH': (128,254), 'MAX': (255,255)}

@cocotb.test(timeout_time=3000, timeout_unit="us")
async def random_stalls(dut):
    master, src, sink = await setup(dut)
    rng = random.Random(cfg['seed'])
    seen = set()
    for direction in ('TX','RX'):
        vectors = [rng.randint(a,b) for a,b in BINS.values()]
        rng.shuffle(vectors)
        tx = direction == 'TX'
        channel = master.write_if.b_channel if tx else master.read_if.r_channel
        counter = dut.b_checks if tx else dut.r_checks
        valid = dut.s_axi_bvalid if tx else dut.s_axi_rvalid
        for x in vectors:
            if not tx:
                await src.write(bytes([x]))
                await Timer(100, unit='us')
            before = int(counter.value)
            channel.pause = True
            await ClockCycles(dut.s_axi_aclk, 3)
            op = master.write(0,x.to_bytes(4,'little')) if tx else master.read(0,4)
            pending = cocotb.start_soon(op)
            await with_timeout(RisingEdge(valid), 2, 'us')
            await ClockCycles(dut.s_axi_aclk, rng.randint(1,5))
            channel.pause = False
            response = await pending
            assert response.resp == 0
            actual = (await sink.read(1))[0] if tx else response.data[0]
            assert actual == x
            await FallingEdge(dut.s_axi_aclk)
            checks = int(counter.value)-before
            assert checks > 0, 'No response stall observed'
            group = next(k for k,(a,b) in BINS.items() if a <= actual <= b)
            seen.add((direction,group))
            dut._log.info('BIN %s %s %02X checks=%d',direction,group,actual,checks)
    assert len(seen)==8
    dut._log.info('COVER %d/8 R=%d B=%d',len(seen),int(dut.r_checks.value),int(dut.b_checks.value))
