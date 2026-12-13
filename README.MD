# OSU Micro-Benchmarks ReFrame Tests (ULHPC Aion & Iris)
ReFrame regression tests measuring MPI latency (8192 B) and bandwidth (1 MiB) with OSU Micro-Benchmarks 7.5 on the ULHPC Aion and Iris clusters, for three binary sources (existing module, compiled from source, EasyBuild) and every process placement (same L3, same NUMA, different NUMA, different socket, different nodes).

## Requirements
- ULHPC account with SSH access to Aion and Iris
- Access to this repository

## 1. Log in
Aion:
```bash
ssh -p 8022 <user>@access-aion.uni.lu
```
Iris:
```bash
ssh -p 8022 <user>@access-iris.uni.lu
```
All commands below run on the **login node**: ReFrame submits the build and benchmark jobs to Slurm itself.

## 2. Get the code
```bash
git clone git@github.com:RichardBrown1/HpcSoftwareAssignment.git
cd HpcSoftwareAssignment
```

## 3. Install ReFrame (once)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Next time, only `source .venv/bin/activate` is needed.

## 4. Run the tests
All tests on the current cluster (each test runs 6 times):
```bash
reframe -C config.py -c main.py -r --performance-report --reruns 5
```
Only one binary source, by tag (`module`, `local` or `easybuild`):
```bash
reframe -C config.py -c main.py -r -t easybuild --performance-report
```
Jobs use `--exclusive` nodes, so they may wait in the queue when the cluster is busy.

## 5. Reading the results
Each test compares its value with a reference (average of 18 runs, tolerance ±10%). Example:
```
P: latency: 1.04 us (r:1.02, l:-0.1, u:0.1)   -> pass
```
A value outside the range makes the test **fail**: a performance regression.

- `results/averages.csv`: averages per cluster, placement and binary source
- `results/averagesAcrossBuild.csv`: averages per cluster and placement (used as references)
- `results/iris_manual/`: hand-pinned measurements on Iris, including the iris-104 comparison
- `perflogsSample/`: the measured values behind the averages, one line per run
- `perflogs/`: where ReFrame writes the values of your own runs
- `output/`: logs and job scripts of each test; `stage/`: build folders and failed tests

## 6. Performance analysis report
See `report/` for the full analysis: graphs, test selection, reference values and why they are expected to remain stable.

## 7. Known issues
- **Iris:** MPI startup crashes in PMIx's shared-memory store; the config sets `PMIX_MCA_gds=hash` to avoid it.
- **EasyBuild on Iris:** builds can approach the 5-minute job limit on the slower CPUs.
- **Node anomalies:** iris-104 was ~2.5x slower than identical nodes in our runs; such a node makes the tests fail, which is the intended behaviour.

## For developers
### Git
Master branch is protected. Please squash-commit pull requests.

### Development
`source env.sh` loads the existing modules for local debugging.
