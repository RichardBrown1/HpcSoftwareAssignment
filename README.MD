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
```bash
reframe -C config.py -c main.py -r --performance-report --reruns 5
```
Run a single variant by tag (`module`, `local` or `easybuild`), e.g. only the EasyBuild one:
```bash
reframe -C config.py -c main.py -r -t easybuild --performance-report
```

## 6. Results
- `output/`: the logs and scripts of each test
- `stage/`: the build folder
- the log file path ReFrame prints at the end

