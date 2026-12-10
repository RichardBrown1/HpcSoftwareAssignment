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
            'environs': ['existing-module'], #TODO add other environments into here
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
        'descr': 'ULHPC Iris Access Node',
        'hostnames': [r'.*iris-cluster.*'],
        'modules_system': 'nomod',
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

