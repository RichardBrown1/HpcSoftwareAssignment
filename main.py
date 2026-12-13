import os
import reframe as rfm
import reframe.utility.sanity as sn

class osu_base_test(rfm.RunOnlyRegressionTest):
    '''Base class of OSU benchmarks runtime tests'''

    valid_systems = ['*']
    valid_prog_environs = ['*']

    benchmark_info = parameter([('osu_latency', 'latency'), ('osu_bw', 'bandwidth')])

    # Reference values: average of 18 runs (3 binary sources x 6) from
    # results/averagesAcrossBuild.csv. Tolerance: -10% / +10%.
    reference = {
        'aion:SameL3':          {'latency': (1.02, -0.1, 0.1, 'us'), 'bandwidth': (15004, -0.1, 0.1, 'MB/s')},
        'aion:SameNUMA':        {'latency': (2.69, -0.1, 0.1, 'us'), 'bandwidth': (12590, -0.1, 0.1, 'MB/s')},
        'aion:DifferentNUMA':   {'latency': (2.79, -0.1, 0.1, 'us'), 'bandwidth': (12525, -0.1, 0.1, 'MB/s')},
        'aion:DifferentSocket': {'latency': (4.28, -0.1, 0.1, 'us'), 'bandwidth': (9877,  -0.1, 0.1, 'MB/s')},
        'aion:DifferentNodes':  {'latency': (4.36, -0.1, 0.1, 'us'), 'bandwidth': (12311, -0.1, 0.1, 'MB/s')},
        'iris:SameNUMA':        {'latency': (2.67, -0.1, 0.1, 'us'), 'bandwidth': (16540, -0.1, 0.1, 'MB/s')},
        'iris:DifferentSocket': {'latency': (4.49, -0.1, 0.1, 'us'), 'bandwidth': (16522, -0.1, 0.1, 'MB/s')},
        'iris:DifferentNode':   {'latency': (3.90, -0.1, 0.1, 'us'), 'bandwidth': (12099, -0.1, 0.1, 'MB/s')},
    }

    @run_after('init')
    def unpack_benchmark_info(self):
        self.benchmark, self.metric = self.benchmark_info

    @sanity_function
    def validate_test(self):
        affinity = sn.extractsingle(
            r"(pid \d+'s current affinity list: .*)",
            self.stdout,
            1,
        )
        sn.print(affinity)
        pattern = '# OSU MPI Latency Test' if self.metric == 'latency' else '# OSU MPI Bandwidth Test'
        return sn.assert_found(pattern , self.stdout)

    @run_before('run')
    def prepare_run(self):
        messageSize = '8192' if self.metric == 'latency' else '1048576' 
        messageSize = messageSize + ':' + messageSize
        self.executable = "srun" 
        self.executable_opts = [
            os.path.join(self.osu_binaries_dir, self.benchmark),
            '-x', '100', '-i', '1000', '-m', messageSize
        ]

    def _extract_metric(self, size):
        return sn.extractsingle(rf'^{size}\s+(\S+)', self.stdout, 1, float)

    @run_before('performance')
    def set_perf_vars(self):
        make_perf = sn.make_performance_function
        if self.metric == 'latency':
            self.perf_variables = {
                'latency': make_perf(self._extract_metric(8192), 'us')
            }
        else:
            self.perf_variables = {
                'bandwidth': make_perf(self._extract_metric(1048576), 'MB/s')
            }

@rfm.simple_test
class existing_module_test(osu_base_test):
    '''Run tests using module system'''
    descr = 'OSU Performance Test using Existing Modules'
    tags = {'module'}
    valid_prog_environs = ['existing-module']
    kind = 'module'
    osu_binaries_dir = '' 
    init = 'source /etc/profile.d/lmod.sh'   # path as on the compute nodes

    prerun_cmds = [
        'module add env/testing/2025a',
        'module add devel/ReFrame',
        'module add perf/OSU-Micro-Benchmarks',
        'module add mpi/OpenMPI',
        'taskset -cp $$',
    ]
    

class OSUBuildLocal(rfm.CompileOnlyRegressionTest):
    '''Build OSU Micro-Benchmarks 7.5 from source with foss/2025a'''
    descr = 'Build OSU Micro-Benchmarks 7.5 from source with foss/2025a'
    valid_systems = ['*']
    valid_prog_environs = ['local-compilation']
    build_system = 'Autotools'
    sourcesdir = None
    build_locally = False

    @run_before('compile')
    def prepare_build(self):
        self.prebuild_cmds = [
            'module load env/testing/2025a',
            'module load toolchain/foss/2025a',
            'wget https://mvapich.cse.ohio-state.edu/download/mvapich/osu-micro-benchmarks-7.5.tar.gz',
            'tar xzf osu-micro-benchmarks-7.5.tar.gz',
            'cd osu-micro-benchmarks-7.5',
        ]
        self.build_system.max_concurrency = 8

    @sanity_function
    def validate_build(self):
        bindir = os.path.join(self.stagedir, 'osu-micro-benchmarks-7.5',
                              'c', 'mpi', 'pt2pt', 'standard')
        return sn.all([
            sn.path_exists(os.path.join(bindir, 'osu_latency')),
            sn.path_exists(os.path.join(bindir, 'osu_bw')),
        ])


@rfm.simple_test
class local_compilation_test(osu_base_test):
    '''Run tests using OSU compiled from source'''
    descr = 'OSU Performance Test using binaries compiled from source'
    tags = {'local'}
    valid_prog_environs = ['local-compilation']
    osu_build = fixture(OSUBuildLocal, scope='environment')
    prerun_cmds = [
        'module load env/testing/2025a',
        'module load toolchain/foss/2025a',
    ]

    @run_after('setup')
    def set_binaries_dir(self):
        self.osu_binaries_dir = os.path.join(
            self.osu_build.stagedir,
            'osu-micro-benchmarks-7.5', 'c', 'mpi', 'pt2pt', 'standard')

EB_CONFIG = 'OSU-Micro-Benchmarks-7.5-gompi-2025a.eb'
EB_MODULE = 'perf/OSU-Micro-Benchmarks/7.5-gompi-2025a'

class OSUBuildEasyBuild(rfm.CompileOnlyRegressionTest):
    '''Build OSU Micro-Benchmarks 7.5 with EasyBuild (gompi/2025a)'''
    descr = 'Build OSU Micro-Benchmarks 7.5 with EasyBuild'
    valid_systems = ['*']
    valid_prog_environs = ['EasyBuild-compilation']
    build_system = 'CustomBuild'
    sourcesdir = None
    build_locally = False

    @run_before('compile')
    def prepare_build(self):
        self.prebuild_cmds = [
            'module load env/testing/2025a',
            'module load tools/EasyBuild/5.4.1',
        ]
        self.build_system.commands = [
            f'eb {EB_CONFIG} --robot --rebuild --installpath={self.stagedir}/easybuild '
            f'--buildpath=/tmp/$USER/eb-build --sourcepath={self.stagedir}/easybuild/sources',
        ]

    @sanity_function
    def validate_build(self):
        bindir = os.path.join(self.stagedir, 'easybuild', 'software',
                              'OSU-Micro-Benchmarks', '7.5-gompi-2025a',
                              'libexec', 'osu-micro-benchmarks', 'mpi',
                              'pt2pt')
        return sn.all([
            sn.path_exists(os.path.join(bindir, 'osu_latency')),
            sn.path_exists(os.path.join(bindir, 'osu_bw')),
        ])


@rfm.simple_test
class easybuild_test(osu_base_test):
    '''Run tests using OSU built with EasyBuild'''
    descr = 'OSU Performance Test using binaries built with EasyBuild'
    tags = {'easybuild'}
    valid_prog_environs = ['EasyBuild-compilation']
    osu_binaries_dir = ''
    osu_build = fixture(OSUBuildEasyBuild, scope='environment')

    @run_after('setup')
    def set_prerun(self):
        self.prerun_cmds = [
            'module load env/testing/2025a',
            f'module use {self.osu_build.stagedir}/easybuild/modules/all',
            f'module load {EB_MODULE}',
            'which osu_latency',
            'taskset -cp $$',
        ]
