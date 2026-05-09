# caches.py — Cache classes for prefetcher evaluation project
# Realistic Intel-like cache hierarchy:
#   L1-I: 32KB, 8-way, 2-cycle
#   L1-D: 32KB, 8-way, 2-cycle
#   L2:   256KB, 4-way, 10-cycle  (prefetcher attaches here)
#   L3:   2MB, 16-way, 30-cycle

import m5
from m5.objects import Cache, StridePrefetcher, TaggedPrefetcher, SignaturePathPrefetcher

m5.util.addToPath("./gem5/configs/")
from common import SimpleOpts


# ---------------------------------------------------------------------------
# L1 base
# ---------------------------------------------------------------------------
class L1Cache(Cache):
    assoc = 8
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 16
    tgts_per_mshr = 20

    def __init__(self, options=None):
        super().__init__()

    def connectBus(self, bus):
        self.mem_side = bus.cpu_side_ports

    def connectCPU(self, cpu):
        raise NotImplementedError


class L1ICache(L1Cache):
    size = "32kB"

    SimpleOpts.add_option(
        "--l1i_size", help=f"L1 instruction cache size. Default: {size}"
    )

    def __init__(self, opts=None):
        super().__init__(opts)
        if opts and hasattr(opts, 'l1i_size') and opts.l1i_size:
            self.size = opts.l1i_size

    def connectCPU(self, cpu):
        self.cpu_side = cpu.icache_port


class L1DCache(L1Cache):
    size = "32kB"

    SimpleOpts.add_option(
        "--l1d_size", help=f"L1 data cache size. Default: {size}"
    )

    def __init__(self, opts=None):
        super().__init__(opts)
        if opts and hasattr(opts, 'l1d_size') and opts.l1d_size:
            self.size = opts.l1d_size

    def connectCPU(self, cpu):
        self.cpu_side = cpu.dcache_port


# ---------------------------------------------------------------------------
# L2 — the prefetcher attaches here
# ---------------------------------------------------------------------------
class L2Cache(Cache):
    size = "256kB"
    assoc = 4
    tag_latency = 10
    data_latency = 10
    response_latency = 10
    mshrs = 20
    tgts_per_mshr = 12

    SimpleOpts.add_option("--l2_size", help=f"L2 cache size. Default: {size}")

    def __init__(self, opts=None, prefetcher_type="none"):
        super().__init__()
        if opts and hasattr(opts, 'l2_size') and opts.l2_size:
            self.size = opts.l2_size

        # Attach prefetcher based on type
        if prefetcher_type == "stride":
            self.prefetcher = StridePrefetcher(degree=4, latency=1)
        elif prefetcher_type == "tagged":
            self.prefetcher = TaggedPrefetcher(degree=2, latency=1)
        elif prefetcher_type == "spp":
            self.prefetcher = SignaturePathPrefetcher()
        # else: no prefetcher (default)

    def connectCPUSideBus(self, bus):
        self.cpu_side = bus.mem_side_ports

    def connectMemSideBus(self, bus):
        self.mem_side = bus.cpu_side_ports


# ---------------------------------------------------------------------------
# L3
# ---------------------------------------------------------------------------
class L3Cache(Cache):
    size = "2MB"
    assoc = 16
    tag_latency = 30
    data_latency = 30
    response_latency = 30
    mshrs = 32
    tgts_per_mshr = 16

    SimpleOpts.add_option("--l3_size", help=f"L3 cache size. Default: {size}")

    def __init__(self, opts=None):
        super().__init__()
        if opts and hasattr(opts, 'l3_size') and opts.l3_size:
            self.size = opts.l3_size

    def connectCPUSideBus(self, bus):
        self.cpu_side = bus.mem_side_ports

    def connectMemSideBus(self, bus):
        self.mem_side = bus.cpu_side_ports
