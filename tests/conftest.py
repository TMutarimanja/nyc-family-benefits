import pytest

@pytest.fixture(scope='session', params=['mobile', 'laptop'])
def device(request):
    return request.param

@pytest.fixture
def setup_environment(device):
    if device == 'mobile':
        # Initialize mobile testing environment
        pass
    elif device == 'laptop':
        # Initialize laptop testing environment
        pass
    yield
    # Teardown code if necessary