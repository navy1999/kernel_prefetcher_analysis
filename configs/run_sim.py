# run_sim.py — gem5 configuration for prefetcher evaluation project
# Usage:
#   ./gem5/build/X86/gem5.opt run_sim.py <binary> [--prefetcher=none|stride|tagged|spp]
#
# Examples:
#   ./gem5/build/X86/gem5.opt run_sim.py spmv86 --prefetcher=none
#   ./gem5/build/X86/gem5.opt run_sim.py matmul86 --prefetcher=stride
#
# Memory hierarchy:
#   CPU (TimingSimpleCPU) -> L1-I (32KB) + L1-D (32KB) -> L2 (256KB) -> L3 (2MB) -> DDR3

import m5
from m5.objects import *
import os
import sys

thispath = os.path.dirname(os.path.realpath(__file__))
m5.util.addToPath(os.path.join(thispath, "gem5", "configs"))

from caches import *
from common import SimpleOpts

# ---- Command-line arguments ------------------------------------------------
default_binary = os.path.join(thispath, "spmv86")

SimpleOpts.add_option("binary", nargs="?", default=default_binary)
SimpleOpts.add_option(
    "--prefetcher",
    default="none",
    choices=["none", "stride", "tagged", "spp"],
    help="L2 prefetcher type: none, stride, tagged, or spp (default: none)"
)

args = SimpleOpts.parse_args()

if not os.path.isabs(args.binary):
    args.binary = os.path.join(thispath, args.binary)

# ---- System ----------------------------------------------------------------
system = System()
system.clk_domain = SrcClockDomain()
system.clk_domain.clock = "2GHz"
system.clk_domain.voltage_domain = VoltageDomain()
system.mem_mode = "timing"
system.mem_ranges = [AddrRange("4096MB")]

# ---- CPU -------------------------------------------------------------------
system.cpu = X86TimingSimpleCPU()

# ---- L1 caches -------------------------------------------------------------
system.cpu.icache = L1ICache(args)
system.cpu.dcache = L1DCache(args)
system.cpu.icache.connectCPU(system.cpu)
system.cpu.dcache.connectCPU(system.cpu)

# ---- L2 cache + prefetcher -------------------------------------------------
system.l2bus = L2XBar()
system.cpu.icache.connectBus(system.l2bus)
system.cpu.dcache.connectBus(system.l2bus)

print(f"[Config] Prefetcher: {args.prefetcher}")
system.l2cache = L2Cache(args, prefetcher_type=args.prefetcher)
system.l2cache.connectCPUSideBus(system.l2bus)

# ---- L3 cache --------------------------------------------------------------
system.l3bus = L3XBar()
system.l2cache.connectMemSideBus(system.l3bus)

system.l3cache = L3Cache(args)
system.l3cache.connectCPUSideBus(system.l3bus)

# ---- Main memory -----------------------------------------------------------
system.membus = SystemXBar()
system.l3cache.connectMemSideBus(system.membus)

# ---- X86 interrupt wiring --------------------------------------------------
system.cpu.createInterruptController()
system.cpu.interrupts[0].pio = system.membus.mem_side_ports
system.cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
system.cpu.interrupts[0].int_responder = system.membus.mem_side_ports

system.system_port = system.membus.cpu_side_ports

# ---- DRAM ------------------------------------------------------------------
system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]
system.mem_ctrl.port = system.membus.mem_side_ports

# ---- Workload --------------------------------------------------------------
system.workload = SEWorkload.init_compatible(args.binary)
process = Process()
process.cmd = [args.binary]
system.cpu.workload = process
system.cpu.createThreads()

# ---- Simulate --------------------------------------------------------------
root = Root(full_system=False, system=system)
m5.instantiate()

binary_name = os.path.basename(args.binary)
print(f"[Sim] Starting: {binary_name} | prefetcher={args.prefetcher}")
exit_event = m5.simulate()
print(f"[Sim] Done @ tick {m5.curTick()} — {exit_event.getCause()}")