# Author: Edward Hartnett, Intelligent Data Design, Inc.
#
# No-op theia-server: starts, logs its configuration, idles until
# SIGINT/SIGTERM, then exits 0. Real ingestion lands in a later sprint
# (see docs/theia-server.md, "Evolution path").

import argparse
import logging
import signal
import sys
import threading

from theia import __version__

log = logging.getLogger("theia.server")

_shutdown = threading.Event()


def _handle_signal(signum, frame):
    log.info("received signal %d, shutting down", signum)
    _shutdown.set()


def main():
    parser = argparse.ArgumentParser(
        prog="theia-server",
        description="Theia data management server (no-op skeleton).")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    parser.add_argument("--config", metavar="PATH",
                        help="configuration file (accepted, not yet used)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO,
                        format="%(name)s: %(levelname)s: %(message)s")
    log.info("theia-server %s starting (config=%s)",
             __version__, args.config or "none")

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    _shutdown.wait()
    log.info("theia-server stopped")
    sys.exit(0)


if __name__ == "__main__":
    main()
