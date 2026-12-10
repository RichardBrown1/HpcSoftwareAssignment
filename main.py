import os
import reframe as rfm
import reframe.utility.sanity as sn
import reframe.utility.typecheck as typ
from reframe.core.backends import getlauncher

#TODO remove this
#Uname Sanity Test {{{
@rfm.simple_test
class UnameTest(rfm.RunOnlyRegressionTest):
    valid_systems = ['*']
    valid_prog_environs = ['*']
    executable = 'uname'

    @sanity_function
    def validate(self):
        return sn.assert_found(r'Linux', self.stdout)

@rfm.simple_test
class ModuleSystemExistsTest(rfm.RunOnlyRegressionTest):
    valid_systems = ['*']
    valid_prog_environs = ['*']
    use_mpi_launcher = False
    executable = 'module'
    executable_opts = ['--version']
    shebang = '#!/bin/bash -l'
    init = 'source /etc/profile.d/lmod.sh'   # path as on the compute nodes
    prerun_cmds   = [init]
    #executable = 'bash'
    #executable_opts = ['-lc', '"module --version"']

    @run_before('run')
    def no_srun(self):
        self.job.launcher = getlauncher('local')()

    @sanity_function
    def validate(self):
        return sn.assert_found(r'.*Modules based on Lua.*', self.stderr)  #lmod prints to stderr and not stdout
# }}}



#TODO consider moving this to osu_base_test
#OSU Binary Exists {{{
class binary_exists_test(rfm.RunOnlyRegressionTest):
    '''Test to see if the binary exists'''
    valid_systems = ['*']
    valid_prog_environs = ['*']
    benchmark = variable(str)
    pattern = variable(str)

    @run_after('setup')
    def set_exec(self):
        self.executable = self.benchmark
        self.executable_opts = ['--version']

    @sanity_function
    def validate_test(self):
        return sn.assert_found(self.pattern, self.stdout)

@rfm.simple_test
class osu_latency_binary_exists_test(binary_exists_test):
    descr = 'OSU latency binary exists test'
    benchmark = 'osu_latency'
    pattern = '# OSU MPI Latency Test'

@rfm.simple_test
class osu_bandwidth_binary_exists_test(binary_exists_test):
    descr = 'OSU bandwidth binary exists test'
    benchmark = 'osu_bw'
    pattern = '# OSU MPI Bandwidth Test'

# }}}


#TODO actually write the tests this is modified from the reframe website
class osu_base_test(rfm.RunOnlyRegressionTest):
    '''Base class of OSU benchmarks runtime tests'''

    valid_systems = ['*']
    valid_prog_environs = ['*']
    num_tasks = 2
    num_tasks_per_node = 1

    benchmark_info = parameter([('osu_latency', 'latency'), ('osu_bw', 'bandwidth')])

    @run_after('init')
    def unpack_benchmark_info(self):
        self.benchmark, self.metric = self.benchmark_info

    @run_after('setup')
    def set_exec(self):
        self.executable = self.benchmark
        self.executable_opts = ['--version']

    @sanity_function
    def validate_test(self):
        pattern = ''
        if self.metric == 'latency':
            pattern = '# OSU MPI Latency Test'
        else:
            pattern = '# OSU MPI Bandwidth Test'
        return sn.assert_found(pattern , self.stdout)

    @run_before('run')
    def prepare_run(self):
        self.executable = 'mpirun'
        self.executable_opts = [
            '-np', '2',
            os.path.join(self.osu_binaries_dir, self.benchmark),
            '-x', '100', '-i', '1000'
        ]

    def _extract_metric(self, size):
        return sn.extractsingle(rf'^{size}\s+(\S+)', self.stdout, 1, float)

    @run_before('performance')
    def set_perf_vars(self):
        make_perf = sn.make_performance_function
        if self.metric == 'latency':
            self.perf_variables = {
                'latency': make_perf(self._extract_metric(8), 'us')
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
    valid_prog_environs = ['*']
    kind = 'module'
    osu_binaries_dir = '' 
    modules = ['env/testing/2025a', 
            'devel/ReFrame',
            'perf/OSU-Micro-Benchmarks']

    @run_after('setup')
    def set_cmds(self):
        self.executable = self.benchmark
        self.executable_opts = ['--version']
        self.prebuild_cmds = [
            'module add env/testing/2025a',
            'module add devel/ReFrame',
            'module add perf/OSU-Micro-Benchmarks',
            'module add mpi/OpenMPI',
        ]
    