"""Bounded, single-process workloads for an explicitly approved Docker lab."""

import argparse
import logging
import math
import signal
import time


MIB = 1024 * 1024
STOP_REQUESTED = False


def bounded_float(minimum, maximum):
    def parse(value):
        try:
            result = float(value)
        except ValueError as exc:
            raise argparse.ArgumentTypeError('must be a number') from exc
        if not math.isfinite(result) or not minimum <= result <= maximum:
            raise argparse.ArgumentTypeError('must be between %s and %s' % (minimum, maximum))
        return result
    return parse


def bounded_int(minimum, maximum):
    def parse(value):
        try:
            result = int(value)
        except ValueError as exc:
            raise argparse.ArgumentTypeError('must be an integer') from exc
        if not minimum <= result <= maximum:
            raise argparse.ArgumentTypeError('must be between %s and %s' % (minimum, maximum))
        return result
    return parse


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['idle', 'cpu', 'memory'], nargs='?', default='idle')
    parser.add_argument('--duration', type=bounded_float(0.1, 30), default=20.0,
                        help='wall-clock seconds, 0.1..30 (default: 20)')
    parser.add_argument('--max-mib', type=bounded_int(1, 64),
                        help='required in memory mode: explicit payload ceiling, 1..64 MiB')
    parser.add_argument('--step-mib', type=bounded_int(1, 4), default=1,
                        help='memory allocation step, 1..4 MiB (default: 1)')
    parser.add_argument('--interval', type=bounded_float(0.25, 5), default=1.0,
                        help='seconds between memory steps, 0.25..5 (default: 1)')
    args = parser.parse_args(argv)
    if args.mode == 'memory':
        if args.max_mib is None:
            parser.error('memory mode requires --max-mib; no unlimited allocation is allowed')
        if args.step_mib > args.max_mib:
            parser.error('--step-mib must not exceed --max-mib')
    elif args.max_mib is not None:
        parser.error('--max-mib is only valid in memory mode')
    return args


def request_stop(signum, frame):
    global STOP_REQUESTED
    STOP_REQUESTED = True


def idle(deadline):
    while not STOP_REQUESTED:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(0.25, remaining))


def cpu(deadline):
    value = 1
    batches = 0
    next_log = time.monotonic() + 5
    while not STOP_REQUESTED and time.monotonic() < deadline:
        # Fixed-size integer arithmetic, not cryptography or growing big integers.
        for _ in range(4096):
            value = (value * 1664525 + 1013904223) & 0xffffffff
        batches += 1
        now = time.monotonic()
        if now >= next_log:
            logging.info('progress mode=cpu batches=%d checksum=%d', batches, value)
            next_log = now + 5
    logging.info('result mode=cpu batches=%d checksum=%d', batches, value)


def memory(deadline, ceiling_mib, step_mib, interval):
    chunks = []
    allocated = 0
    ceiling = ceiling_mib * MIB
    step = step_mib * MIB
    next_allocation = time.monotonic()
    while not STOP_REQUESTED and time.monotonic() < deadline:
        now = time.monotonic()
        if allocated < ceiling and now >= next_allocation:
            amount = min(step, ceiling - allocated)
            chunk = bytearray(amount)
            # Touch each page; keep each chunk referenced for the observation.
            for offset in range(0, amount, 4096):
                chunk[offset] = 1
            chunks.append(chunk)
            allocated += amount
            logging.info('progress mode=memory payload_mib=%.1f ceiling_mib=%d',
                         allocated / MIB, ceiling_mib)
            # No catch-up bursts if CPU scheduling delayed the previous step.
            next_allocation = time.monotonic() + interval
        remaining = deadline - time.monotonic()
        if remaining > 0:
            time.sleep(min(0.1, remaining))
    logging.info('result mode=memory held_payload_mib=%.1f chunks=%d', allocated / MIB, len(chunks))
    # All chunks remain referenced until this function returns.


def main(argv=None):
    args = arguments(argv)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    start = time.monotonic()
    logging.info('start mode=%s duration_seconds=%.1f max_mib=%s',
                 args.mode, args.duration, args.max_mib)
    try:
        deadline = start + args.duration
        if args.mode == 'idle':
            idle(deadline)
        elif args.mode == 'cpu':
            cpu(deadline)
        else:
            memory(deadline, args.max_mib, args.step_mib, args.interval)
    except MemoryError:
        logging.error('Python allocation failed; stop and inspect limits/state, do not increase limits automatically')
        return 1
    logging.info('finish mode=%s reason=%s elapsed_seconds=%.3f', args.mode,
                 'signal' if STOP_REQUESTED else 'duration', time.monotonic() - start)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
