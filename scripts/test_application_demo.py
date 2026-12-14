from aurix.automation.discovery import ApplicationDiscovery

def main():
    discovery = ApplicationDiscovery()
    for app, path in discovery.inventory():
        print(f'{app.name}: {path if path else "Not discovered"}')
    print('Unknown application:', discovery.find('terminal'))

if __name__ == '__main__':
    main()
