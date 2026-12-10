# README.MD 

# OSU Micro-Benchmarks ReFrame Tests (ULHPC Aion & Iris)
ReFrame regression tests measuring MPI latency and bandwidth with OSU Micro-Benchmarks 7.5 on the ULHPC Aion and Iris clusters.

## Requirements
- ULHPC account
- SSH access to Aion and Iris

## 1. Log in
Aion:
```bash
ssh -p 8022 <user>@access-aion.uni.lu
```
Iris:
```bash
ssh -p 8022 <user>@access-iris.uni.lu
```

## 2. Get the code
```bash
git clone git@github.com:RichardBrown1/HpcSoftwareAssignment.git
cd HpcSoftwareAssignment
```

## 3. Install Reframe
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
``` 

## 4. Run the tests
TODO integrate the local compilation and easybuild into this
```bash
reframe -C config.py -c main.py -r
```

TODO - figure out if I can integrate compile from source to the main script

## 3. Get a compute node
ReFrame must be run on a compute node: `config.py` detects the system from compute-node hostnames (`aion-XXXX`, `iris-XXX`).
```bash
salloc -p interactive --qos debug --time=1:00:00 -N 1 -n 1 -c 8
```

## 4. Load the environment
```bash
module purge
module load env/testing/2025a
module load devel/ReFrame
```

## 5. Run the tests

### 5.1 Compile from source (local compilation)
Downloads OSU Micro-Benchmarks 7.5 and builds it with the `foss/2025a` toolchain.
```bash
reframe -C config.py -c local_compilation.py -r
```
Expected: `[ PASSED ] Ran 1/1 test case(s)`

### 5.2 EasyBuild compilation
<!-- TODO (#2) -->

### 5.3 Benchmark tests (latency & bandwidth)
<!-- TODO (#1) -->

## 6. Results
- `output/`: the logs and scripts of each test
- `stage/`: the build folder
- the log file path ReFrame prints at the end

## For developers

### Git
Master branch is protected.
Please Squash commit Pull Requests.
Also don't review PRs just merge them into master when done immediately, we can fix stuff up later.

### Development
`source env.sh` will use the existing modules so you can debug and run the program locally.
`source ~/reframe-venv/bin/activate` - to use reframe on access node

(Optional) Using vim editor marker to collapse regions marked by {{{ }}}
Makes it easy to read if you edit on HPC instead of on your own IDE
`set foldmethod=marker` - can add to .vimrc


