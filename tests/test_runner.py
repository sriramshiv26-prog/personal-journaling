"""Test runner with discovery and reporting for personal journaling"""

import subprocess
import sys
from pathlib import Path


class TestRunner:
    """Run tests with detailed reporting"""

    def __init__(self, test_dir: Path = None):
        self.test_dir = test_dir or Path(__file__).parent
        self.results = {}

    def run_unit_tests(self, verbose: bool = True) -> bool:
        """Run unit tests (no external dependencies)"""
        print("=" * 70)
        print("Running UNIT TESTS (no external dependencies)")
        print("=" * 70)

        cmd = [
            sys.executable, '-m', 'pytest',
            str(self.test_dir / 'test_components.py'),
            '-v' if verbose else '',
            '-m', 'unit',
            '--tb=short',
        ]

        result = subprocess.run([c for c in cmd if c], capture_output=False)
        self.results['unit'] = result.returncode == 0
        return result.returncode == 0

    def run_integration_tests(self, verbose: bool = True) -> bool:
        """Run integration tests (with mocked services)"""
        print("\n" + "=" * 70)
        print("Running INTEGRATION TESTS (mocked services)")
        print("=" * 70)

        cmd = [
            sys.executable, '-m', 'pytest',
            str(self.test_dir / 'test_integration.py'),
            '-v' if verbose else '',
            '-m', 'integration',
            '--tb=short',
        ]

        result = subprocess.run([c for c in cmd if c], capture_output=False)
        self.results['integration'] = result.returncode == 0
        return result.returncode == 0

    def run_ollama_tests(self, verbose: bool = True) -> bool:
        """Run tests requiring Ollama (skipped if unavailable)"""
        print("\n" + "=" * 70)
        print("Running OLLAMA TESTS (requires ollama serve)")
        print("=" * 70)

        # Check if Ollama is running
        try:
            import requests
            response = requests.get('http://localhost:11434/api/tags', timeout=2)
            if response.status_code != 200:
                print("⚠️  Ollama not responding - skipping Ollama tests")
                return None
        except Exception as e:
            print(f"⚠️  Ollama unavailable: {e}")
            print("   Start with: ollama serve")
            return None

        cmd = [
            sys.executable, '-m', 'pytest',
            str(self.test_dir),
            '-v' if verbose else '',
            '-m', 'requires_ollama',
            '--tb=short',
        ]

        result = subprocess.run([c for c in cmd if c], capture_output=False)
        self.results['ollama'] = result.returncode == 0
        return result.returncode == 0

    def run_drive_tests(self, verbose: bool = True) -> bool:
        """Run tests requiring Google Drive (skipped if OAuth unavailable)"""
        print("\n" + "=" * 70)
        print("Running GOOGLE DRIVE TESTS (requires OAuth)")
        print("=" * 70)

        # Check if credentials available
        creds_path = Path.home() / '.config' / 'personal-journaling' / 'credentials.json'
        if not creds_path.exists():
            print("⚠️  Google Drive credentials not found - skipping Drive tests")
            print(f"   Setup: Save credentials.json to {creds_path}")
            return None

        cmd = [
            sys.executable, '-m', 'pytest',
            str(self.test_dir),
            '-v' if verbose else '',
            '-m', 'requires_oauth',
            '--tb=short',
        ]

        result = subprocess.run([c for c in cmd if c], capture_output=False)
        self.results['drive'] = result.returncode == 0
        return result.returncode == 0

    def run_all_tests(self, verbose: bool = True) -> bool:
        """Run all available tests"""
        print("\n" + "=" * 70)
        print("PERSONAL JOURNALING SKILL — FULL TEST SUITE")
        print("=" * 70 + "\n")

        # Unit tests (always run)
        unit_pass = self.run_unit_tests(verbose)

        # Integration tests (always run)
        integration_pass = self.run_integration_tests(verbose)

        # Optional: Ollama tests
        ollama_pass = self.run_ollama_tests(verbose)

        # Optional: Drive tests
        drive_pass = self.run_drive_tests(verbose)

        # Summary
        self._print_summary(unit_pass, integration_pass, ollama_pass, drive_pass)

        # Return success only if required tests passed
        return unit_pass and integration_pass

    def _print_summary(self, unit, integration, ollama, drive):
        """Print test summary"""
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)

        print(f"\nUnit Tests:          {'PASS ✓' if unit else 'FAIL ✗'}")
        print(f"Integration Tests:   {'PASS ✓' if integration else 'FAIL ✗'}")
        print(f"Ollama Tests:        {'PASS ✓' if ollama else 'SKIPPED' if ollama is None else 'FAIL ✗'}")
        print(f"Google Drive Tests:  {'PASS ✓' if drive else 'SKIPPED' if drive is None else 'FAIL ✗'}")

        required_pass = unit and integration
        print(f"\nRequired Tests:      {'ALL PASS ✓' if required_pass else 'SOME FAILED ✗'}")

        if not required_pass:
            print("\n⚠️  Some required tests failed. See output above for details.")
        else:
            print("\n✓ All required tests passed!")
            if ollama is None or drive is None:
                print("  (Optional tests skipped - install services to run them)")

        print("=" * 70 + "\n")


def main():
    """CLI entry point for test runner"""
    import argparse

    parser = argparse.ArgumentParser(description='Personal Journaling Skill Test Runner')
    parser.add_argument('--unit', action='store_true', help='Run unit tests only')
    parser.add_argument('--integration', action='store_true', help='Run integration tests only')
    parser.add_argument('--ollama', action='store_true', help='Run Ollama tests only')
    parser.add_argument('--drive', action='store_true', help='Run Google Drive tests only')
    parser.add_argument('--all', action='store_true', help='Run all tests (default)')
    parser.add_argument('--quiet', action='store_true', help='Suppress verbose output')

    args = parser.parse_args()

    runner = TestRunner()
    verbose = not args.quiet

    # Default to --all if no specific test type given
    if not any([args.unit, args.integration, args.ollama, args.drive]):
        args.all = True

    success = True

    if args.unit:
        success = runner.run_unit_tests(verbose) and success
    if args.integration:
        success = runner.run_integration_tests(verbose) and success
    if args.ollama:
        result = runner.run_ollama_tests(verbose)
        if result is not None:
            success = result and success
    if args.drive:
        result = runner.run_drive_tests(verbose)
        if result is not None:
            success = result and success
    if args.all:
        success = runner.run_all_tests(verbose)

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
