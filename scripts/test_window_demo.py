"""Explicit local demo; close requires typed confirmation."""
import argparse
from aurix.automation.windows import WindowController

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['list','focus','minimize','maximize','restore','close'])
    parser.add_argument('application', nargs='?')
    args = parser.parse_args()
    controller = WindowController()
    if args.action == 'list':
        for p in controller.scanner.scan():
            print(p.application_id, p.pid, 'verified path' if p.verified else 'candidate only')
        print('Verified windows:')
        for w in controller.scan():
            print(w.process.application_id, w.process.pid, w.hwnd)
    else:
        print(controller.operate(args.application, args.action, lambda name: input(f'Close {name}? Unsaved work may be affected. Type YES: ') == 'YES'))

if __name__ == '__main__':
    main()
