import pySerialX.core.arduino_controller
import pySerialX.core.tcp_controller
from pySerialX.serialx_jit_interpreter import SerialXInterpreter

class SerialXCommunication:
    """Management the comunication with Arduino with JIT Interpreter and type checking"""

    ERROR_PREFIX = "E|"
    DEFAULT_TCP_IP = "127.0.0.1" # localhost
    DEFAULT_TCP_PORT = 9600

    def _read_all_lines(self, timeout=1) -> str:
        """Read all lines from the Arduino until a timeout occurs and return them as a single string."""
        lines = []
        while True:
            line = self.communication.read_line(timeout=timeout)
            if not line:
                break
                
            # Controlla se la riga inizia con il prefisso di errore
            if line.startswith(self.ERROR_PREFIX):
                # Puoi sollevare un'eccezione personalizzata o standard
                raise RuntimeError(f"Errore ricevuto da Arduino: {line}")
                
            lines.append(line)
        return "\n".join(lines)

    def __init__(self, port, baud_rate=9600, jit=True):
        """Initialize the SerialXCommunication with the specified serial port and baud rate."""
        try:
            if port == "Net/Tcp":
                default_port = int(self.DEFAULT_TCP_PORT)
                value = "" if baud_rate is None else str(baud_rate).strip()

                if not value or value.lower() == "localhost" or value == "":
                    host = self.DEFAULT_TCP_IP
                    tcp_port = default_port
                elif ":" in value:
                    host, port_str = value.rsplit(":", 1)
                    host = host.strip()
                    tcp_port = int(port_str)
                else:
                    host = value.strip()
                    tcp_port = default_port

                if not host or host in ("0.0.0.0", "::"):
                    raise ValueError(f"Host TCP non valido: {value!r}")
                if not (1 <= tcp_port <= 65535):
                    raise ValueError(f"Porta TCP fuori range: {tcp_port}")

                self.communication = pySerialX.core.tcp_controller.TcpController(host, tcp_port)
                print(f"Connected to {host}:{tcp_port} (TCP)")
                print(self._read_all_lines())
            else:
                self.communication = pySerialX.core.arduino_controller.ArduinoController(port, baud_rate)
                print(f"Connected to {port} at {baud_rate} baud")
        except Exception as e:
            print(f"Error during connection to {port}: {e}")
            raise

        self.jit = jit

        # Request device info to get supported types and other details
        self.communication.send_line("i")
        self.info = SerialXInterpreter.decode_info(self._read_all_lines())
        self._print_info(self.info)
        self.type_supported = {
            t.code for t in self.info.type_supported.values() if t.enabled
        }

    def send_line(self, line):
        """Send a command line to the Arduino and handle the response."""
        if self.jit:
            jit_command = SerialXInterpreter.encode(line)
            if not jit_command:
                print("Comando non riconosciuto o errore nella traduzione JIT")
                return None
            line = jit_command

        if not line:
            return None

        # Check type support dor set/get commands
        if len(line) >= 2 and line[0] in ("s", "g") and line[1] not in self.type_supported:
            raise TypeError(f"Type not supported by device: {line[1]}")

        self.communication.send_line(line)

        if line[0] == "h":
            result = SerialXInterpreter.decode_help(self._read_all_lines())
            self._print_help(result, use_values=False)
            return result

        elif line[0] == "i" and not line.startswith("is"): # Exclude "is" for "isAuthActive"
            self.info = SerialXInterpreter.decode_info(self._read_all_lines())
            self._print_info(self.info)
            return self.info

        else:
            data = self.communication.read_line(timeout=2)
            if data is None:
                raise TimeoutError("Timeout: Nessuna risposta da Arduino")
            elif data.startswith(self.ERROR_PREFIX):
                raise RuntimeError(f"Errore da Arduino: {data[len(self.ERROR_PREFIX):].strip()}")
            print(f"Arduino <<< {data}")
            return data

    def _print_help(self, result, use_values=False):
        print(
            "Available Commands:",
            "\nset <type> <name> <value>",
            "\nget <type> <name>",
            "\nrun <name_script>"
        )

        headers = ["Name", "Type"] + (["Value"] if use_values else []) + ["CanSet"]

        # Prepara tutte le righe come stringhe
        rows = []
        unrecognized = []
        for v in result["variables"]:
            if v.get("unrecognized"):
                unrecognized.append(v["raw"])
                continue

            if v.get("is_virtual"):
                can_set = "False (isVirtual)"
            else:
                can_set = str(v["can_set"])

            row = [str(v["name"]), str(v["type"])]
            if use_values:
                row.append(str(v["value"]))
            row.append(can_set)
            rows.append(row)

        # Larghezza di ogni colonna: il testo più lungo, intestazione inclusa
        widths = [max(map(len, column)) for column in zip(headers, *rows)]

        def format_row(row):
            return " | ".join(f"{cell:{width}}" for cell, width in zip(row, widths))

        print("\nVariables available:")
        print(format_row(headers))
        print("-+-".join("-" * width for width in widths))
        for row in rows:
            print(format_row(row))

        for raw in unrecognized:
            print(f"Line not recognized: {raw}")

        print("\nFunzioni disponibili:")
        print("Name")
        print("-----------")
        for f in result["functions"]:
            print(f)

    def _print_info(self, info):
        print(f"\nDevice: {info.device_name}")
        print(f"Software: {info.software_name}")
        print(f"SerialX v{info.serialx_version} | JIT v{info.serialx_jit_version}")
        print("\nSupported Types: " + "".join(f"{t.code}" for t in info.type_supported.values() if t.enabled))
        for name, t in info.type_supported.items():
            if t.enabled:
                print(f"  {name} ({t.code})")

    def close(self):
        self.communication.close()