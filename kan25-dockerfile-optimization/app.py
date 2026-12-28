"""Shared Flask application for a local Dockerfile comparison, not production."""

import logging
import os
import signal

from flask import Flask, jsonify
from werkzeug.serving import make_server


app = Flask(__name__)


@app.get('/health')
def health():
    return jsonify(status='healthy'), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify(error='not found'), 404


def application_port():
    try:
        port = int(os.environ.get('APP_PORT', '8000'))
    except ValueError as exc:
        raise ValueError('APP_PORT must be an integer') from exc
    if not 1 <= port <= 65535:
        raise ValueError('APP_PORT must be between 1 and 65535')
    return port


def stop_server(signum, frame):
    raise SystemExit(0)


def main():
    logging.basicConfig(level=logging.INFO)
    signal.signal(signal.SIGTERM, stop_server)
    # No debug mode or auto-reloader; one foreground process in both images.
    server = make_server('0.0.0.0', application_port(), app)
    try:
        logging.info('KAN-25 Flask lab listening on port %s', server.server_port)
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
