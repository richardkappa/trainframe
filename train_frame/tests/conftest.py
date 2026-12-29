import pytest


@pytest.fixture(autouse=True)
def _no_old_requests():
    """The request limit of Realtime Trains, and its short memory, must not pass from one test to the next."""
    from trainframe.data import rtt
    rtt._sent.clear()
    rtt._boards.clear()
