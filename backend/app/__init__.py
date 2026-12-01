"""Transit Lab web backend.

Numerical libraries are limited to one thread before NumPy is imported: on small hosted servers (for example a
512 MB Render instance on a many-core host) OpenBLAS otherwise reserves memory buffers for every host core, which
can exhaust the memory limit during training. The models are small, so one thread is also not slower there.
"""
import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
os.environ.setdefault("MALLOC_ARENA_MAX", "2")
