# SELPHY CP1500 patcher

Unofficial firmware patches for the Canon SELPHY CP1500 photo printer.

| Patch | What it does |
|---|---|
| **Filter for app prints** | Prints from the SELPHY Photo Layout app use the printer's **Filter** setting (Vivid and others). Normally it only works for SD card prints |

**This repo contains no Canon firmware.** You download Canon's official file yourself, and the **[patch page](https://sk360.github.io/selphy-cp1500-patcher/)** makes a patched copy on your own computer.

> [!WARNING]
> **This can permanently break your printer.** These are unofficial changes to the printer's firmware, and they aren't made or supported by Canon. If an update goes wrong, the printer may never turn on again, and there's no known way to recover it. Use them at your own risk.

## What to expect from the Filter patch

| Print from | Uses the printer's Filter? |
|---|---|
| SD card | Yes, as before |
| SELPHY Photo Layout app | **Yes, with this patch** |
| AirPrint (such as the iPhone Photos share menu) | No |

- The app still ignores Brightness, Color Adjustment, Smooth Skin and Correct Red-Eye set on the printer.
- Image Optimize doesn't need a patch. The app has its own switch, "Image Optimize When Printing".

**How much it's been tested:** flashed on one printer, with the iOS app. That printer was updated to Canon's 1.0.8.0 first. The Android app hasn't been tried.

## Before you start

- **Canon's terms.** Canon's download terms don't allow modifying or reverse engineering the firmware. Read them and decide for yourself.
- **Your warranty** may not cover a printer with modified firmware.
- **Future Canon updates.** A new Canon version would probably remove the patch, and the printer might refuse to install it. See [Version numbers](#version-numbers).
- **You'll need** an SD card you can erase and the printer's power adapter.

## 1. Update to Canon's 1.0.8.0 first

Use the app or Canon's website. Then print something from Photo Layout. **If anything doesn't work, stop here.**

## 2. Get Canon's firmware file

1. Open [Canon USA's CP1500 support page](https://www.usa.canon.com/support/p/selphy-cp1500) and go to **Firmware**. Outside the US, use Canon's support site for your region.
2. Download **SELPHY CP1500 Firmware Update, Version 1.0.8.0** for Windows or macOS.
3. Open the download and find `CP1500_1080.cnn`.

The patch was made from a macOS download. The Windows one should contain the same file, but that hasn't been checked. The tool refuses any file that isn't an exact match.

## 3. Make the patched file

**In a browser:** open the **[patch page](https://sk360.github.io/selphy-cp1500-patcher/)** and choose `CP1500_1080.cnn`. The page works entirely on your computer, and your file isn't uploaded. To use it offline, download [`index.html`](index.html) and open that instead.

**Or with Python 3:** download this repo (Code > Download ZIP), then run:

```bash
python3 patch.py CP1500_1080.cnn filter
```

Either way you get `CP1500_1081.cnn`. The tool checks Canon's file before changing it, and checks the result before saving it.

"1081" is just a name used here. It isn't a Canon version.

## 4. Put it on an SD card

1. Format the SD card. **This erases everything on it.**
2. Copy `CP1500_1081.cnn` to the card. Don't put it in a folder, and don't put any other firmware file on the card.
3. **On a Mac,** delete the hidden file macOS adds, because the printer may pick it up instead. Replace `CARDNAME` with your card's name:

   ```bash
   find /Volumes/CARDNAME -name '._*' -delete
   ```

4. Eject the card.

## 5. Flash the printer

1. Plug in the power adapter and turn the printer on.
2. Insert the card at the SELPHY logo screen and press OK when it asks to update.
3. **Don't touch anything for about a minute.** The printer turns itself off when it's done.
4. Turn it back on and remove the card.

**To check it installed,** put the card back in. The printer should say it already has the latest version. If it says that the *first* time you insert the card, the patch was not installed.

**To check it works,** print the same photo from Photo Layout twice: once with the printer's Filter on Vivid and once with it Off. They should look different.

If you see "Problem with new firmware file", the printer rejected the file. Format the card and start again from step 4.

## Undoing the patch

The printer won't install Canon's 1.0.8.0 file over the patch, because it only accepts higher version numbers. Make a copy of Canon's firmware with a higher number instead:

- **In a browser:** on the [patch page](https://sk360.github.io/selphy-cp1500-patcher/), choose "Back to Canon's firmware".
- **With Python:** `python3 patch.py CP1500_1080.cnn undo`

Flash the resulting `CP1500_1082.cnn` the same way. It's Canon's firmware with only the version number and checksum changed. This only works if the printer still turns on, and it hasn't been tried on a real printer.

**After undoing, you can't reinstall the same patched file,** because its number is now lower than the printer's. You'd need a newer release of the patch with a higher number.

## Version numbers

The printer compares an internal number, not the version name:

| File | Internal number |
|---|---|
| Canon's 1.0.8.0 | 1.40 |
| `CP1500_1081.cnn` (patch) | 1.41 |
| `CP1500_1082.cnn` (undo) | 1.42 |

If Canon's next release is numbered 1.41 or 1.42, a printer running one of these files may refuse it. The printer may still show 1.0.8.0 as its version, because the name isn't changed.

## How the Filter patch works

Each type of print job has a table of functions, one per setting. If an entry is empty, the printer's own setting is used. SD card jobs leave the Filter entry empty, but app jobs fill it with a function that always returns "no filter".

The patch removes the one instruction that fills in that entry. In the finished file, 29 bytes differ:

| Offset | Bytes | What |
|---|---|---|
| `0xDBB3C` | 20 | The instruction, inside the compressed program |
| `0x4B2D83` | 4 | Checksum of the compressed program |
| `0xA0020` | 4 | Checksum of the whole image |
| `0x6077D6` | 1 | Internal version, 1.40 to 1.41 |

## Adding a patch

All patches live in one list near the bottom of [`index.html`](index.html), and `patch.py` reads the same list. Each entry has the byte changes, the output name and the SHA-256 of the finished file.

- **Give each new file a higher internal version number** than every file already published. The undo file must always have the highest one, so it needs a new number too.
- **Only one patched file can be installed at a time.** Each one starts from Canon's firmware, so installing a second patch replaces the first. To get both, they have to be combined in one file.
- **Fix both checksums.** The XOR of all 32-bit words from `0xA0000` to the end of the decoded image must be zero, and the compressed program has its own CRC.
- **Don't recompress the program with ordinary gzip.** The printer's bootloader only reads stored and fixed-Huffman blocks. The updater would accept the file and flash it, but the printer then couldn't start.

## Reporting problems

Open an issue with your printer's firmware version, the app and phone you used, and what the printer showed. **Please don't attach firmware files,** original or patched.

## Special thanks

To the mods of r/canon, who banned me for sharing this because it was "advertising and self promotion." You caught me. Here's the whole scheme:

1. Give away a free, open source tool.
2. Show no ads, collect no data and ask for no money.
3. Make people find their own firmware file.
4. Warn everyone in bold that it could kill their printer.
5. Profit???

Thank you for protecting the Canon community from a Canon printer working slightly better.

## License

The tool and documentation are under the [MIT License](LICENSE). That doesn't cover Canon's firmware, which belongs to Canon.

This project isn't affiliated with or endorsed by Canon. Canon and SELPHY are trademarks of Canon Inc.
