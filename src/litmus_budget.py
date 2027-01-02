"""Local scheduling estimates in MiB. Existing thread policies remain upper bounds."""

import os


class Budget:
    def __init__(self, total):
        self.total = int(total) if total is not None else None
        if self.total is not None and self.total < 2048:
            raise ValueError("Specify at least 2048 MiB for the workflow")
        self.pool = self.total - max(384, self.total // 10) if self.total else None

    def workers(self, requested, fixed, per_worker):
        if not self.pool:
            return requested
        return min(requested, max(1, (self.pool - fixed) // per_worker))

    def sort_mib(self, normal, workers):
        if not self.pool:
            return normal
        # Leave room for projection and other layer sorts at low budgets.
        return min(normal, max(16, self.pool // 6 // workers))

    def reserve(self, workers, fixed, per_worker):
        requested = fixed + workers * per_worker
        return min(self.pool, requested) if self.pool else requested

    def options(self):
        if not self.pool:
            return []
        return [
            "--resources",
            f"mem_mb={self.pool}",
            "--default-resources",
            "mem_mb=256",
        ]


if __name__ == "__main__":
    try:
        print(*Budget(os.environ.get("LITMUS_MEMORY_MIB")).options())
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
