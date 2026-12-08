import os
import reframe as rfm
import reframe.utility.sanity as sn
import reframe.utility.typecheck as typ
import socket

#region Environment Sanity Tests {{{
@rfm.simple_test
class UnameTest(rfm.RunOnlyRegressionTest):
    valid_systems = ['*']
    valid_prog_environs = ['*']
    executable = 'uname'

    @sanity_function
    def validate(self):
        return sn.assert_found(r'Linux', self.stdout)
#endregion }}}

@rfm.simple_test
class HostnameTest(rfm.RunOnlyRegressionTest):
    valid_systems = ['aion']
    valid_prog_environs = ['*']
    executable = 'hostname'

    @sanity_function
    def validate(self):
        return sn.assert_found('^aion-[0-9]{4}$', self.stdout)

@rfm.simple_test
class ModuleSystemExistsTest(rfm.RunOnlyRegressionTest):
    valid_systems = ['aion']
    valid_prog_environs = ['*']
    executable = 'bash'
    executable_opts = ['-lc', '"module --version"']

    @sanity_function
    def validate(self):
        return sn.assert_found(r'.*Modules based on Lua.*', self.stderr)  #lmod prints to stderr and not stdout

#endregion }}}

#TODO consider moving this to osu_base_test
#region OSU Binary Exists {{{
#class binary_exists_test(rfm.RunOnlyRegressionTest):
#    '''Test to see if the binary exists'''
#    valid_systems = ['*']
#    valid_prog_environs = ['*']
#    benchmark = variable(str)
#    pattern = variable(str)
#
#    @run_after('setup')
#    def set_exec(self):
#        self.executable = self.benchmark
#        self.executable_opts = ['--version']
#
#    @sanity_function
#    def validate_test(self):
#        return sn.assert_found(self.pattern, self.stdout)
#
#@rfm.simple_test
#class osu_latency_binary_exists_test(binary_exists_test):
#    descr = 'OSU latency binary exists test'
#    benchmark = 'osu_latency'
#    pattern = '# OSU MPI Latency Test'
#
#@rfm.simple_test
#class osu_bandwidth_binary_exists_test(binary_exists_test):
#    descr = 'OSU bandwidth binary exists test'
#    benchmark = 'osu_bw'
#    pattern = '# OSU MPI Bandwidth Test'

#endregion }}}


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

#region Existing Module {{{
@rfm.simple_test
class existing_module_test(osu_base_test):
    '''Run tests using module system'''
    descr = 'OSU Performance Test using Existing Modules'
    tags = {'module'}
    valid_prog_environs = ['existing_module']
    kind = 'module'
    osu_binaries_dir = ''; #should be in PATH
#endregion }}}

#region Build From Source {{{    
class OSUBuildLocal(rfm.CompileOnlyRegressionTest):
    descr = 'Build OSU Micro-Benchmarks 7.5 from source with foss/2025a'
    valid_systems = ['aion:batch', 'iris:batch']
    valid_prog_environs = ['local-compilation']
    build_system = 'Autotools'
    sourcesdir = None
    build_locally = False
    modules = ['toolchain/foss/2025a', 'env/testing/2025a', 'mpi/OpenMPI',  'toolchain/foss/2025a', 'devel/ReFrame']

    @run_before('compile')             
    def prepare_build(self):           
        print(socket.gethostname())    
        self.prebuild_cmds = [
            'set +e',
            'source /etc/profile',
            'set -e'
            'module add env/testing/2025a',
            'module add toolchain/foss/2025a',
            'module add devel/ReFrame',
            'module add mpi/OpenMPI',
            'wget https://mvapich.cse.ohio-state.edu/download/mvapich/osu-micro-benchmarks-7.5.tar.gz',
            'tar xzf osu-micro-benchmarks-7.5.tar.gz',
            'cd osu-micro-benchmarks-7.5',
        ]
        self.build_system.max_concurrency = 8
        self.bindir = os.path.join(self.stagedir, 'osu-micro-benchmarks-7.5',
                              'c', 'mpi', 'pt2pt', 'standard')

    @sanity_function
    def validate_build(self):
        return sn.all([
            sn.path_exists(os.path.join(self.bindir, 'osu_latency')),
            sn.path_exists(os.path.join(self.bindir, 'osu_bw')),
        ])

@rfm.simple_test
class from_source_test(osu_base_test):
    '''Run tests from source'''
    descr = 'Build OSU Micro-Benchmarks 7.5 from source with foss/2025a'
    valid_prog_environs = ['local-compilation']
    build_system = 'Autotools'
    sourcesdir = None
    osu_build_local = fixture(OSUBuildLocal, scope='environment')

    @run_after('setup')
    def get_osu_binaries_dir(self):
        self.osu_binaries_dir = self.osu_build_local.bindir

#endregion }}}

