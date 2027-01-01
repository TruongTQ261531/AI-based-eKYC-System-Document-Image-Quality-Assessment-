"""Linux clean-room runner. Deny new sockets in this process and all descendants."""
import ctypes as c
import errno
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile

def isolate():
    lib = c.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = c.c_void_p
    ctx = c.c_void_p(lib.seccomp_init(0x7fff0000))
    if not ctx or c.CDLL(None).prctl(38, 1, 0, 0, 0):
        raise RuntimeError("cannot set no_new_privs")
    for name in (b"socket", b"connect", b"io_uring_setup"):
        nr = lib.seccomp_syscall_resolve_name(name)
        if nr < 0 or lib.seccomp_rule_add(ctx, 0x50000 | errno.EPERM, nr, 0):
            raise RuntimeError("filter installation failed")
    if lib.seccomp_load(ctx):
        raise RuntimeError("seccomp failed")
    try:
        socket.socket()
    except PermissionError as e:
        if e.errno == errno.EPERM:
            print("OFFLINE socket creation denied (EPERM), inherited by children", flush=True)
            return
    raise RuntimeError("socket probe failed")

if __name__ == "__main__":
    isolate()
    with tempfile.TemporaryDirectory() as home:
        env = dict(PATH=str(Path(sys.executable).parent)+":/usr/bin:/bin", HOME=home,
                   TMPDIR=home, LANG="C.UTF-8", PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
                   OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        sys.exit(subprocess.call([sys.executable, "-B", *sys.argv[1:]], env=env, stdin=subprocess.DEVNULL))
