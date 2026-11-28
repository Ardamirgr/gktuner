<div align="center">

# GK Tuner

**ECU calibration · Data acquisition · Flashing & diagnostics**

A native Windows tuning workspace built with Python and Qt.

![Preview](https://img.shields.io/badge/preview-0.30.0-8250df?style=flat-square)
![Platform](https://img.shields.io/badge/Windows-x64-0078D4?style=flat-square&logo=windows)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/Qt-PyQt5-41CD52?style=flat-square&logo=qt&logoColor=white)

[Getting started](#getting-started) · [Calibration](#calibration-workflow) · [Logging](#log-viewer-and-map-tracing) · [Flashing](#flashing) · [Validation](#status-and-validation)

[Changelog](CHANGELOG.md) · [Compatibility](COMPATIBILITY.md) · [Build instructions](packaging/README.md)

</div>

---

## Overview

GK Tuner brings calibration editing, reference BIN comparison, interactive 3D maps, live data acquisition and GKFlasher operations into one integrated desktop workspace.

| Workspace | Capabilities |
| :--- | :--- |
| **Map Editor** | BIN/XDF editing, raw hexadecimal values, interactive 3D surfaces, grouped maps and undo/redo |
| **Comparison** | Up to six reference BINs, byte-level differences, absolute and percentage views |
| **Definitions** | XDF properties, linked axes, item management and reversible patches |
| **Data acquisition** | CCP CAN and ADX K-line logging, CSV/MDF4 playback and live map tracing |
| **ECU tools** | GKFlasher integration, read/write, checksums, diagnostics and recovery |
| **Workspace** | Light/Dark palettes, 75–200% scaling and persistent window layouts |

> [!IMPORTANT]
> **Desktop preview.** K-line logging is experimental, live tuning remains planned, and physical ECU operations have not been performed during development. See [COMPATIBILITY.md](COMPATIBILITY.md) for the supported subset.

## Credits & Acknowledgements

### GKFlasher

GK Tuner's ECU flashing, diagnostics, checksum correction and recovery capabilities are powered by [GKFlasher](https://github.com/Dante383/GKFlasher), an open-source project developed by [Dante383](https://github.com/Dante383), [dmg210](https://github.com/dmg210) and its contributors, with the support of the [OpenGK](https://opengk.org) community.

Special thanks to the developers for their extensive reverse-engineering efforts, ECU research and continued contributions to the Hyundai/Kia tuning community. Their work has been instrumental in making GK Tuner possible.

GK Tuner provides an integrated interface to GKFlasher while retaining its original ECU communication and flashing algorithms.

- **Original project:** [GKFlasher](https://github.com/Dante383/GKFlasher)
- **Contributors:** [GKFlasher contributors](https://github.com/Dante383/GKFlasher/graphs/contributors)
- **License:** [GNU General Public License v3.0](https://github.com/Dante383/GKFlasher/blob/main/LICENSE)

If you find GK Tuner useful, consider supporting the original GKFlasher project by starring its repository.

## Getting started

### Windows distribution

| Package | Usage |
| :--- | :--- |
| `GK-Tuner-0.30.0-Setup-x64.exe` | Standard Windows installation |
| `Portable-x64.zip` | Extract the complete archive to run without installation |

Windows test releases are built in release/0.30.0. Use GK-Tuner-0.30.0-Setup-x64.exe for installation under Program Files by default with Start menu and optional desktop shortcuts, or extract the complete Portable-x64.zip. Python, Qt, CAN logger and GKFlasher are included. Windows adapter drivers remain separate. Uninstall preserves user settings, captures and external BIN/XDF files. This preview is unsigned.

### Application data and directories

The logo sits to the left of the GK Tuner name. Settings are stored under %APPDATA%/GK Tuner; cache and temporary data under %LOCALAPPDATA%/GK Tuner. Default user files live under your home folder in GK Tuner/Bins, Logs, XDF Definitions and ADX Acquisitions; change these folders in Program properties.

Source/build instructions are in packaging/README.md; third-party notices and exact runtime versions are included in the release. The commands below describe running from source.

### Bundled GKFlasher source

- **Source distribution:** GKFlasher is supplied as an ordinary Python source folder containing gkflasher.py, gui.py, configuration, supporting modules and recovery assets.
- **Source selection:** Settings > GKFlasher source folder selects that folder or another updated source checkout. Use included copy restores the bundled sources.
- **Runtime and adapter:** GK Tuner runs the selected source with a private Python runtime included in the install; testers do not need Python installed separately. An app-owned adapter forwards operations, live output and prompts to the source handlers.
- **Implementation boundaries:** There is no GKFlasher.exe and no compiled GKFlasher code inside GK Tuner.exe. Missing custom folders are reported instead of silently switching versions.

### Run from source

Double-click **start_gk_tuner.bat**, or run:

```powershell

python -m gktuner

```

Python 3.11, PyQt5 and PyQtWebEngine are already available on the development machine. On another machine install `requirements.txt`. The existing logger and GKFlasher each retain their own dependency requirements; configure their folders in Settings.

## Workspace and appearance

### Themes and palettes

Flashing and Settings use bounded, scale-aware layouts. In Program properties, Colours > Edit palette changes the interface, working heatmap and comparison heatmap independently for Light and Dark themes. Changes apply immediately and persist; Reset this theme restores its defaults.

Dark-theme table numbers stay white; light-theme text adjusts to heatmap brightness. The 3D view and embedded CCP dashboard follow the chosen colours. Per-trace logger colours stay independent.

## Utilities

### Tools menu

Tools sits between XDF and Acquisition and provides comparison, checksum, GKFlasher, logging and window arrangement utilities. The Difference Tool has a distinct magnifier icon beside the toolbar comparison selector. GKFlasher menu entries open the relevant settings and never start an ECU operation directly.

### Difference Tool

The item list marks differences from the active comparison BIN with a purple background and bold text; changed-item text colours remain independent. Tools > Difference Tool compares two files on disk, showing every changed byte, its hexadecimal address and matching loaded XDF names.

Double-click a row to open its matching XDF item in the Map Editor; overlapping items offer a choice. Reopening the tool preserves its results. It supports copying rows and exporting CSV, and lists extra bytes when file sizes differ.

### Checksum correction

The top toolbar checksum icon and File > Correct BIN checksum use the original GKFlasher checksum handler on a temporary copy of the currently loaded BIN. Unsaved table/BIN edits require saving first. Confirmation lists each current and proposed checksum; accepting updates the working BIN as one undoable change.

Use Save BIN to write the corrected file. Unsupported layouts and images with no checksum regions are reported without modifying the BIN. An already-correct checksum is reported without creating an edit.

## Calibration workflow

1. Open a binary and import its matching XDF.

2. Search or expand a category and double-click an item. Gray entries marked with a circle are inspection-only; their reason appears above the editor.

3. Edit individual cells or select a range and type a number to set every selected cell at once. Selection entry is one undoable, atomic change; invalid values leave every cell unchanged. You can also select a range and apply an operation. Ctrl+C / Ctrl+V copy and paste tab-separated cells. Ctrl+Z / Ctrl+Y undo and redo whole operations.

4. Open a same-size comparison binary and hover cells for differences.

5. Press each table's Save icon to accept its draft into the working BIN, then use Save BIN (Ctrl+S) to update the current file, or Save BIN as (Ctrl+Shift+S) to choose another file. Save As makes that file the current BIN. Validate ECU compatibility and checksums before writing an ECU.

### File commands and history

File contains BIN commands and Recent BINs; XDF contains definition commands and Recent XDFs. Each history keeps the last ten successfully opened or saved paths. BIN icons use 010; XDF icons use DEF, with folders for loading and disk shapes for saving. Undo/Redo use curved arrows.

### Definition browser and window arrangement

Multi-window editing was introduced in version 0.15.

- **Browser organisation:** Categories start collapsed and have folder icons. Categories follow XDF header order; items follow their order in the XDF. Single-click selects; double-click opens. Right-click provides Properties without opening an editor. Drag items within a category or drag categories to reorder them. Custom browser order is saved per imported XDF without modifying its contents. Dragging is disabled during a search. Constants, tables, functions, patches, and flags/switches have different icons and type tooltips.
- **Window management:** Double-clicking additional items opens separate windows in the same workspace, so they remain visible at the same time. The top icon toolbar provides Tile, Side by side, Cascade, Fit to data, and Auto arrange. Windows fit their data instead of stretching to fill unused space; large tables scroll when they exceed the workspace. Drag the thicker window borders to resize manually; this turns off Auto arrange.
- **Navigation and branding:** GK Tuner navigation slides in from the left and pushes the workspace aside. Click a page to navigate and close the menu, including the current page; the menu button also toggles it. The supplied OpenGK SVG sits to the left of the Trebuchet MS wordmark and is used as the application icon. Each icon has a tooltip.

### Table editing and draft management

- **Toolbar:** The per-table toolbar provides Save, Close, Show 3D Graph, Compare, comparison settings, Edit X axis, Edit Y axis, and Properties.
- **Raw hexadecimal editing:** The toolbar includes a 0x toggle for zero-padded raw hexadecimal storage values without conversion. Raw typing and paste edit the stored pattern directly; converted comparison and batch-operation controls are disabled in this view. Toggling back restores converted values.
- **Stored-count adjustments:** With the table focused, + and - (including numpad keys) raise/lower every selected cell by one stored count, independent of conversion. A selection is changed as one undoable draft edit; storage overflow rejects the whole adjustment without wrapping. These raw operations bypass engineering conversion/ranges while retaining storage bounds.
- **Toolbar layout:** The toolbar uses compact icons with tooltips: a 3D mesh, two comparison sheets, and X/Y axis letters. Selection operations appear directly below it, above the data.
- **Saving and closing drafts:** The table Save icon accepts only that table's draft into the working BIN and closes its editor (including its linked graph). It never opens a BIN file-save dialog. Closing a table with unsaved edits offers Save, Discard, or Cancel; Discard leaves the working BIN unchanged.
- **Independent drafts and conflict checks:** Separate tables have independent drafts, including their axis and graph edits. Saved changes color the corresponding item red in Light theme or salmon in Dark theme, relative to the loaded source BIN; activating an editor highlights its item. Overlapping drafts are checked against their original bytes before a merge, preventing accidental overwrites. BIN Save resolves pending drafts and writes the accepted working bytes to a file.

### Reference BIN comparison

- **Reference slots:** The Compare toolbar dropdown -> Load compare BINs (Ctrl+F1) loads up to six same-size reference binaries into global slots. Ctrl+1 through Ctrl+6 selects a slot; every open comparison view uses that active reference. Hover a BIN slot to select it or access Load/replace, Reload from disk, and Unload. The toolbar dropdown is the single Compare menu. Multi-file loading replaces slots 1 onward and leaves higher slots intact; validation completes before any slot changes. Loading a new working BIN clears the reference slots.
- **Comparison modes:** Table Compare buttons toggle the comparison view; Absolute/Difference/Percentage remain separate per table. Absolute shows reference values, Difference shows working minus reference, and Percentage shows that difference relative to the reference. Zero references produce a dash in percentage mode.
- **Visual distinction:** Comparison views are read-only, with a violet/lavender/amber heatmap, a COMPARE banner, and a window-title marker. Working values use cyan/cream/coral with dark, high-contrast text. The workspace background remains the same with zero or multiple editors, using separate Light and Dark colors.

### Interface scaling

Open **Program → Program properties…** (or Settings) to choose Light or Dark and an interface scale from 75% to 200%. Apply appearance changes fonts, controls, table rows, and icons immediately and saves the preference for the next launch. The scale is applied on top of the system's DPI setting and does not change binary values.

### Axes and definition properties

Open Properties from the table toolbar or by right-clicking a map in the browser. General, Rows, Columns, Conversion, and DA association tabs edit the supported definition fields. Edit X/Y axis opens a linked scale or internal axis as a data table; literal labels open the corresponding Properties tab.

Double-click a grid axis header to change a linked or internal breakpoint directly in the working binary, without opening another editor. Shared axis edits refresh every open map that uses that scale and support Undo. Literal XDF labels have no binary address and must be changed in Properties.

Comparison headers are read-only.

Properties alter the working XDF independently from binary edits. Apply/OK validates changes; Cancel discards unapplied changes. Use **Save XDF as…** to persist properties in a new definition file. Save XDF writes the current definition in place; Save XDF as writes a separate file.

Global and scoped row/column/cell equations support arithmetic in X; nonlinear conversions remain view-only. Visibility and DA association values are preserved as metadata; DA indices do not resolve to log channels.

### Interactive 3D graphs and specialised editors

- **3D graph display:** Tables have no view tabs. Show 3D Graph opens a separate window, keeping the table visible. Choose Heatmap + mesh, Filled heatmap, or Wireframe; the graph follows the Light/Dark theme and the table heatmap. X/Y axes show actual XDF breakpoints and units; Z shows values and units, or percentage/difference when comparing.
- **Interactive editing:** Yellow markers track table selections. Click a point to select it, Ctrl-click to toggle selection, and drag a selected point up/down to adjust the whole selection. The drag is a preview until release and commits as one undoable table-draft operation, with storage quantization and XDF limit checks. Esc cancels; an out-of-range release cancels the adjustment.
- **Navigation and undo:** Drag empty space (or right-drag) to rotate, scroll to zoom, and use Reset view to restore orientation. Ctrl+Z/Ctrl+Y work inside the graph. Comparison graphs remain read-only. Closing a table also closes its graph.
- **Constants:** Constants (including single-value tables) have a compact numeric editor with a slider when a usable range exists, comparison value, Copy reference, Save, and Cancel. Constant Save applies the draft to the working binary; Save BIN writes the current file. Closing a pending constant offers Save/Discard/Cancel.
- **Text fields:** Text output (type 4, 8-bit character storage) has a dedicated editable single-byte text field, including VIN, serial and version fields. Text edits remain a table draft until Save, with fixed storage length, explicit 00/space padding and Undo.
- **Flags and switches:** Flags/switches have a dedicated editor with Save/Cancel and comparison state. Saving changes only the XDF mask bits, preserves other bits in the same storage word, and supports Undo. Save BIN writes the file. Flag properties include address, storage size, byte order and mask.
- **Functions and patches:** Functions still use inspection windows. Patches have an editable overwrite workflow described below.

### Grouped maps

- **Creating a group:** Related numeric maps can share a grouped window: Ctrl-select maps in the item list, right-click and choose Open selected maps together, or use Tools > Group selected maps. Use Add maps within the group to include more tables.
- **Layout and surfaces:** Side by side, Stacked and Active table layouts share a resizable 3D pane. Map-list checkboxes control surface visibility; right-click a row to change its surface colour, detach or close the map. The active map controls point editing and global undo.
- **Axis compatibility:** Different Z units have separate labelled scales; X/Y units and breakpoint types must match for surfaces to overlay.
- **Drafts and persistence:** Each table retains its own draft and Save/Close handling. Group layout and visibility restore with the session. Right-click selected table cells for smoothing and row/column interpolation.

## XDF management and patches

Select items in the browser and use Ctrl+C/Ctrl+V or its Copy/Paste context actions. Multiple items can be selected with Ctrl/Shift. Copies get new IDs and a Copy of title; BIN contents are unchanged. Clipboard copies preserve XML metadata, categories and effective storage defaults. Linked scales stay shared within the same XDF; copying across XDFs also brings referenced scale definitions with remapped links.

Linked scale selection in Rows/Columns opens a name search and a category tree. Browse X Axis/Y Axis or filter by part of a map name, then select the scale. Address fields accept both prefixed and bare hexadecimal, for example 0x1A0 and 1A0.

Use XDF -> Add new item, choose a type, then enter its details in Properties. The first window contains only the item type. No item is added if you cancel before applying. New items use the header defaults; Properties edits the supported storage, units and conversion fields.

Remove item is available in the XDF menu and browser context menu. Removing a definition leaves BIN bytes unchanged; referenced axis scales must be unlinked first.

XDF -> Edit XDF header edits title, description, author, version, base offset, BIN region size, new-item defaults and categories. Advanced XML preserves and permits editing other header metadata, including checksums, sync groups and DA information; it does not execute checksum calculations or encryption.

Header Apply validates the edits and saves the current XDF file. The separate Save XDF header button has been removed. Save XDF as remains available in the XDF menu.

### Patch application and removal

- **Working and reference states:** A patch window reports the working BIN state and the selected comparison BIN state. Apply patch / Remove patch change the working BIN as one undoable operation; Save BIN writes the result to disk.
- **Validation:** Expected base bytes and patch bytes are checked entry by entry before any mutation. Normal Apply blocks the entire patch on a mismatch. The mismatch list shows only affected entry names and their start addresses; individual differing bytes are not expanded.
- **Conflict handling:** Force apply is available for conflicting data after an explicit warning, defaulting to No. It still validates addresses, sizes and overlapping entries. Undo restores the exact pre-force bytes; Remove patch restores declared base bytes, which may be different.
- **Partial and unverified patches:** Matching partially applied patches can be completed safely. Entries without base data require explicit unverified-application confirmation and cannot be removed automatically without original bytes.

### Patch creation and editing

Edit patch provides title, description, visibility, categories and entry creation/edit/deletion. Each overwrite entry has a name, address, patch bytes, computed byte size and optional base bytes.

From XDF map supports mixed-case XDF IDs and opens an isolated map copy: edit its values and Save to generate entries with original base bytes and changed map data. Noncontiguous map storage becomes multiple entries; stride gaps are preserved.

Saving a patch definition changes only the working XDF until Save XDF is used.

### Session persistence

The program restores the last BIN/XDF file paths, open item windows, active item, window arrangement, browser width, main-window geometry and selected page at startup. Theme, scale, recent files and custom item order also persist. Only saved files are reopened; table/BIN close prompts resolve unsaved changes before exit. Focus workspace has been removed.

## Log viewer and map tracing

Logging > Open separate log window detaches the same viewer while leaving Map Editor available. Dock log viewer or close the separate window to return it to the main app. Graph configuration, loaded data and active capture stay intact.

Move Log position or click a graph point to pin the selected sample while working on maps. Clear point removes the pinned location. Following live CAN data traces the latest sample; live ADX K-line samples also update map tracing. Recorded CAN and K-line CSV files can be opened in the graph viewer.

Open a map's crosshair toolbar action to link X/Y axes to log channels. Automatic links recognize RPM and final cylinder charge with compatible units. Other quantities require an explicit channel choice; matching units alone cannot distinguish coolant/intake temperature or throttle/load.

Ambiguous or missing channels require explicit selection; multiplier and offset handle unit conversions. Links persist per XDF item. The highlighted cells bound the operating region between breakpoints, with endpoint saturation outside the axis range. Unknown/nonnumeric/nonmonotonic axes are not traced. Highlighting never changes map values or edit selection.

For an RPM/load map, select the engine-speed channel for the RPM axis and the matching load channel for the other axis. Leave multiplier at 1 and offset at 0 when units match.

Breakpoints are the numbers along the table's edges; edit them in Properties - Columns (X) or Rows (Y), or fix the linked scale there. They must be numeric, ordered and distinct. The channel-link dialog shows the current axis range or explains which axis needs fixing.

DA association is retained for XDF compatibility and does not configure this feature.

## CAN logging

Logger offers recording and live monitoring, CSV and MDF4 playback, and up to eight configurable charts. Automatic Y limits use the full loaded log. Manual Y limits remain available in chart settings. Connection settings shows the adapter, CAN bitrate and DAQ rate and can be collapsed.

- **Recording format:** Completed recordings default to compressed MDF 4.10, with CSV as an alternative.
- **Metadata:** Log details include the filename, driver, vehicle, engine, ECU, location, event, weather and notes. New MDF4 files store details in the measurement header. New CSV exports put them in a single `# GK Tuner metadata:` line before the column headers. Other CSV readers can skip this line.
- **Compatibility:** Existing CSV files and their JSON metadata sidecars can still be opened. MDF4 playback supports decoded numeric measurement channels. Raw bus frames require separate decoding.

- **Backend integration:** The backend is the sibling `ECU Reverse Engineering/ca663056 CCP/Logger/ccp_studio.py`. Its Session, signal definitions (including the boost controller), decoders, acquisition planning and CSV writer are reused. QWebChannel connects the dashboard directly to GK Tuner's shared capture session without an HTTP server.
- **Adapter ownership:** CAN, K-line and GKFlasher cannot acquire the adapter concurrently.
- **Capture and storage:** Opening Logging loads metadata and the last opened CSV file, or starts empty if none is available; Start capture/monitor opens the adapter. All recording defaults use the configured Logs folder, including CCP, K-line and legacy GKFlasher KWP logging. CCP picks up folder changes before its next capture.

## K-line logging

Select K-line - ADX serial above the logger to use the same dashboard as CCP. Import an ADX or select a recent definition, choose the serial port, then select supported channels. Connection settings also shows the ADX's initial and monitor speeds, optional receive-checksum verification and Review transport.

Baud rates follow the definition; the supplied Downloads SIMK43 file starts at 10,400 and sets its data requests/replies to 120,000 baud.

CSV log records to the selected file with overwrite confirmation. Live monitor opens no CSV and keeps a rolling 30-second graph window. Both modes provide the same traces, live values, cursor, time sliders, colors, scaling and detached viewer as CCP. Graph layouts, channel choices and connection preferences are saved separately per ADX. Unsupported channels are disabled with an explanation.

For the recognized SIMK43 monitor, replies are received during the ADX's post-request pause. The pause and 60 ms ECU turnaround overlap, restoring approximately 9 Hz on the tested COM5 setup without changing baud settings, receive timeout or minimum request spacing. CSV and Live monitor checks with receive-checksum verification reached 8.84-8.92 Hz; other ECU/adapter combinations may differ.

ADX recordings and exports include an ADX format marker so opening them in the CCP viewer preserves their engineering values. To verify the UI without hardware, run `python -m tools.verify_kline_ui`. Hardware checks require explicit `--bench-port` and `--adx` arguments; the bench harness permits only reviewed logging commands and the rates declared by that ADX.

## Flashing

GKFlasher input pickers and read/checksum/conversion output use the configured Bins folder by default. Explicit file paths are preserved; relative filenames resolve under Bins. Legacy KWP logging uses the configured Logs folder.

Operation output uses a draggable divider instead of a fixed-height log box. The divider position is remembered. Expand log opens the same live output in a separate resizable window that can be maximized; closing that window does not cancel the operation.

The Flashing & ECU tools page defaults to **K-Line**. Connection settings provide an editable/refreshable adapter selector, automatic or manual ECU selection, and the diagnostic-session speeds from GKFlasher's own ECU catalog. Default and the explicit 10,400-baud selection both use the initial-speed session without a baud-change parameter.

Higher speeds use the selected catalog index to negotiate with the ECU. CAN disables the K-Line speed choice. Settings persist between sessions.

- **Read / Write:** calibration, program and full reads; calibration, program and full writes; identification and adaptive-value clearing.
- **File tools:** checksum correction to an output copy, BIN-to-SIE and SIE-to-BIN conversion. Existing destinations, including the input file itself, can be replaced after an overwrite warning. Conversion and checksum results are staged before replacement. GKFlasher reviews calculated checksums before saving them.
- **Diagnostics:** ECU identification, DTCs, adaptive values, VIN reading and writing.
- **Immobilizer:** status, reset, SMARTRA neutralization, key teaching, limp-home activation/password changes and the VIN-to-PIN calculator. The original GKFlasher input dialogs and handlers are reused.
- **Recovery:** RSW boot software, application, calibration, full image and virginization; BSL hardware information, internal-ROM/external-flash reads and external-flash writes, with bootstrap speed, read size and flash-layout choices.
  - **RSW:** RSW requires CAN. This installed handler writes Boot1/Boot2 together; separate CLI Boot1/Boot2 flags have no implemented handler.
  - **BSL:** BSL uses its own automatic bench-adapter detection.
- **Advanced:** a custom read address range, MTOS payload/key and the original KWP logger. MTOS is experimental.
  - **Cancellation:** Cancel operation is available during reads, monitors and writes.
  - **Write cancellation:** Writes require a separate warning confirmation before the CLI is terminated; a partly programmed ECU may require bench recovery.
  - **Read/monitor cancellation:** Read/monitor cancellation first requests cooperative stop, with process termination after two seconds if blocked.
  - **Legacy logging:** The legacy logger writes log.csv in the configured Logs folder and asks before replacing an existing capture.

- **Process architecture:** GK Tuner launches the selected GKFlasher Python source through its private Python interpreter and adapter. The separate process reuses the existing GKFlasher operations and returns logs, progress, prompts and results over stdin/stdout. The tuning app does not load GKFlasher modules.
- **Backend ownership:** The original flash algorithms stay in GKFlasher, including the existing GUI-only operations exposed by the CLI adapter.
- **Connection lifecycle:** Adapter ownership remains exclusive through PIN/VIN prompts and until the process releases its resources. Opening this page does not open a connection. Physical ECU operations have not been performed during development.

## Status and validation

Read [COMPATIBILITY.md](COMPATIBILITY.md) for the exact supported subset and remaining work toward TunerPro parity. **This is a desktop preview, with experimental K-line logging. Live tuning remains planned.** Map Editor saves do not recalculate checksums; use Flashing -> File tools -> Correct checksum to create a corrected copy through GKFlasher.

### Offline regression tests

Run the offline regression suite:

```powershell

python -m unittest discover -s tests -v

```

No hardware access is required by these tests. Existing backends are referenced rather than vendored; their licenses and attribution remain with their source projects. GKFlasher's source tree includes its GPL license. Distribution of a bundled application needs a deliberate licensing decision before release.

### GUI verification

The complete embedded logger UI can be verified on Windows with `python -m tools.verify_logger_ui`. It checks empty startup, last-log restoration, test-only CSV fixtures, filtering, trace settings, zoom/fit, Light/Dark rendering and CSV import/export without opening hardware.

Logger UI checks send real mouse events to the embedded browser at 75%, 100%, 150% and 200% scaling, at 1440×900 and 1050×680. They check visible capture controls, connection inputs, the gear dialog and pointer/marker alignment. Start/Stop checks mock capture so no adapter opens. The time slider has an explicit blue track and circular handle for Qt’s browser.

The logger applies the program scale after attaching its browser page and reapplies it after page loads, so saved scaling also works on first opening and reload. Startup checks include a saved 150% scale.

Run `python -m tools.render_flashing_preview` to render all Flashing sections in both themes without loading the hardware backend.

### Adapter support and recovery validation

CAN logging and flashing select GS-USB, native PCAN, SLCAN or native Vector explicitly. Set the adapter channel and bitrate; SLCAN also has a serial baud setting. PEAK and Vector require their vendor Windows drivers/runtime DLLs.

Recovery write confirmation previews GKFlasher checksum validation and allows an explicit override without changing the input file. At 1366 x 768 (100% scaling), all Flashing pages fit without content scrollbars; Recovery and Advanced use sub-tabs.

---

**Release checklist:** Every new application version must have an entry in [CHANGELOG.md](CHANGELOG.md) before a release can be built.

<div align="center">

**GK Tuner** · Calibration, acquisition and ECU tools.

</div>
