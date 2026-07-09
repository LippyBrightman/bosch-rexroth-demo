#!/usr/bin/env python3

import json
import time
import urllib3
import requests

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = 'https://192.168.1.1'
USERNAME = 'boschrexroth'
PASSWORD = 'boschrexroth'

MOTION_PROG_PATH = 'plc/app/Application/sym/MotionProg'

class CtrlXClient:
    def __init__(self, base_url, username, password):
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.verify = False

    def authenticate(self):
        url = f'{self.base_url}/identity-manager/api/v2/auth/token'
        r = self.session.post(
            url,
            json={'name': self.username, 'password': self.password},
            timeout=10,
        )
        r.raise_for_status()
        token = r.json()['access_token']
        self.session.headers['Authorization'] = f'Bearer {token}'
        print('Authenticated OK')

    def browse(self, path):
        url = f'{self.base_url}/automation/api/v2/nodes/{path}?type=browse'
        r = self.session.get(url, timeout=10)
        r.raise_for_status()
        return r.json()

    def read(self, path):
        url = f'{self.base_url}/automation/api/v2/nodes/{path}'
        r = self.session.get(url, timeout=10)
        r.raise_for_status()
        return r.json()

    def write(self, path, dl_type, value):
        url = f'{self.base_url}/automation/api/v2/nodes/{path}'
        r = self.session.put(
            url,
            json={'type': dl_type, 'value': value},
            timeout=10,
        )
        r.raise_for_status()
        return r.json()

def pulse_bool(client, path, delay=0.5):
    print(f'Pulsing {path}')
    print(client.write(path, 'bool8', True))
    time.sleep(delay)
    print(client.write(path, 'bool8', False))

def main():
    client = CtrlXClient(BASE_URL, USERNAME, PASSWORD)

    print('\n=== AUTH ===')
    client.authenticate()

    print('\n=== BROWSE plc/app/Application/sym ===')
    try:
        result = client.browse('plc/app/Application/sym')
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f'Browse failed: {e}')

    print(f'\n=== BROWSE {MOTION_PROG_PATH} ===')
    try:
        result = client.browse(MOTION_PROG_PATH)
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f'Browse failed: {e}')

    print('\n=== READ current values ===')
    for node in ['bEnable', 'bReset', 'bJog']:
        full_path = f'{MOTION_PROG_PATH}/{node}'
        try:
            value = client.read(full_path)
            print(f'{full_path} -> {value}')
        except Exception as e:
            print(f'Read failed for {full_path}: {e}')

    print('\n=== WRITE TESTS ===')

    try:
        print('Setting bEnable TRUE')
        result = client.write(f'{MOTION_PROG_PATH}/bEnable', 'bool8', True)
        print(result)
    except Exception as e:
        print(f'Write failed for bEnable: {e}')

    time.sleep(1)

    try:
        pulse_bool(client, f'{MOTION_PROG_PATH}/bReset')
    except Exception as e:
        print(f'Pulse failed for bReset: {e}')

    time.sleep(1)

    try:
        pulse_bool(client, f'{MOTION_PROG_PATH}/bJog', delay=1.0)
    except Exception as e:
        print(f'Pulse failed for bJog: {e}')

    print('\n=== FINAL READBACK ===')
    for node in ['bEnable', 'bReset', 'bJog']:
        full_path = f'{MOTION_PROG_PATH}/{node}'
        try:
            value = client.read(full_path)
            print(f'{full_path} -> {value}')
        except Exception as e:
            print(f'Final read failed for {full_path}: {e}')

if __name__ == '__main__':
    main()
