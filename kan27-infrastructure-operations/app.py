"""Single-writer counter API with explicit container-local lab controls."""

import argparse
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import logging
import os
from pathlib import Path
import signal
import stat
import tempfile


STATE = Path('/data/counter.json')
MARKER = Path('/tmp/kan27-unhealthy')
MAX_COUNTER = (1 << 63) - 1
MAX_STATE_BYTES = 4096


class StateError(Exception):
    """Persisted state or local health control cannot be safely used."""


def validate_state(value):
    if (not isinstance(value, dict) or set(value) != {'counter'}
            or type(value['counter']) is not int
            or not 0 <= value['counter'] <= MAX_COUNTER):
        raise StateError('Invalid counter state schema or range')
    return value['counter']


def read_counter():
    try:
        with STATE.open('rb') as stream:
            raw = stream.read(MAX_STATE_BYTES + 1)
        if len(raw) > MAX_STATE_BYTES:
            raise StateError('Counter state exceeds size limit')
        return validate_state(json.loads(raw))
    except (OSError, ValueError, RecursionError) as exc:
        raise StateError('Counter state unreadable or malformed') from exc


def write_counter(counter):
    validate_state({'counter': counter})
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                                         dir=STATE.parent, prefix='.counter-',
                                         delete=False) as stream:
            temporary = Path(stream.name)
            json.dump({'counter': counter}, stream)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, STATE)
        temporary = None
        directory_fd = os.open(STATE.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    except OSError as exc:
        raise StateError('Counter state could not be durably written') from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except OSError:
                logging.exception('Temporary state cleanup failed')


def initialize_state():
    try:
        STATE.lstat()
    except FileNotFoundError:
        write_counter(0)
    except OSError as exc:
        raise StateError('Counter state could not be inspected') from exc
    read_counter()


def marker_present():
    try:
        metadata = MARKER.lstat()
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise StateError('Health marker could not be inspected') from exc
    if not stat.S_ISREG(metadata.st_mode):
        raise StateError('Unexpected health marker type; inspect before changing it')
    return True


def set_marker(unhealthy):
    present = marker_present()
    if unhealthy and not present:
        # Exclusive creation: do not overwrite an unexpected existing entry.
        fd = os.open(MARKER, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(fd)
    elif not unhealthy and present:
        MARKER.unlink()
    print(json.dumps({'marker': 'present' if unhealthy else 'absent'}))


def empty_body(headers):
    lengths = headers.get_all('Content-Length') or []
    return (headers.get_all('Transfer-Encoding') is None
            and (not lengths or (len(lengths) == 1 and lengths[0].strip() == '0')))


class Handler(BaseHTTPRequestHandler):
    ROUTES = {'/health': 'GET, HEAD', '/counter': 'GET, HEAD', '/increment': 'POST'}

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def respond(self, status, body, allow=None):
        encoded = json.dumps(body).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(encoded)))
        self.send_header('Connection', 'close')
        if allow is not None:
            self.send_header('Allow', allow)
        self.end_headers()
        self.close_connection = True
        if getattr(self, 'command', '') != 'HEAD':
            self.wfile.write(encoded)

    def send_error(self, code, message=None, explain=None):
        # Base handler otherwise produces HTML and 501 for unimplemented methods.
        if code == 501:
            if getattr(self, 'path', '') in self.ROUTES:
                self.respond(405, {'error': 'method not allowed'}, self.ROUTES[self.path])
            else:
                self.respond(404, {'error': 'not found'})
        else:
            self.respond(code, {'error': self.responses.get(code, ('request error',))[0]})

    def dispatch(self):
        allowed = self.ROUTES.get(self.path)
        if allowed is None:
            self.respond(404, {'error': 'not found'})
            return
        if self.command not in allowed.split(', '):
            self.respond(405, {'error': 'method not allowed'}, allowed)
            return
        if self.command == 'POST' and not empty_body(self.headers):
            self.respond(400, {'error': 'POST /increment requires an empty body'})
            return
        try:
            counter = read_counter()
            if self.path == '/health':
                if marker_present():
                    self.respond(503, {'status': 'unhealthy', 'reason': 'lab marker'})
                else:
                    self.respond(200, {'status': 'healthy'})
            elif self.path == '/counter':
                self.respond(200, {'counter': counter})
            elif counter == MAX_COUNTER:
                self.respond(409, {'error': 'counter limit reached'})
            else:
                write_counter(counter + 1)
                self.respond(200, {'counter': counter + 1})
        except StateError:
            logging.exception('State or health control error')
            self.respond(503, {'error': 'state unavailable; inspect before retrying'})

    do_GET = dispatch
    do_HEAD = dispatch
    do_POST = dispatch


def graceful_stop(signum, frame):
    raise SystemExit(0)


def lab_failure(signum, frame):
    raise SystemExit(42)


def serve():
    signal.signal(signal.SIGTERM, graceful_stop)
    signal.signal(signal.SIGINT, graceful_stop)
    signal.signal(signal.SIGUSR1, lab_failure)
    initialize_state()
    server = HTTPServer(('0.0.0.0', 8000), Handler)
    try:
        logging.info('KAN-27 API listening on port 8000')
        server.serve_forever()
    finally:
        server.server_close()


def healthcheck():
    connection = http.client.HTTPConnection('127.0.0.1', 8000, timeout=2)
    try:
        connection.request('GET', '/health')
        response = connection.getresponse()
        if response.status != 200 or json.loads(response.read()) != {'status': 'healthy'}:
            raise ValueError('API is not healthy')
    finally:
        connection.close()


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', nargs='?', default='serve',
                        choices=['serve', 'healthcheck', 'mark-unhealthy', 'mark-healthy'])
    return parser.parse_args(argv)


def main(argv=None):
    command = arguments(argv).command
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')
    try:
        if command == 'serve':
            serve()
        elif command == 'healthcheck':
            healthcheck()
        else:
            set_marker(command == 'mark-unhealthy')
    except (StateError, OSError, ValueError, http.client.HTTPException):
        logging.exception('Command failed; existing counter state was not reset')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
