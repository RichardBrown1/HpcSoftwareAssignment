#All of this needs to be tested

def createPartition(name, descr, access): 
    return {
            'name': name,
            'descr': descr,
            'scheduler': 'slurm',
            'launcher': 'srun',
            'access': [
                '--partition=batch',
                '--qos=normal',
                '--time=0-00:10:00',
                '--ntasks 2',
                *access ],
            'environs': ['existing-module', 'local-compilation'], #TODO add other environments into here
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
        'descr': 'HLHPC Aion cluster',
        #'hostnames': [r'aion-[0-9]{4}'],
        'hostnames': [r'.*aion-cluster.*'],
        'modules_system': 'nomod',
        'partitions': [
        #Same NUMA node 
        createPartition(
            "SameNUMA",
            "Same Numa Node",
            [
                "--nodes 1",
                "--cpus-per-task 1",
            ]
        )
        #Same Physical Socket but differnt NUMA Nodes
        #Same Compute Node but different Sockets
        #Different Nodes
        ]
    },
    {
        'name': 'iris',
        'descr': 'ULHPC Iris cluster',
        'hostnames': [r'iris-[0-9]{3}'],
        'modules_system': 'lmod',
        'partitions': [
        {
            'name': 'batch',
            'descr': 'Iris Skylake compute nodes via batch partition',
            'scheduler': 'slurm',
            'launcher': 'srun',
            'access': ['--partition=batch', '--qos=normal', '-C skylake', '--time=0-00:10:00'],
            'environs': ['existing-module', 'local-compilation'], #TODO add other environments into here
            #TODO check this 'max_jobs'
            'sched_options': {
                'use_nodes_option': True
            }
        },
        ]
    }
    ],

    'environments': [
    {
        'name': 'local-compilation',
        'modules': [
            'env/testing/2025a', 
            'devel/ReFrame',
            'toolchain/foss/2025a'
        ],
        'cc':'mpicc',
        'cxx':'mpicxx',
    },
    {
        'name': 'EasyBuild-compilation',
        'modules': [
            'env/testing/2025a', 
            'devel/ReFrame',
            'toolchain/foss/2025a',
            'tools/EasyBuild'
        ],
    },
    {
        'name': 'existing-module',
        'modules': [
            'env/testing/2025a', 
            'devel/ReFrame',
            'perf/OSU-Micro-Benchmarks'
        ],
    },
    ],
}

