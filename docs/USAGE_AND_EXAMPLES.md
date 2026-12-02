# Usage & Examples

## Python API

```python
from l2_meta_harness import MetaHarness

report = MetaHarness(".").eval()
if report.status == "DRIFT":
    for finding in report.findings:
        print("DRIFT:", finding)
```

## Running the Examples

```bash
PYTHONPATH=src python examples/01_quickstart.py
PYTHONPATH=src python examples/02_real_world_pipeline.py
PYTHONPATH=src python examples/03_edge_cases_and_benchmark.py
```
