import os
import reframe as rfm
import reframe.utility.sanity as sn


@rfm.simple_test
class OSUBuildLocal(rfm.CompileOnlyRegressionTest):
    descr = 'Build OSU Micro-Benchmarks 7.5 from source with foss/2025a'
    valid_systems = ['aion:batch', 'iris:batch']
    valid_prog_environs = ['local-compilation']
    build_system = 'Autotools'
    sourcesdir = None

    @run_before('compile')
    def prepare_build(self):
        self.prebuild_cmds = [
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
