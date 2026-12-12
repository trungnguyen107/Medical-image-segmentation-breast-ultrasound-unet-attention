def pytest_configure(config):
    config.addinivalue_line("markers", "req(*ids): mã yêu cầu trong specs/*/spec.md mà ca kiểm thử này kiểm chứng (xem tools/spec_check.py)")
