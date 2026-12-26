<div align="center">
  <img src="banner.png" alt="PySerialX" width="100%">

  # PySerialX

  [![PyPI version](https://img.shields.io/pypi/v/pySerialX)](https://pypi.org/project/pySerialX/)
  ![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
  ![Arduino](https://img.shields.io/badge/Arduino-Serial-00979D?logo=arduino&logoColor=white)
  ![TCP](https://img.shields.io/badge/Network-TCP-00599C)

  Libreria Python per comunicare con dispositivi compatibili con **SerialX Host** tramite porta seriale o rete TCP.
</div>

---

**PySerialX è pubblicata su PyPI.** Puoi installarla con `pip` e consultare la [pagina del progetto su PyPI](https://pypi.org/project/pySerialX/).

> **Prerequisito:** sul dispositivo deve essere in esecuzione un firmware compatibile con SerialX Host. PySerialX invia comandi a quel software: non carica firmware sulla scheda. Vedi la [documentazione SerialX](https://serialxproject.github.io/serialx-docs).

## Installazione

Installa PySerialX con il supporto alla comunicazione seriale:

```bash
pip install "pySerialX[serial]"
```

L'extra `[serial]` installa `pyserial`, necessario per collegarsi tramite porta seriale, puoi ometterlo se non userai la comunicazione seriale ma solo quella Net/Tcp.

## Connessione seriale

```python
from pySerialX.serialx_python_integration import SerialX

device = SerialX(port="COM3", baud_rate=9600)

try:
    temperature = device.get("int", "temperatura")
    print(temperature)

    device.set("int", "setpoint", 25)
    device.run("nome_script")
finally:
    device.close()
```

Su Linux o macOS, sostituisci `"COM3"` con il percorso della porta seriale, per esempio `"/dev/ttyACM0"`.

I tipi da passare a `get` e `set` sono stringhe, ad esempio `"bool"`, `"int"`, `"float"` o `"string"`. I tipi effettivamente disponibili dipendono dal dispositivo e dalla sua configurazione SerialX Host.

Per leggere una variabile virtuale, usa `isVirtual=True`:

```python
value = device.get("int", "nome_variabile", isVirtual=True)
```

## Connessione TCP

Imposta `port` a `"Net/Tcp"` e passa host e porta TCP nel parametro `baud_rate`. Se la porta non viene specificata, viene usata la porta predefinita `9600`.

```python
from pySerialX.serialx_python_integration import SerialX

device = SerialX(port="Net/Tcp", baud_rate="192.168.1.52:9600")

try:
    print(device.get("float", "temperatura"))
finally:
    device.close()
```

Puoi anche specificare solo l'host, ad esempio `baud_rate="192.168.1.52"`, per usare la porta predefinita.

## API disponibile

La classe `SerialX` fornisce i metodi:

- `get(tipo, nome, isVirtual=False)` e `set(tipo, nome, valore)` per leggere e scrivere variabili.
- `run(nome)` per chiedere al dispositivo di eseguire uno script.
- `info()` e `help()` per richiedere informazioni sul dispositivo e le funzionalità disponibili.
- `auth(accessKey)` e `isAuthActive()` per interagire con l'autenticazione configurata lato dispositivo.
- `personalized_command(comando)` per inviare un comando SerialX personalizzato.
- `close()` per chiudere la connessione.

PySerialX traduce i comandi dell'API nel formato JIT usato dal protocollo SerialX e gestisce la lettura delle risposte tramite un thread in background. Per i dettagli sul protocollo e sul firmware, consulta la [documentazione SerialX](https://serialxproject.github.io/serialx-docs).

## Licenza

Il progetto è distribuito con licenza [GPL-3.0-only](License).
