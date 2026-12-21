# Firmware

Source: [firmware/agentlight_ch552/agentlight_ch552.ino](../firmware/agentlight_ch552/agentlight_ch552.ino)

The firmware is deliberately simple: it exposes a USB CDC virtual COM port and switches three LEDs.
Blinking is generated locally so it stays smooth regardless of host load.

## Toolchain

1. Install the [Arduino IDE](https://www.arduino.cc/en/software).
2. *File → Preferences → Additional boards manager URLs*, add
   `https://raw.githubusercontent.com/DeqingSun/ch55xduino/ch55xduino/package_ch55xduino_mcs51_index.json`
3. *Tools → Board → Boards Manager*, install **CH55xDuino MCS51 plain C core**.
4. Select *Tools → Board → CH55x Boards → CH552 Board*, *USB Settings → Default CDC*,
   *Clock Source* matching your board (usually 24 MHz internal).

## Flashing

1. Open `agentlight_ch552.ino`. Adjust the pin `#define`s / `LED_ACTIVE_HIGH` if needed.
2. Enter the bootloader: hold the **BOOT** button while plugging in USB (in the assembled unit, press
   the BOOT button through the hole in the top of the base with a paper clip while plugging in).
3. Click *Upload*. Windows may need the WCH bootloader driver the first time – use
   [Zadig](https://zadig.akeo.ie/) to install **libusb-win32** for the "USB Module" device if the upload
   cannot find the chip.
4. After upload the board re-enumerates as a CDC serial port (VID:PID **1209:C550**), runs a short LED
   self-test, and turns the LEDs off.

Later uploads from the IDE usually work without pressing BOOT (the core resets into the bootloader).

## Serial protocol

Any baud rate (USB CDC). Single characters act immediately; a trailing newline is optional.
Commands are case-insensitive.

| Command   | Action                                          | Reply                         |
| --------- | ----------------------------------------------- | ----------------------------- |
| `R`       | Red on                                          | `OK R`                        |
| `Y`       | Yellow on                                       | `OK Y`                        |
| `B`       | Yellow blinking (400 ms on/off)                 | `OK B`                        |
| `G`       | Green on                                        | `OK G`                        |
| `O`       | All off                                         | `OK O`                        |
| `T`       | Self-test sequence, then restore state          | `OK <state>`                  |
| `?`       | Identify                                        | `AGENTLIGHT 1.0.0 <state>`    |
| `W<n>\n`  | Watchdog: all off if no command for *n* seconds (`W0` = disable) | `OK <state>` |
| other     | –                                               | `ERR`                         |

The Windows daemon sends `W90` on connect and refreshes the state every 30 s, so the light switches
itself off if the laptop sleeps or the daemon stops.

Manual test from PowerShell (replace COM5):

```powershell
$p = New-Object System.IO.Ports.SerialPort COM5; $p.Open(); $p.Write("?`n"); Start-Sleep -m 200; $p.ReadExisting(); $p.Write("B"); $p.Close()
```
