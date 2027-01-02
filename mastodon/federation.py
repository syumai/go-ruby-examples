"""Two independent copies of the server, with only loopback HTTP between them."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import time
from contextlib import ExitStack
from http.client import HTTPConnection
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlencode


class Node:
    def __init__(self, stack, port, peer, secret):
        self.port = port
        self.cookies = SimpleCookie()
        self.password = secrets.token_hex(18)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        shutil.copy2('server', self.root)
        config = dict(LOCAL_DOMAIN=f'localhost:{port}', MASTODON_PEER=f'localhost:{peer}',
                      GRUBY_INBOX_TOKEN=secret, MASTODON_DEMO_PASSWORD=self.password)
        cmd = ['./server', '-jobs', '150', '-inbox-port', str(peer)]
        for name in config:
            cmd.extend(['-env', name])
        self.errors = stack.enter_context(tempfile.TemporaryFile())
        self.proc = subprocess.Popen(cmd, cwd=self.root, stdout=subprocess.DEVNULL, stderr=self.errors,
                                     env=dict(config, PATH='', ADDR=f'127.0.0.1:{port}'))
        stack.callback(self.close)

    def close(self):
        self.proc.terminate()
        try:
            self.proc.wait(15)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.errors.seek(0)
        errors = self.errors.read().decode()
        if errors:
            print(errors)
            assert not any(line.startswith(('job:', 'job delivery')) for line in errors.splitlines())

    def request(self, path, params=None, expected=200, **headers):
        conn = HTTPConnection('127.0.0.1', self.port, timeout=420)
        headers['Host'] = f'localhost:{self.port}'
        headers['Cookie'] = self.cookies.output(header='', sep=';').strip()
        body = None
        if params is not None:
            body = urlencode(params)
            headers['Content-Type'] = 'application/x-www-form-urlencoded'
        try:
            conn.request('POST' if body is not None else 'GET', path, body, headers)
            res = conn.getresponse()
            for key, value in res.getheaders():
                if key.lower() == 'set-cookie':
                    self.cookies.load(value)
            data = res.read().decode()
            print(self.port, path, res.status, flush=True)
            assert res.status == expected, (path, res.status)
            return data
        finally:
            conn.close()

    def login(self):
        for _ in range(480):
            assert self.proc.poll() is None, 'server exited'
            try:
                assert self.request('/health') == 'OK'
                break
            except ConnectionRefusedError:
                time.sleep(1)
        self.request('/api/v1/statuses', {'status': 'unauthorized'}, 401)
        page = self.request('/auth/sign_in')
        csrf = re.search(r'name="authenticity_token"[^>]*value="([^"]+)"', page)[1]
        self.request('/auth/sign_in', {'authenticity_token': csrf, 'user[email]': 'gruby@example.invalid',
                                       'user[password]': self.password}, 302)
        state = re.search(r'<script id="initial-state"[^>]*>(.*?)</script>', self.request('/'), re.S)
        self.auth = 'Bearer ' + json.loads(state[1])['meta']['access_token']
        me = json.loads(self.request('/api/v1/accounts/verify_credentials', Authorization=self.auth))
        assert me['acct'] == 'gruby'

    def send(self, peer):
        message = 'Hello from ' + str(self.port) + ' ' + secrets.token_hex(8)
        headers = {'Authorization': self.auth, 'Idempotency-Key': secrets.token_hex(12)}
        params = dict(status=message, visibility='public')
        post = json.loads(self.request('/api/v1/statuses', params, **headers))
        retry = json.loads(self.request('/api/v1/statuses', params, **headers))
        assert retry['id'] == post['id']
        assert message in post['content']
        for _ in range(20):
            time.sleep(1)
            timeline = json.loads(peer.request('/api/v1/timelines/public'))
            matches = [s for s in timeline if message in s['content']]
            if matches:
                assert len(matches) == 1 and matches[0]['account']['acct'] == f'gruby@localhost:{self.port}'
                assert matches[0]['uri'] == post['uri']
                break
        else:
            raise AssertionError(self.request('/__jobs'))


if __name__ == '__main__':
    with ExitStack() as stack:
        secret = secrets.token_hex(32)
        with socket.socket() as first, socket.socket() as second:
            first.bind(('127.0.0.1', 0))
            second.bind(('127.0.0.1', 0))
            left, right = first.getsockname()[1], second.getsockname()[1]
        a = Node(stack, left, right, secret)
        b = Node(stack, right, left, secret)
        with ThreadPoolExecutor(2) as executor:
            list(executor.map(Node.login, (a, b)))
        for node in (a, b):
            node.request('/inbox', {}, 401)
        a.send(b)
        b.send(a)
        for node in (a, b):
            for _ in range(20):
                stats = json.loads(node.request('/__jobs'))
                if stats.get('DistributionWorker', 0) >= 2:
                    break
                time.sleep(0.5)
            assert stats['DistributionWorker'] >= 2 and stats['ActivityPub::DistributionWorker'] == 1, stats
            assert stats['ActivityPub::ProcessingWorker'] == 1 and stats['TriggerWebhookWorker'] == 1, stats
            assert os.listdir(node.root) == ['server']
            print(node.port, stats)
