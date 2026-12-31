import os
import socket

import pytest

# Before the app is imported, because it reads these one time. A proxy on this computer would let the requests go out.
for _name in [n for n in os.environ if n.lower().endswith("_proxy")]:
    del os.environ[_name]

LOCAL = ("127.0.0.1", "::1", "localhost", "", None)


@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    """A test that tries to use the network fails, also if the app hides the error."""
    tried = []
    connect, look_up = socket.socket.connect, socket.getaddrinfo

    def refuse(host):
        tried.append(host)
        raise OSError("no network in the tests")

    def local_connect(self, address):
        if self.family in (socket.AF_INET, socket.AF_INET6) and address[0] not in LOCAL:
            refuse(address[0])
        return connect(self, address)

    def local_look_up(host, *args, **kw):
        return look_up(host, *args, **kw) if host in LOCAL else refuse(host)
    monkeypatch.setattr(socket.socket, "connect", local_connect)
    monkeypatch.setattr(socket, "getaddrinfo", local_look_up)
    yield
    assert not tried, f"network use: {tried}"


@pytest.fixture(autouse=True)
def _no_old_requests():
    """The request limit of Realtime Trains, and its short memory, must not pass from one test to the next."""
    from trainframe.data import rtt
    rtt._sent.clear()
    rtt._boards.clear()
