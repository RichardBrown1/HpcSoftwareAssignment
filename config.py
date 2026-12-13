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
                "--ntasks 2",
                *access ],
            'environs': ['existing-module'], #'local-compilation'], #TODO add other environments into here
            'env_vars': env_vars,
        }

def createAionPartition(name, descr, access, env_vars):
    access += [
        "--sockets-per-node=8",
        "--cores-per-socket=16",
    ]
    return createPartition(name, descr, access, env_vars)

def createIrisPartition(name, descr, access, env_vars):
    access += [
        "-C broadwell", #iris has broadwell and skylake archs
        "--sockets-per-node=2",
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
            "SameL3",
            "Same L3 Cache",
            [
                "--nodes 1",
                "--cpus-per-task 64",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,1']
            ],
        ),
        createAionPartition(
            "SameNUMA",
            "Same Numa Node",
            [
                "--nodes 1",
                "--cpus-per-task 64",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,4']
            ],
        ),
        createAionPartition(
            "DifferentNUMA",
            "Same Physical Socket but differnt NUMA Nodes",
            [
                "--nodes 1",
                "--cpus-per-task 64",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,16']
            ],
        ),
        createAionPartition(
            "DifferentSocket",
            "Same Compute Node but different Sockets",
            [
                "--nodes 1",
                "--cpus-per-task 64",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,64']
            ],
        ),
        createAionPartition(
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
            #Iris shares L3 cache across all cores in a ring cache
            createIrisPartition(
            "SameNUMA",
            "Same Numa Node",
            [
                "--nodes 1",
                "--cpus-per-task 7",
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'map_cpu:0,2'] #Iris has interleaved core numbering
            ],
            ),
            #Iris doesn't have a different NUMA node but same Socket (as there's no virtualisation like Iris)  
            createIrisPartition(
            "DifferentSocket",
            "Different physical socket but same compute node",
            [
                "--nodes 1",
                "--cpus-per-task 7",
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'map_cpu:0,1'] #Iris has interleaved core numbering
            ],
            ),
            createIrisPartition(
            "DifferentNode",
            "Different node",
            [
                "--nodes 2",
                "--ntasks-per-node 1",
                "--cpus-per-task 14"
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'map_cpu:0'] #Iris has interleaved core numbering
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

