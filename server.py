"""
Servidor TCP que recibe tareas en formato JSON (una línea = un JSON) y las distribuye
a un pool de workers usando Queue. Devuelve el resultado al cliente por la misma
conexión.

"""

import socket
import threading
import json
import uuid
import time
from queue import Queue
from typing import Dict, Any

HOST = '0.0.0.0'
PORT = 5000
WORKER_COUNT = 4
TASK_TIMEOUT = 30.0  # segundos

# Cola de tareas
task_queue: Queue = Queue()
# Result storage: task_id -> (Event, result_dict)
results_lock = threading.Lock()
results: Dict[str, Dict[str, Any]] = {}


def worker_loop(worker_id: int):
    """Worker que procesa tareas desde la cola."""
    while True:
        task = task_queue.get()
        if task is None:
            # señal de parada
            break
        task_id = task['task_id']
        action = task.get('action')
        payload = task.get('payload')

        # Simula trabajo real: interprete "action"
        try:
            if action == 'reverse':
                # espera artificial para simular trabajo
                time.sleep(1)
                r = str(payload)[::-1]
            elif action == 'uppercase':
                time.sleep(0.5)
                r = str(payload).upper()
            elif action == 'sleep':
                # payload = seconds
                s = float(payload)
                time.sleep(s)
                r = f'slept {s} seconds'
            elif action == 'sum':
                # payload = [1,2,3]
                r = sum(payload)
            else:
                # acción desconocida
                r = {'error': f'unknown action {action}'}

            res_payload = {'task_id': task_id, 'status': 'ok', 'result': r}
        except Exception as e:
            res_payload = {'task_id': task_id, 'status': 'error', 'error': str(e)}

        # guardar resultado y avisar al thread que espera
        with results_lock:
            rec = results.get(task_id)
            if rec:
                rec['result'] = res_payload
                rec['event'].set()
        task_queue.task_done()


def start_workers(n: int):
    threads = []
    for i in range(n):
        t = threading.Thread(target=worker_loop, args=(i,), daemon=True)
        t.start()
        threads.append(t)
    return threads


class ClientHandler(threading.Thread):
    def __init__(self, conn: socket.socket, addr):
        super().__init__(daemon=True)
        self.conn = conn
        self.addr = addr

    def run(self):
        with self.conn:
            try:
                # Leemos hasta newline (una línea = un JSON)
                data = b''
                while True:
                    chunk = self.conn.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                    if b"\n" in data:
                        break
                if not data:
                    return
                line = data.splitlines()[0].decode('utf-8').strip()
                task = json.loads(line)

                # asegúrese de tener task_id
                task_id = task.get('task_id') or str(uuid.uuid4())
                task['task_id'] = task_id

                # prepare waiting event
                event = threading.Event()
                with results_lock:
                    results[task_id] = {'event': event, 'result': None}

                # enviar a la cola
                task_queue.put(task)

                # esperar resultado
                waited = event.wait(timeout=TASK_TIMEOUT)
                if not waited:
                    response = {'task_id': task_id, 'status': 'timeout', 'error': 'timeout waiting for worker'}
                else:
                    with results_lock:
                        response = results[task_id]['result']
                        # limpiar
                        del results[task_id]

                # enviar respuesta (una línea JSON)
                out = (json.dumps(response) + '\n').encode('utf-8')
                self.conn.sendall(out)

            except Exception as e:
                err = {'status': 'error', 'error': str(e)}
                try:
                    self.conn.sendall((json.dumps(err) + '\n').encode('utf-8'))
                except Exception:
                    pass


def serve_forever(host: str, port: int):
    threads = start_workers(WORKER_COUNT)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.listen(100)
    print(f"Servidor escuchando en {host}:{port}")

    try:
        while True:
            conn, addr = sock.accept()
            print('Conexión desde', addr)
            handler = ClientHandler(conn, addr)
            handler.start()
    except KeyboardInterrupt:
        print('Deteniendo servidor...')
    finally:
        sock.close()
        # señalizamos a workers
        for _ in range(WORKER_COUNT):
            task_queue.put(None)
        print('Servidor detenido')


if __name__ == '__main__':
    serve_forever(HOST, PORT)