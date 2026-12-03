# Author: Edward Hartnett, Intelligent Data Design, Inc.
#
# No-op theia-client: full argument surface for `send` per
# docs/theia-client.md. Validates arguments and exits; it does not yet
# package or deliver anything.

import argparse
import sys

from theia import __version__

_ENVELOPE_FLAGS = ["--station", "--product-type", "--product-version",
                   "--instrument", "--obs-time", "--quality"]


def _build_parser():
    parser = argparse.ArgumentParser(
        prog="theia-client",
        description="Deliver product files to a Theia server "
                    "(no-op skeleton).")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    send = sub.add_parser("send", help="send a product delivery")
    send.add_argument("--uuid",
                      help="delivery UUID (generated if not given)")
    send.add_argument("--station", help="station ID, e.g. ml")
    send.add_argument("--product-type")
    send.add_argument("--product-version", type=int)
    send.add_argument("--site")
    send.add_argument("--instrument")
    send.add_argument("--obs-time",
                      help="observation time, e.g. 2026-12-03T14:22:00Z")
    send.add_argument("--quality")
    send.add_argument("--priority", choices=["p1", "p2"], default="p2",
                      help="P1 space-weather fast path or P2 bulk "
                           "(default: p2)")
    send.add_argument("--manifest", metavar="JSON",
                      help="manifest describing a batch delivery")
    send.add_argument("--dir", metavar="PATH",
                      help="directory containing files named in --manifest")
    send.add_argument("files", nargs="*", metavar="FILE")
    return parser


def _check_send(parser, args):
    if args.manifest:
        return
    missing = [f for f in _ENVELOPE_FLAGS
               if getattr(args, f[2:].replace("-", "_")) is None]
    if missing:
        parser.error(
            f"send requires a --manifest or all envelope flags; "
            f"missing: {', '.join(missing)}")
    if not args.files:
        parser.error("send requires at least one FILE, or --manifest")


def main():
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "send":
        _check_send(parser, args)
        if args.manifest:
            print(f"theia-client: would send manifest {args.manifest} "
                  f"(dir={args.dir or '.'})")
        else:
            print(f"theia-client: would send "
                  f"{args.product_type} v{args.product_version} "
                  f"from {args.station}/{args.instrument} "
                  f"obs={args.obs_time} quality={args.quality} "
                  f"priority={args.priority} "
                  f"uuid={args.uuid or 'generated'} "
                  f"files={args.files}")
        sys.exit(0)

    parser.print_help()
    sys.exit(0)


if __name__ == "__main__":
    main()
