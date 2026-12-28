"""Single-process educational counter API; one writer per data directory."""

import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import logging
import os
from pathlib import Path
import signal
import sys
import tempfile


STATE_FILE = Path('/data/counter.json')


class StateError(Exception):
    """State cannot be read, validated, or safely persisted."""


def read_counter():
    try:
        with STATE_FILE.open('r', encoding='utf-8') as stream:
            state = json.load(stream)
    except (OSError, ValueError) as exc:
        raise StateError('Counter state could not be read or parsed') from exc
    if (not isinstance(state, dict) or set(state) != {'counter'}
            or type(state['counter']) is not int or state['counter'] < 0):
        raise StateError('Counter state has an invalid schema')
    return state['counter']


def write_counter(value):
    temporary = None
    try:
        # Same-directory replacement avoids exposing a partially written JSON file.
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                                         dir=STATE_FILE.parent,
                                         prefix='.counter-', delete=False) as stream:
            temporary = Path(stream.name)
            json.dump({'counter': value}, stream)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, STATE_FILE)
        temporary = None
        # Persist the directory entry on the Linux volume filesystem as well.
        directory_fd = os.open(STATE_FILE.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    except OSError as exc:
        raise StateError('Counter state could not be durably saved') from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except OSError:
                logging.exception('Could not remove temporary state file')


def initialize_state():
    # Only first startup without a file initializes state. Corruption is an error.
    try:
        STATE_FILE.lstat()
    except FileNotFoundError:
        write_counter(0)
    except OSError as exc:
        raise StateError('Counter state could not be inspected') from exc
    read_counter()


class CounterHandler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def respond(self, status, payload):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ('/health', '/counter'):
            self.respond(404, {'error': 'not found'})
            return
        try:
            value = read_counter()
        except StateError:
            logging.exception('State read failed')
            self.respond(503, {'error': 'state unavailable'})
            return
        self.respond(200, {'status': 'healthy'} if self.path == '/health'
                     else {'counter': value})

    def do_POST(self):
        if self.path != '/increment':
            self.respond(404, {'error': 'not found'})
            return
        # No request body is needed. Reject bodies rather than ignore input.
        if self.headers.get('Transfer-Encoding') is not None or self.headers.get('Content-Length', '0') != '0':
            self.respond(400, {'error': 'send POST with no body'})
            return
        try:
            value = read_counter() + 1
            write_counter(value)
        except StateError:
            logging.exception('Increment failed')
            self.respond(503, {'error': 'state unavailable; inspect before retrying'})
            return
        self.respond(200, {'counter': value})


def healthcheck():
    connection = http.client.HTTPConnection('127.0.0.1', 8000, timeout=2)
    try:
        connection.request('GET', '/health')
        response = connection.getresponse()
        if response.status != 200 or json.loads(response.read()) != {'status': 'healthy'}:
            raise ValueError('Unhealthy response')
    finally:
        connection.close()


def stop_server(signum, frame):
    raise SystemExit(0)


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(message)s')
    signal.signal(signal.SIGTERM, stop_server)
    try:
        initialize_state()
        server = HTTPServer(('0.0.0.0', 8000), CounterHandler)
    except (StateError, OSError):
        logging.exception('Startup failed; existing state was not reset')
        return 1
    try:
        logging.info('Counter API listening on port 8000')
        server.serve_forever()
    finally:
        server.server_close()
    return 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--healthcheck']:
        try:
            healthcheck()
        except (OSError, ValueError, http.client.HTTPException):
            logging.exception('Healthcheck failed')
            sys.exit(1)
    elif sys.argv[1:]:
        sys.exit('Usage: python app.py [--healthcheck]')
    else:
        sys.exit(main())
