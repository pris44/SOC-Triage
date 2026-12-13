from app.agent.tools import (
    search_logs,
    check_ip_reputation,
    search_previous_cases,
    lookup_process_tree
)


def test_search_logs():
    result = search_logs("192.168.1.50")
    assert isinstance(result, list)


def test_check_ip_reputation():
    result = check_ip_reputation("192.168.1.50")
    assert isinstance(result, dict)


def test_search_previous_cases():
    result = search_previous_cases("192.168.1.50")
    assert isinstance(result, list)


def test_lookup_process_tree():
    result = lookup_process_tree("localhost")
    assert isinstance(result, (list, dict))