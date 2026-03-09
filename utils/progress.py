import sys
import time
from datetime import datetime

class Progress:
    def __init__(self, total: int, label: str = "Processing"):
        self.total = total
        self.current = 0
        self.label = label
        self.start_time = time.time()
        self.errors = 0
        self.skipped = 0

    def update(self, file: str, status: str = "MOVE"):
        self.current += 1

        if status == "SKIP":
            self.skipped += 1
        elif status == "ERROR":
            self.errors += 1

        percent = (self.current / self.total) * 100
        elapsed = time.time() - self.start_time
        eta = (elapsed / self.current) * (self.total - self.current) if self.current > 0 else 0

        bar_width = 30
        filled = int(bar_width * self.current / self.total)
        bar = "█" * filled + "░" * (bar_width - filled)

        display_file = file if len(file) <= 40 else f"...{file[-37:]}"

        sys.stdout.write(
            f"\r[{bar}] {percent:5.1f}% | "
            f"{self.current}/{self.total} | "
            f"ETA: {_format_time(eta)} | "
            f"{display_file:<40}"
        )
        sys.stdout.flush()

    def done(self):
        elapsed = time.time() - self.start_time
        sys.stdout.write("\n")
        sys.stdout.flush()
        print(f"\n[Complete] {self.current} files processed in {_format_time(elapsed)}")
        print(f"  ✓ Moved:   {self.current - self.skipped - self.errors}")
        print(f"  ⚠ Skipped: {self.skipped}")
        if self.errors:
            print(f"  ✗ Errors:  {self.errors}")


def _format_time(seconds: float) -> str:
    if seconds < 60:
        return f"{int(seconds)}s"
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}m {secs}s"