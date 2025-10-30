"""
Cliente que envía una tarea JSON (una línea) al servidor y espera la respuesta.
Uso:
python client.py --host 127.0.0.1 --port 5000 --action reverse --payload "hola"
"""

import socket
import json
import argparse


def send_task(host: str, port: int, task: dict, timeout=35):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    s.connect((host, port))
    try:
        payload = (json.dumps(task) + '\n').encode('utf-8')
        s.sendall(payload)

        # leer respuesta 
        data = b''
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            data += chunk
            if b"\n" in data:
                break
        if not data:
            raise RuntimeError('sin respuesta')
        line = data.splitlines()[0].decode('utf-8')
        return json.loads(line)
    finally:
        s.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=5000)
    parser.add_argument('--action', required=True)
    parser.add_argument('--payload', required=True)
    args = parser.parse_args()

    try:
        payload_value = json.loads(args.payload)
    except Exception:
        payload_value = args.payload

    task = {'action': args.action, 'payload': payload_value}
    res = send_task(args.host, args.port, task)
    print('Respuesta del servidor:')
    print(json.dumps(res, indent=2, ensure_ascii=False))