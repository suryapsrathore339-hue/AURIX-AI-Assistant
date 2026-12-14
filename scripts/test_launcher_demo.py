"""Launch one explicitly selected approved application; no automatic closing."""
import argparse
from aurix.automation.launcher import ApplicationLauncher

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('application')
    args = parser.parse_args()
    result = ApplicationLauncher().launch(args.application)
    print(f'Status: {result.status.value}')
    print(f'Application: {result.application_id}')
    print(f'Executable: {result.executable}')
    print(f'PID: {result.pid}')
    print(f'Reason: {result.reason}')
    print(f'Elapsed: {result.elapsed_ms:.3f} ms')

if __name__ == '__main__':
    main()
