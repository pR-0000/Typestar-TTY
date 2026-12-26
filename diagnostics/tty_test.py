"""Interactive Typestar TTY bench check. Only type the printed test strings."""
import argparse
import sys
import time

import serial

SAMPLE = b"abcdefghijklmnopqrstuvwxyz"
DIGITS = b"0123456789"


def send(port, data):
    if port.write(data) != len(data):
        raise RuntimeError("Short serial write")


def read_line(port, echo=False):
    data = bytearray()
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        byte = port.read(1)
        if not byte:
            continue
        print(f"  RX {byte.hex()} {byte!r}", flush=True)
        if byte == b"\r":
            return bytes(data)
        data.extend(byte)
        if echo and 32 <= byte[0] <= 126:
            send(port, byte)
    raise RuntimeError(f"No CR within two minutes. Received {bytes(data)!r}")


def check(port, label, expected, echo=False):
    print(f"\n{label} - type on the Canon: {expected.decode()} then RETURN")
    actual = read_line(port, echo)
    if echo:
        send(port, b"\r\n")
    result = actual == expected
    print(f"{'PASS' if result else 'FAIL'}: PC received {actual!r}")
    return result


def run(port):
    print(f"{port.port} / {port.baudrate} / 8N1 / RTS-CTS")
    print("Use test strings only. Every byte you type is shown on this PC.")
    results = [check(port, "1. Keyboard only, no printing", SAMPLE)]
    input("On the PC press Enter to print a test prompt. ")
    send(port, b"\r\nTYPESTAR TTY TEST\r\nlogin: ")
    input("Wait for login: on paper, then press Enter on the PC. ")
    results.append(check(port, "2. Host echo, type slowly", DIGITS, True))
    input("Wait for the printer to stop. Press Enter on the PC. ")
    results.append(check(port, "3. Host echo, normal speed", SAMPLE, True))
    input("Wait for the printer to stop. Press Enter on the PC for 20 lines. ")
    for number in range(1, 21):
        send(port, f"{number:02d}/20 ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789 END\r\n".encode())
    input("Wait for 20/20 END. Check every line and the LCD, then press Enter. ")
    print("Keyboard comparisons:", results)
    print("Please report missing print, duplicates and any LCD error separately.")
    return all(results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", help="e.g. COM28 or /dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=1200)
    args = parser.parse_args()
    try:
        with serial.Serial(args.port, args.baud, timeout=0.1, write_timeout=60,
                           rtscts=True, xonxoff=False) as port:
            return 0 if run(port) else 1
    except serial.SerialTimeoutException:
        print("Write timed out. Check paper, CTS wiring and flow settings.")
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Test stopped: {error}")
    except (KeyboardInterrupt, EOFError):
        print("Test cancelled.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
