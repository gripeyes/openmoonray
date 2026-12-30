#!/usr/bin/env python3
"""Exercise the hosted RenderTasks scheduler with Houdini's oneTBB."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parents[2] / "moonray/moonray/lib/rendering/rndr/RenderFramePasses.cc"
HOUDINI = Path(os.environ.get("HOUDINI_INSTALL_DIR", ".")) / "Frameworks/Houdini.framework/Versions/Current"
PRELUDE = r"""
#include <array>
#include <atomic>
#include <cassert>
#include <cerrno>
#include <cstdlib>
#include <functional>
#include <future>
#include <pthread.h>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
#include <tbb/global_control.h>
#include <tbb/task_group.h>

namespace {
int failOrdinal;
int attempts;
int created;
std::atomic<int> joined{0};
std::array<pthread_t, 4> workers{};
std::array<bool, 4> reaped{};

int createWithFault(pthread_t* thread, const pthread_attr_t* attr,
                    void* (*entry)(void*), void* arg)
{
    if (++attempts == failOrdinal) return EAGAIN;
    const int result = pthread_create(thread, attr, entry, arg);
    assert(result == 0 && "unexpected system pthread_create failure");
    workers.at(created++) = *thread;
    return result;
}

int recordJoin(pthread_t thread, void** value)
{
    for (int i = 0; i < created; ++i) {
        if (!reaped[i] && pthread_equal(workers[i], thread)) {
            const int result = pthread_join(thread, value);
            assert(result == 0);
            reaped[i] = true;
            ++joined;
            return result;
        }
    }
    assert(false && "unexpected or duplicate join");
    return EINVAL;
}
}

#define pthread_create createWithFault
#define pthread_join recordJoin
"""
TEST = r"""
#undef pthread_create
#undef pthread_join

int main(int argc, char** argv)
{
    assert(argc == 4);
    const int lanes = std::atoi(argv[1]);
    failOrdinal = std::atoi(argv[2]);
    const bool throwFromLane = std::atoi(argv[3]) == 1;
    tbb::global_control limit(tbb::global_control::max_allowed_parallelism, 1);
    std::array<std::atomic<int>, 4> executions;
    for (auto& count : executions) std::atomic_init(&count, 0);
    std::atomic<int> arrived{0};
    std::atomic<int> finished{0};
    RenderTasks tasks(true);
    for (int lane = 0; lane < lanes; ++lane) {
        tasks.run([&, lane] {
            if (failOrdinal) {
                assert(joined.load() == failOrdinal - 1 &&
                       "a render job entered before all partial workers were joined");
            }
            assert(++executions[lane] == 1);
            ++arrived;
            // Reproduce the renderer's all-lanes barrier.
            while (arrived.load() != lanes) std::this_thread::yield();
            ++finished;
            if (throwFromLane && lane == 0) throw std::runtime_error("worker test");
        });
    }
    bool caught = false;
    try {
        const bool ok = tasks.wait();
        assert(ok == !failOrdinal);
    } catch (const std::runtime_error& error) {
        assert(std::string(error.what()) == "worker test");
        caught = true;
    }
    assert(caught == (throwFromLane && !failOrdinal));
    const int expected = failOrdinal ? 0 : lanes;
    assert(arrived.load() == expected && finished.load() == expected);
    for (int lane = 0; lane < lanes; ++lane) assert(executions[lane].load() == (failOrdinal ? 0 : 1));
    assert(attempts == (failOrdinal ? failOrdinal : lanes - 1));
    assert(created == (failOrdinal ? failOrdinal - 1 : lanes - 1));
    assert(joined.load() == created);
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--houdini-version-dir", type=Path, default=HOUDINI)
    args = parser.parse_args()
    source = args.source.read_text()
    start = source.index("class RenderTasks\n{")
    end = source.index("\n};", start) + len("\n};")
    definition = source[start:end]
    houdini = args.houdini_version_dir.resolve()
    include = houdini / "Resources/toolkit/include"
    libraries = houdini / "Libraries"
    tbb = libraries / "libtbb.12.15.dylib"
    for path in (include / "tbb/task_group.h", tbb):
        if not path.is_file():
            raise SystemExit(f"Missing Houdini dependency: {path}")
    with tempfile.TemporaryDirectory(prefix="worker-test-", dir=Path(os.environ["WORK"])) as tmp:
        tmp = Path(tmp)
        cpp = tmp / "worker-test.cc"
        cpp.write_text(f"{PRELUDE}\nnamespace {{\n{definition}\n}}\n{TEST}")
        binary = tmp / "worker-test"
        subprocess.run(
            ["/usr/bin/clang++", "-std=c++17", "-Wall", "-Wextra",
             "-I", str(include), str(cpp), str(tbb), "-Wl,-rpath," + str(libraries),
             "-o", str(binary)],
            check=True,
            timeout=30,
        )
        for lanes in range(1, 5):
            for failure in range(lanes):
                for throws in (0, 1):
                    case = f"lanes={lanes} create_failure={failure} exception={throws}"
                    try:
                        subprocess.run(
                            [str(binary), str(lanes), str(failure), str(throws)],
                            check=True,
                            timeout=5,
                        )
                    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
                        raise SystemExit(f"FAIL {case}: {error}") from error
                    print(f"PASS {case}")


if __name__ == "__main__":
    main()
