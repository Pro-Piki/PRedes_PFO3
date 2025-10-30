# PFO3 - Programación sobre Redes

## Rediseño como Sistema Distribuido (Cliente-Servidor)

## Descripción
Este proyecto implementa un sistema distribuido Cliente-Servidor utilizando sockets en Python.
Su objetivo es simular una arquitectura real en la que los clientes envían tareas, un servidor central las recibe y un pool de workers las procesa de forma concurrente.
La comunicación se realiza mediante conexiones TCP, lo que permite ejecutar y probar el sistema localmente.

---

## Estructura del proyecto
```
PRedes_PFO3/ 
├── venv/ 
├── img/  
├── server.py  
├── client.py 
├── README.md 
├── requirements.txt 
└── .gitignore
 
```

---

## Diagrama del sistema
Descripción: Los clientes (web o móvil) se conectan al balanceador, que distribuye las solicitudes entre los workers. Los workers procesan las tareas concurrentemente mediante un pool de hilos, y se comunican a través de una cola de mensajes (RabbitMQ). El almacenamiento se gestiona en PostgreSQL y S3/MinIO.

Código de diagrama de flujo para usar en editores como [Mermaid Live Editor](https://mermaid.live)

```plaintext
flowchart LR
    subgraph Clients
        Mobile[Cliente móvil]
        Web[Cliente web]
    end

    LB["Balanceador (Nginx / HAProxy)"]
    LB -->|round-robin / sticky| WorkerGroup

    subgraph WorkerGroup["Servidores workers"]
        W1["Worker 1 (pool de hilos)"]
        W2["Worker 2 (pool de hilos)"]
        W3["Worker 3 (pool de hilos)"]
    end

    WorkerGroup -->|pub/sub / rpc| MsgQueue[(RabbitMQ)]
    MsgQueue -->|push jobs| W1
    MsgQueue --> W2
    MsgQueue --> W3

    W1 -->|guarda/lee| DB[(PostgreSQL cluster)]
    W2 --> DB
    W3 --> DB

    W1 -->|almacena archivos| S3[(S3 / MinIO)]
    W2 --> S3
    W3 --> S3

    Clients --> LB

```
![Diagrama de arquitectura](img/arquitectura.png)

---

## Requisitos previos
- Python 3.10 o superior
- Git instalado

---

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/Pro-Piki/PRedes_PFO3.git
cd  PRedes_PFO3
```

2. Crear un entorno virtual:
```bash
python -m venv venv
```

3. Activar el entorno virtual:
- Windows
```bash
venv\Scripts\activate
```
- Linux/macOS:
```bash
source venv/bin/activate
```

4. Instalar dependencias pero en este caso no es necesario:
```bash
pip install -r requirements.txt
```

5. Desactivar entorno virtual
```bash
deactivate
```
---

## Ejecución del sistema

1. Iniciar el servidor
En una terminal (con el entorno virtual activo):
```bash
python server.py
```

2. Enviar tareas desde el cliente
Abrir otra terminal (también dentro del entorno virtual):

Ejemplo 1 — invertir texto:
```bash
python client.py --action reverse --payload hola
```

Ejemplo 2 — sumar una lista de números:
```bash
python client.py --action sum --payload "[1,2,3,4]"
```

Salida esperada del ejemplo 1:
```bash
{
"task_id": "d9f1e-...",
"status": "ok",
"result": "aloh"
}
```

---

- **Autor:** Yamila Yoshiko Matayoshi
- **Materia:** Programación sobre Redes 
- **Carrera:** Tecnicatura Superior en Desarrollo de Software IFTS29