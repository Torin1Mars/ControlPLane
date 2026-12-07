import time
from unittest import TextTestResult
from django.test.runner import DiscoverRunner


class ExpandedTestResult(TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.test_records = []

    def startTest(self, test):
        self._start_time = time.perf_counter()
        super().startTest(test)

    def addSuccess(self, test):
        elapsed = time.perf_counter() - self._start_time
        self.test_records.append((str(test), "PASS", elapsed))
        super().addSuccess(test)

    def addFailure(self, test, err):
        elapsed = time.perf_counter() - self._start_time
        self.test_records.append((str(test), "FAIL", elapsed))
        super().addFailure(test, err)

    def addError(self, test, err):
        elapsed = time.perf_counter() - self._start_time
        self.test_records.append((str(test), "ERROR", elapsed))
        super().addError(test, err)

class expanded_test_runner(DiscoverRunner):
    def get_resultclass(self):
        return ExpandedTestResult

    def run_suite(self, suite, **kwargs):
        result = super().run_suite(suite, **kwargs)
        print("\n" + "=" * 75)
        print(f"{'TEST NAME':<50} | {'STATUS':<8} | {'TIME (s)':<10}")
        print("-" * 75)
        for name, status, duration in result.test_records:
            short_name = (name[:47] + "...") if len(name) > 50 else name
            print(f"{short_name:<50} | {status:<8} | {duration:.4f}")
        print("=" * 75)
        return result