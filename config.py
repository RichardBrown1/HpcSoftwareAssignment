#All of this needs to be tested

def createPartition(name, descr, access, env_vars): 
    return {
            'name': name,
            'descr': descr,
            'scheduler': 'slurm',
            'launcher': 'local',
            'access': [
                '--partition=batch',
                '--qos=normal',
                '--exclusive', # Ideally we should benchmark with this flag but if HPC is full this delays the job scheduler   
                '--time=0-00:05:00', #Might need to increase this if build times are long
                *access ],
            'environs': ['existing-module'], #'local-compilation'], #TODO add other environments into here
            'env_vars': env_vars,
        }

def createAionPartition(name, descr, access, env_vars):
    access += [
        "--sockets-per-node=8",
        "--cores-per-socket=16"
    ]
    return createPartition(name, descr, access, env_vars)

site_configuration = {
    'general': [
        {
            'use_login_shell': True
        }
    ],
    'systems': [
    {
        'name': 'aion',
        'descr': 'ULHPC Aion Access Node',
        'hostnames': [r'.*aion-cluster.*'],
        'modules_system': 'nomod',
        'partitions': [
        createAionPartition(
            "SameNUMA",
            "Same Numa Node",
            [
                "--nodes 1",
                "--ntasks 2",
                "--cpus-per-task 64",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,1']
            ],
        ),
        createPartition(
            "DifferentNUMA",
            "Same Physical Socket but differnt NUMA Nodes",
            [
                "--nodes 1",
                "--ntasks 2",
                "--cpus-per-task 64",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,16']
            ],
        ),
        createPartition(
            "DifferentSocket",
            "Same Compute Node but different Sockets",
            [
                "--nodes 1",
                "--ntasks 2",
                "--cpus-per-task 64",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,64']
            ],
        ),
        createPartition(
            "DifferentNodes",
            "Different Compute Nodes",
            [
                "--nodes 2",
                "--ntasks 2",
                "--ntasks-per-node 1",
                "--cpus-per-task 128",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0']
            ],
        ),
        ]
    },
    {
        'name': 'iris',
        'descr': 'ULHPC Iris Access Node',
        'hostnames': [r'.*iris-cluster.*'],
        'modules_system': 'nomod',
        'partitions': [
            createPartition(
            "SameNUMA",
            "Same Numa Node",
            [
                "-C broadwell", #iris has broadwell and skylake archs
                "--nodes 1",
                "--ntasks 2",
                "--cpus-per-task 1",
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'cores']
            ],
            ),
            #Iris doesn't have a different NUMA node but same Socket (as there's no virtualisation like Iris)  
            createPartition(
            "DifferentSocket",
            "Different physical socket but same compute node",
            [
                "-C broadwell", #iris has broadwell and skylake archs
                "--nodes 1",
                "--ntasks 2",
                "--sockets-per-node=2",
                "--ntasks-per-socket=1",
                "--cpus-per-task 1",
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'sockets'],
            ],
            ),
            createPartition(
            "DifferentNode",
            "Different node",
            [
                "-C broadwell", #iris has broadwell and skylake archs
                "--nodes 2",
                "--ntasks 2",
                "--ntasks-per-node 1",
                "--cpus-per-task 1"
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'none'], #socket 0 is preferred
            ],
            ),
        ]
    },
    ],

    'environments': [
    {
        'name': 'local-compilation',
        'cc':'mpicc',
        'cxx':'mpicxx',
    },
    {
        'name': 'EasyBuild-compilation',
    },
    {
        'name': 'existing-module',
    },
    ],
}

