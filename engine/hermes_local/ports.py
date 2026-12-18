"""Advisory TCP collision check for explicitly declared listener ports."""
import socket


def check_ports(ports: list[int]) -> None:
    for port in ports:
        if not 1 <= port <= 65535:
            raise ValueError("Port must be between 1 and 65535")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            try:
                sock.bind(("127.0.0.1", port))
            except OSError as exc:
                raise ValueError(f"TCP port {port} is unavailable") from exc
