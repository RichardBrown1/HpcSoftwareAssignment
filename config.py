#All of this needs to be tested

site_configuration = {
    'systems': [
    {
        'name': 'aion',
        'descr': 'ULHPC Aion Access Node',
        #'hostnames': [r'aion-[0-9]{4}'],
        'hostnames': [r'.*aion-cluster.*'],
        'modules_system': 'nomod',
        'partitions': [
        {
            'name': 'batch',
            'descr': 'Aion compute nodes',
            'scheduler': 'slurm',
            'launcher': 'srun',
            'access': ['--partition=batch', '--qos=normal', '--time=0-00:10:00'],
            'environs': ['existing-module', 'local-compilation'], #TODO add other environments into here
            #TODO check this param 'max_jobs'
            'sched_options': {
                'use_nodes_option': True,
            }
        }
        ]
    },
    {
        'name': 'iris',
        'descr': 'ULHPC Iris Access Node',
        'hostnames': [r'.*iris-cluster.*'], # to check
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
        'prepare_cmds': [
#            'source ~/.bashrc'
#            'module add env/testing/2025a', 
#            'module add devel/ReFrame',
#            'module add toolchain/foss/2025a'
        ],
        'cc':'mpicc',
        'cxx':'mpicxx',
    },
    {
        'name': 'EasyBuild-compilation',
#        'prepare_cmds': [
#            'module add env/testing/2025a', 
#            'module add devel/ReFrame',
#            'module add toolchain/foss/2025a',
#            'module add tools/EasyBuild'
#        ],
    },
    {
        'name': 'existing-module',
#        'prepare_cmds': [
#            'module add env/testing/2025a', 
#            'module add devel/ReFrame',
#            'module add perf/OSU-Micro-Benchmarks'
#        ],
    },
    ],
}

