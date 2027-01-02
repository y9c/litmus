import pytest

from src.litmus_budget import Budget


def test_automatic_cpu_policy():
    budget = Budget(None)
    assert budget.options() == []
    assert budget.workers(16, 640, 128) == 16
    assert budget.sort_mib(96, 4) == 96


@pytest.mark.parametrize("cores", [4, 8, 16])
def test_joint_limits(cores):
    small, large = Budget(2048), Budget(8192)
    assert small.pool == 1664
    assert small.workers(cores, 640, 128) == min(8, cores)
    assert large.workers(cores, 640, 128) == cores
    assert small.sort_mib(96, 4) < large.sort_mib(96, 4)
    assert small.reserve(8, 640, 128) == small.pool
    assert "mem_mb=1664" in small.options()


def test_impossible_budget():
    with pytest.raises(ValueError):
        Budget(1024)
