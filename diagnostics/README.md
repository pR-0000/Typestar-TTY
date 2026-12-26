# Typestar TTY | Serial and keyboard tests

Start with the chip you already have. Steps 1 to 5 work with v1.0.0.
No operating system login or chip programmer is needed. Use dummy text only.
The PC displays each byte received, including anything typed at the test prompt.

## 1. Identify the machine

Record the model and keyboard layout. If you already have photos, look for the
**NH7-xxxx marking on the large Hitachi HD6301Y0P (IC9)**. The smaller socketed
Canon ROM (IC8) has a separate number. Record both for each machine if available.
Disconnect power and remove batteries before opening the case or changing chips.

With paper loaded, press **CODE + SPACE**. Use up/down to select a field,
left/right to change it, RETURN to apply. No CODE + O is needed.
If the menu never opens, stop and report what the LCD shows.

Use **1200, 8N1, RTS, RETURN CR, PAPER ECHO OFF** and turn RX PREVIEW
(or LCD VIEW on the beta) OFF. Keep the same settings for the first comparison.
Power cycling restores defaults. Use the Canon USB-TTL cable with Canon RTS#
wired to adapter CTS#. [Cable and pinout](../docs/HARDWARE.md#english).

## 2. Open the test on your PC

[Download tty_test.py](https://raw.githubusercontent.com/pR-0000/Typestar-TTY/main/diagnostics/tty_test.py)
with Save As. Open a terminal in its folder. Close Studio, miniterm and any
other program using the port. On Linux, stop any getty on that port first.

Windows (replace COM28 with your actual port):

```powershell
python -m pip install pyserial
python -m serial.tools.list_ports
python tty_test.py COM28
```

Linux (use your device name and a Python environment with pySerial installed):

```sh
python3 -m serial.tools.list_ports
python3 tty_test.py /dev/ttyUSB0
```

Press Enter on the **PC** when the script asks you to continue. Use **RETURN on
the Canon** after each test string. Each typing step allows two minutes.
Ctrl+C on the PC stops the test.

## 3. Keyboard only

Type the lowercase alphabet on the Canon and press RETURN. Nothing should print.
Check the received letters and the final CR (0d) on the PC. A failure here
isolates a problem that can occur even without host echo or printing.
Use the exact strings, without corrections in steps 3 and 4.

## 4. Prompt, echo and printing

* After the PC sends `login: `, wait for the prompt to print without a newline.
* Type `0123456789` slowly, pausing about one second per key. Press RETURN.
* Type the lowercase alphabet at normal speed and press RETURN.
* Compare the PC results with the paper. Report whether a missing letter is
  missing on the PC, on paper, or both. Note when the first LCD error appeared.
* Check the numbered printout from 01/20 through 20/20. Each line ends in END.
  The PC checks typed text only. Inspect the paper yourself.

## 5. Interpret the results

| Observation | What to check |
| --- | --- |
| PC receives all keys, paper misses letters | Host-to-Canon path, framing and CTS |
| PC misses keys only during echo | Keyboard scanning during printing, timing of each key |
| RX FRAME/OVERRUN | UART framing or unread byte. Check 8N1, baud and hardware flow control |
| RX BUFFER FULL | Software queue overflow. Check that the host honors CTS |
| Double characters | Turn PAPER ECHO off while the PC echoes |
| Stalls before printing | Check port ownership, paper and CTS wiring |

Serial errors stay on the LCD. Note the first error, then reapply settings
with CODE + SPACE and RETURN before repeating a test.

## 6. Optional beta comparison

[Beta ROMs and programming instructions](https://github.com/pR-0000/Typestar-TTY/tree/tty-1.1-beta/roms).
Use the **64 KB mirror for W27C512**. Keep the original Canon ROM safe.
Repeat steps 2 to 4 at 1200, then choose 300 on the Canon and run
`python tty_test.py COM28 --baud 300`. Change only one setting at a time.
Compare PRINT IDLE 800 ms with 200 ms. Some USB adapters cannot generate 100 baud.

For a separate editing check, select **LCD VIEW EDIT** and restart the script.
At step 3 type the alphabet ending in xyy, press BACKSPACE, then z.
The LCD should end in xyz. The PC should receive nothing until RETURN, then
the exact alphabet. In **KEYS** each character is sent immediately.
Switch LCD VIEW OFF before entering passwords. EDIT holds up to 29 characters.
Applying settings clears any unsent edit. Use OFF for real login tests.

## 7. Optional Linux login

Close the test script first. From another console on a Linux host with util-linux
agetty, use an unused serial port (replace ttyUSB0):

```sh
sudo agetty --8bits --local-line=always --flow-control --noclear ttyUSB0 1200 dumb
```

Keep PAPER ECHO OFF. A hidden password is normal. After login try `tty`,
`uname -srm` and `exit`. Other Unix systems may need different commands.
For DOS, use an **active TTL/RS-232 converter** with flow control.
Never connect the Canon directly to a PC RS-232 port. [DOS setup](../docs/SETUP.md#ms-dos-1).

## What to report

Copy the following and fill in what you know. Please omit passwords and personal data.

```text
Model / keyboard / IC9 Hitachi NH7 / original IC8 NH7:
TTY version / does CODE + SPACE open setup?
Does Typestar BASIC boot on this same machine?
Host OS / adapter / login command / baud and flow control:
Keyboard only / slow echo / normal echo (PC results):
Missing or repeated letters on paper / first LCD error and when:
20 numbered lines complete? / beta comparison if available:
```
