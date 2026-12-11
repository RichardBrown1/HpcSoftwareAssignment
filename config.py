#All of this needs to be tested

def createPartition(name, descr, access, env_vars): 
    return {
            'name': name,
            'descr': descr,
            'scheduler': 'slurm',
            'launcher': 'srun',
            'access': [
                '--partition=batch',
                '--qos=normal',
                '--time=0-00:10:00', #Might need to increase this if build times are long
                '--exclusive',
                *access ],
            'environs': ['existing-module'], #TODO add other environments into here
            'env_vars': env_vars,
        }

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
        createPartition(
            "SameNUMA",
            "Same Numa Node",
            [
                "--nodes 1",
                "--ntasks 2",
                "--cpus-per-task 16",
            ],
            [
                ['SLURM_WHOLE', 1],
                ['SLURM_CPU_BIND', 'map_cpu:0,8']
            ],
        ),
        createPartition(
            "DifferentNUMA",
            "Same Physical Socket but differnt NUMA Nodes",
            [
                "--nodes 1",
                "--ntasks 2",
                "--cpus-per-task 16",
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
                "--cpus-per-task 64",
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
                "--cpus-per-task 7",
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'map_cpu:0,8'],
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
                "--cpus-per-task 14",
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'map_cpu:0,1'],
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
                "--cpus-per-task 14"
            ],
            [
                ['PMIX_MCA_gds', 'hash'],
                ['SLURM_CPU_BIND', 'map_cpu:0'],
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

