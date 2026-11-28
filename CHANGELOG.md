# GK Tuner changelog

Versions are listed newest first. Early development versions are written here with
three components (for example, 0.9 is listed as 0.9.0).

## [0.30.0]

### Added

- Save completed recordings as compressed ASAM MDF 4.10 by default, or choose CSV. Logger and Live tuning can open CSV and MDF4 logs, including through drag and drop.
- Capture details are embedded in MDF4 headers and in a comment line in CSV files. The Name field sets the saved filename, and existing CSV metadata sidecars can still be read.

### Fixed

- Logger charts and Live tuning timeplots use the full log's signal ranges when autoscaling. Zooming, panning and moving the cursor do not change the vertical scale.

## [0.20.25]

### Changed

- Removed the standalone Dashboard page. Live tuning remains the main workspace for arranging maps, plots and instruments.
- The Dashboard panels toolbar button still opens saved gauges and readouts as a docked or floating window alongside any workspace.

## [0.20.24]

### Changed

- Live tuning updates timeplots, statistics and histograms faster during capture by sharing parsed signal data and updating the rolling sample window in place.
- Scrubbing a timeplot reuses the plotted traces and redraws the cursor and readings. Minimized Live tuning panels resume updating when restored.
- The logger loads saved samples into Live tuning when that workspace is opened. Logger graph readings and map cursor overlays do less work per update.

## [0.20.23]

### Changed

- Restored the timeplot gesture hint on hover and made its horizontal scrollbar more visible. Live tuning topic tabs have borders between them.
- Dark-theme Compare uses a lighter lavender-to-amber heatmap with contrast-aware cell text.

### Fixed

- Warning and Danger appear in the panel title bar so gauges, bars and readouts stay the same size during an alert.

## [0.20.22]

### Changed

- Dark-theme maps use a brighter rose, yellow and green heatmap. Cell text uses whichever foreground has better contrast against the cell colour.
- Live tuning has bolder topic tabs, panel titles, plot axes and dial markings. Timeplot gesture help is available from the plot toolbar so it stays out of the trace area.

## [0.20.21]

### Changed

- Logged readouts show up to two decimals at magnitudes of 5 or more and up to six below 5. CSV exports retain their recorded precision.
- Timeplot signal titles are larger and bold, with the cursor reading alongside each title.
- Dials and level bars use tighter framing and show configured warning ranges in yellow and danger ranges in red. Use Fit to instrument to tighten the size of an existing window.

## [0.20.20]

### Changed

- Live tuning timeplots have zoom controls, a horizontal scrollbar and drag-to-pan. Trace lanes have clearer grids, labels and cursor readings.

### Fixed

- Timeplot and histogram axes use plain numbers with at most two decimal places. Histograms display a right-hand sample-count axis with integer ticks and scale the bars against it.

## [0.20.19]

### Changed

- Live tuning timeplots show each signal's value at the shared cursor. Click or drag the cursor to inspect a sample.
- Live tuning parameter panels use the full Map Editor, including Save and Close, Compare, 3D, axis editing and log links.

### Added

- Start and stop Live Monitor from Live tuning using the Logger connection. Timeplots, gauges, statistics and linked map crosshairs follow incoming samples. Use Follow live to return to the latest sample after scrubbing.

## [0.20.18]

### Added

- Live tuning has saved topic tabs for arranging runtime lists, digital gauges, timeplots, histograms, statistics and XDF parameters in one workspace. Add, rename and reorder topics and move or resize their panels.
- Timeplots share the log cursor with gauges and map operating-region highlights. Parameter panels edit the working BIN through the same drafts used by Map Editor.

## [0.20.17]

### Added

- The main toolbar can show or hide the Dashboard panels window. Drag its title bar to float it or dock it on any edge. GK Tuner remembers the window's placement and size.

## [0.20.16]

### Changed

- Dashboard panels are independent windows with title bars and resize borders. The main Dashboard and the pinned pane remember their own positions and sizes.
- New gauges and level bars use the signal's range when available, with recorded values as a fallback. You can override the range in the panel settings.

### Added

- Set upper or lower warning and danger thresholds. Panels highlight in amber or red while the selected signal is outside the configured limits.

## [0.20.15]

### Changed

- Dashboard dials have a needle, numbered intermediate values, and major and minor ticks. Level bars use a vertical segmented scale with intermediate values and a position marker. Both show the exact reading and units alongside the scale.

## [0.20.14]

### Added

- Customize Dashboard with digital readouts, dial gauges, level bars and multi-signal lists. Set each panel's signals, title and width, and set the range for dials and bars.
- Select, edit, remove or reorder panels. The layout is saved and adapts when pinned beside Map Editor or Logger.

## [0.20.13]

### Added

- Dashboard with large digital readouts for CAN and K-line captures and CSV logs. Choose the signals to display and pin the readouts beside Map Editor and Logger. The app remembers the selection and pin setting.
- Dashboard follows the latest live sample during capture and shows the selected point when you scrub a saved log.

## [0.20.12]

### Changed

- Help is now a regular menu next to Program.

### Fixed

- ECU read completion messages show the saved file’s absolute path once, including Windows network share paths.
- Changing a map’s display precision refits its columns so cell editors have room for the extra digits.

## [0.20.11]

### Added

- Compare raw HEX storage in Absolute, Difference and Percentage modes. Differences use signed hexadecimal, while percentages are calculated from the raw counts and shown in decimal. Comparison stays read-only.

### Fixed

- Switching comparison modes, selecting another reference BIN or returning to the working table preserves window geometry, column widths, scroll position and selection. The comparison banner stays below the table.

## [0.20.10]

### Fixed

- Dragging XDF items to reorder them keeps every item in the browser and remembers the new order. Selected items from the same category move together.
- The log-axis linking dialog keeps its channel and conversion controls within the window at higher display scaling, without a horizontal scrollbar.

## [0.20.9]

### Added

- Group related maps in one window from the item-list context menu or Tools. Add maps to an existing group, arrange editable tables side by side or stacked, or show only the active table. Resizable panes keep the tables and shared 3D view together; individual maps can be detached again.
- Shared 3D surfaces have per-map colours and visibility controls, common physical X/Y axes, and labelled Z scales by unit. Select a map to edit its points by dragging; comparison surfaces remain read-only. Maps with incompatible X/Y units or breakpoint types are excluded from the active overlay.
- Group membership, arrangement, pane sizes, active map, graph style, colours and visibility restore with the session. Each map keeps its own draft, Save/Close prompts and undo history; Save BIN writes committed changes to disk.

### Fixed

- Right-click table commands include smoothing, row/column interpolation, copy/paste and one-count adjustments. Smoothing blends selected neighbours without changing unselected cells, works in converted or raw HEX view, and is one undoable draft edit.
- A single grouped-map window stays within the available workspace when the main window or interface scale changes. Table panes adapt to narrower widths instead of requiring each map window to be moved and resized.

## [0.20.8]

### Changed

- The private GKFlasher runtime includes can-isotp 2.0.7, needed by newer GKBus versions. A selected GKFlasher folder still needs its compatible GKBus dependency; the logger retains its existing GKBus version.
- MTOS offers the modes supported by the selected backend: legacy full binary, or the newer hello, memory dump, payload and loader modes with their matching inputs.

### Fixed

- GKFlasher 1.0.106 operations now use its GKBus device/channel API instead of requiring the removed CanHardware/KLineHardware classes. K-line discovery, session-speed forwarding and native CAN driver options follow the new API; older GKFlasher sources remain supported.
- The source adapter supplies the new GUI handlers' bus-name constant without running GUI startup code, and closes both device and protocol when the newer native CLI returns them separately.
- MTOS forwards the newer mode, key, payload and dump-range arguments, and closes the bus without sending diagnostic commands after MTOS takes control.
- Cleanup failures no longer replace the original operation error, and exceptions without a message show their type.
- K-line calibration reading with 1.0.106 was confirmed at 10,400 baud. Its Identify ECU routine can still time out on the additional immobilizer query after fetching ECU identification; physical flashing and CAN validation remain pending.

## [0.20.7]

### Added

- XDF flags can be enabled or disabled and saved to the working BIN with undo support, preserving unrelated bits. Flag properties include address, storage size, byte order and mask. Save BIN writes the changes to disk.

### Changed

- CAN logging uses one detected-adapter dropdown with refresh, matching the K-line port selector.
- One log-position slider selects a point for map tracking and moves through the capture. Plot dragging and zoom remain available.

### Fixed

- Logger signal selection remains visible with connection settings expanded on smaller screens and at higher display scaling; connection settings scroll within their allotted space.
- Trace value overlays move to either side and narrow to keep the mouse cursor clear.
- XDF category slots A/B/C appear as nested folders, including patch subcategories. Searching, active-item highlighting, comparison colours, copy/paste selection and saved ordering follow the hierarchy.

## [0.20.6]

### Fixed

- CANable logging and Live monitor could connect to CCP but time out on the next command. GKBus's CAN hardware adapter now uses bounded native CAN reads/writes instead of Scapy's sniff/socket-pool path, while retaining GKBus's CCP protocol and transport. Both dashboard modes were verified on the bench ECU with 24 signals at approximately 100 Hz and no incomplete cycles.
- CANable / GS-USB adapters now appear in discovery using USB enumeration; the installed python-can backend's generic auto-detection returned an empty list.
- CCP timeouts report the failed command instead of an empty error, and CAN handles are released once when stopping or restarting a capture. PCAN, Vector and SLCAN still require physical adapter validation.
- Reloading the CAN backend cannot wrap the CCP adapter twice and close a newly opened CAN handle.

## [0.20.5]

### Fixed

- Comparison tables now use the selected comparison BIN's linked and internally stored X/Y breakpoints. The table, 3D graph and live tracking update together when switching comparison BINs or returning to the working BIN. Literal XDF labels remain unchanged; cell differences are still calculated by row and column without resampling.

## [0.20.4]

### Changed

- Thicker purple operating-point box and outside axis guides, scaled with the interface size.

### Fixed

- Shift+Minus entries such as -1 subtract from each selected cell instead of setting an absolute negative value. Negative percentages, repeated shifted-sign entries and undo are supported. Ordinary cell editing still accepts absolute negative values, and unshifted/numpad Plus/Minus still step by quantum.

## [0.20.3]

### Changed

- K-line connection settings use one serial-port dropdown with refresh. Removed the duplicate text field and session-speed display; baud rates still follow the ADX.
- The logger's View metadata button opens a read-only view of the displayed log's saved notes and capture information. Logs without saved notes still show the available file and channel details.
- Live map guides run outside the purple tracking box toward the top and left axes, with no crosshair inside the box.

### Fixed

- Focused text fields, descriptions and other editable controls have a contrasting outline in both themes.
- Shift+Plus starts a relative cell entry such as +1 or +1% without changing the stored value first. Unshifted and numpad Plus/Minus retain quantum stepping; Shift+Minus starts a negative entry.
- Metadata follows the log currently displayed, including restored logs and captures kept after cancelling the save dialog.

## [0.20.2]

### Added

- Relative map-cell input: +1%, -1%, +5, *2 and /2 apply to each selected cell as one undoable edit.
- Log details for driver, vehicle, engine, ECU, location, event, weather and notes, saved beside the CSV in a matching .csv.json file.
- Detected serial-port and CAN-adapter selectors in the logging connection settings.
- Automatic, unique ECU read filenames in the configured Bins folder when the read-output field is blank.
- A distinct map-and-trace application icon, separate from GKFlasher's icon. OpenGK branding is retained in the navigation menu.

### Changed

- Default user folders now live under Windows' configured Documents location, including redirected and OneDrive folders. Existing custom folder choices are retained.
- CSV captures are named after stopping. Timestamped captures are written during recording and kept if the save dialog is cancelled; Live monitor does not create a CSV.
- Logging uses the installed GKBus hardware interfaces. CCP commands use its protocol and transport with response-counter checks; ADX logging uses a raw transport to preserve definition-specified framing, baud rates, pauses and echo handling. Physical PCAN, Vector, SLCAN and GS-USB operation still needs adapter testing.
- Live map tracking uses one translucent purple cell-sized marker and a crosshair, interpolated between breakpoints instead of outlining up to four cells.
- Comparison banners sit below table data, keeping the first row aligned when comparison is enabled.

### Fixed

- Logger errors now update the session state and release the controls instead of leaving the dashboard showing a recording with an unusable Stop button.
- Expanded flashing output follows new operations, cleared output and updates while its window is closed.
- Separate log-viewer and flashing-output windows have application icons and independent taskbar entries.
- Item properties scroll individual pages without a horizontal scrollbar from an inactive tab. The description field is smaller, and the selected tab has a contrasting outline.
- The equals/plus and minus/underscore keyboard pairs consistently raise or lower selected stored values, including shifted and numpad keys.
- Address-range reads show specific errors for missing, malformed, reversed or out-of-range hexadecimal addresses before selecting output or connecting.

## [0.20.1]

### Added

- Drag and drop BIN/ROM/ORI, XDF, ADX, log CSV and SIE files into their editors or viewers. BINs dropped onto flashing and Difference Tool path fields select the file without starting an operation. Multiple BINs load a working file and up to six comparisons.

### Changed

- Separate BSL read-output and write-input fields, with a save picker that accepts new read-output filenames and an open picker for existing write inputs.

### Fixed

- Pasting a copied map rectangle over a selection of the same size starts at the selection's top-left cell, including raw HEX view, instead of the active cell at its opposite corner.
- GKFlasher BSL I4 erase polling uses the correct flash-ready bit for ST memory. The fix changes only the I4 driver binary; the original bsl.py is retained.

## [0.20.0]

### Added

- Tools menu between XDF and Acquisition, with comparison, checksum, GKFlasher, logging, and window arrangement utilities.
- Double-click navigation from Difference Tool results to the matching XDF item in Map Editor, with a choice when items share an address.

### Changed

- Difference Tool uses a distinct byte-list/magnifier icon beside the comparison selector, with its menu entry under Tools.
- Reopening Difference Tool preserves its file paths, results, and window position.
- GKFlasher menu entries open the relevant settings page without starting an ECU operation.

### Fixed

- All capture defaults use the configured Logs folder, including legacy GKFlasher KWP logging. CCP picks up folder changes before the next capture, while existing captures remain exportable.
- GKFlasher file pickers, read outputs and checksum/conversion results default to the configured Bins folder. Explicit paths remain unchanged; relative filenames resolve under Bins.
- Restored approximately 9 Hz SIMK43 K-line logging by receiving replies during the ADX's post-request pause, overlapping it with the ECU turnaround instead of adding both waits. ADX baud settings, minimum request spacing, receive timeout and 60 ms reply turnaround are retained. CSV and Live monitor bench captures reached 8.84-8.92 Hz with checksum verification enabled.

## [0.19.8]

### Added

- Difference Tool for comparing two BIN files by hexadecimal address, with both byte values and matching loaded XDF item names.
- Support for overlapping item names, axes, flags, patches, files of different sizes, copying selected differences, and CSV export.
- Purple backgrounds and bold text for XDF items that differ from the active comparison BIN, including axes, masked flags, and patch entries.
- Automatic highlight updates when editing the working BIN or switching/reloading comparison files, with an editable per-theme highlight color and independent changed-item text colors.

### Fixed

- Corrupted text in the comparison BIN menus.
- Dark-theme heatmap numbers remain white in working, comparison, and raw views, including custom palettes. Light-theme text retains automatic contrast.

## [0.19.7]

### Fixed

- K-line logging retains the 60 ms reply-to-request pause at 120,000 baud, preventing the skipped pause that caused occasional unanswered requests and visible retry delays.
- SIMK43 responses are read through their final data byte and checksum before publishing a sample, preserving ADX channel offsets.
- Receive-checksum verification checks the complete SIMK43 response.

### Changed

- The additional turnaround reduced the tested ADX's capture rate from approximately 9 Hz to 6 Hz. COM5 captures completed without missed replies with checksum verification enabled; results remain dependent on the ECU and adapter.

## [0.19.6]

### Fixed

- K-line logging follows the loaded ADX's connection commands and per-command baud rates, removing the forced 10,400-baud override and diagnostic-session filtering.
- Connection settings show the ADX's initial and logging speeds; the supplied SIMK43 definition uses 10,400 then 120,000 baud.
- Live monitor and CSV recording retain the ADX speed transition and disconnect cleanly in the COM5 checks, without modifying the definition file.

## [0.19.5]

### Changed

- K-line and CCP share the same logging dashboard, graph controls, trace settings, cursor, blue time sliders, scaling, palettes, exports, and detached viewer.
- Switching logging transport preserves the loaded log and viewer.
- K-line connection settings provide ADX import/recent files, serial-port selection/refresh, session speed, checksum verification, and transport review.
- Signal names, units, and supported-channel counts come from the ADX. Unsupported channels remain visible with an explanation.

### Added

- K-line Live monitor with live values and a rolling 30-second graph window, without creating a CSV file.
- Separate per-ADX selections, graph layouts, colors, and connection preferences, independent of CCP settings.
- ADX CSV identification to preserve engineering values during import/export, and missed-read counts in the capture display.
- COM5 checks for monitoring, recording, detaching, stopping, and disconnecting at this version's fixed 10,400 baud.

## [0.19.4]

### Fixed

- SIMK43 K-line logging uses the default 10,400-baud session, skipping the imported high-speed session request without changing the ADX file.
- The ADX's 360-baud initialization encoding produces timed 25 ms low/high pulses, with KKL adapter setup and no baud change during the pulse sequence.
- Added a reply-to-request pause at 10,400 baud and allowed in-flight replies to finish before disconnecting. Disconnect uses the active speed unless the ADX specifies another.
- CSV timestamps use a high-resolution clock starting after connection, without the extra wait after each logging cycle.
- Missed reads are counted, with up to two retries for the recognized read-only SIMK43 request. Repeated failures stop capture; other commands are not retransmitted.

### Added

- Separate, opt-in bench diagnostic tool with port selection, serial traces, ADX file identification, and CSV checks, restricted to reviewed 10,400-baud logging commands.

## [0.19.3]

### Changed

- Logger startup reopens the last successfully loaded CSV. Fresh installations start empty; missing or unreadable files show a notice.
- CSV import uses the native file picker and remembers the path only after successful parsing. Cancelled or invalid imports preserve the previous selection; explicit file opens take priority over restoration.
- Removed the demonstration workspace, sample-log controls, automatic sample loading, and bundled sample CSV. Synthetic data remains in development tests and preview tools.
- Log operating regions use a purple outline with a subtle translucent fill, with separate color settings for Light and Dark themes.

## [0.19.2]

### Changed

- Simplified log operating-region highlights to one cyan outline around the region, removing fills, layered borders, and corner markers.
- Added an independent Log operating region color in each theme's palette, separate from selected 3D-point colors.

## [0.19.1]

### Changed

- Made log operating-region highlights more distinct with tinted fills, contrasting borders, and corner markers.
- Channel linking shows axis ranges and breakpoint counts, with specific guidance for missing links, missing sample values, and invalid breakpoints.
- Clarified that DA association indices do not resolve to log channels; the map toolbar's crosshair links axes for tracing.

## [0.19.0]

### Added

- Separate resizable log viewer alongside Map Editor, retaining the same log, graph settings, and capture session when detached or docked. Closing it docks the viewer without stopping capture.
- Log position slider and click-to-pin cursor for keeping a sample selected while editing maps.
- Read-only map operating-region highlights from the selected log sample or live capture.
- Persistent per-map X/Y channel links, compatible-unit matching, and multiplier/offset conversion.
- Region highlighting for adjacent breakpoints, 1D maps, descending axes, and endpoint values. Missing or ambiguous channels and invalid axes remain unhighlighted.
- K-line CSV viewing and live map tracing, with ADX channel units retained for matching.

## [0.18.0]

### Changed

- Replaced the bundled `GKFlasher.exe` with a source folder containing `gkflasher.py`, supporting modules, configuration, ECU definitions, and recovery assets.
- Selected GKFlasher sources run in a separate process using the included private Python runtime; a system Python installation is not required.
- Settings selects the bundled or another compatible GKFlasher source folder. An app-owned adapter relays progress, prompts, and results without requiring changes to the selected source.
- Removed the compiled GKFlasher build target and added upgrade cleanup for obsolete executables/runtime files, preserving user configuration and files.

## [0.17.3]

### Changed

- Existing output files can be overwritten after confirmation for ECU/BSL reads, checksum correction, BIN/SIE conversion, K-line CSV recording, and legacy KWP capture.
- File tools can replace their input after confirmation, with staged conversion/checksum writes and preservation of existing files when cancelled.

### Fixed

- Explicit 10,400-baud K-line selection follows GKFlasher's default session path instead of requesting a redundant speed change.
- This selection sends `speed: -1` and requests session `10 85` instead of `10 85 01`; higher speeds retain their catalog negotiation indices.
- Baud routing follows the selected CLI catalog, including compatible external releases with different speed indices. Offline checks passed; physical ECU confirmation of the reported failure remained pending.

## [0.17.2]

### Added

- Draggable divider between flashing controls and output, with its position remembered between sessions.
- **Expand log** for a separate resizable, maximizable output window. Closing it preserves the operation and embedded log.
- Changelog included in installed, portable, and source releases, with a required current-version entry before building.

### Changed

- Enlarged the flashing output area and removed its fixed 80-pixel height limit.
- Default layout leaves room for flashing controls at 1366 x 768 with 100% scaling, with more log space available through the divider.

## [0.17.1]

### Added

- GKFlasher CLI folder selection in Settings, with compatibility validation and a remembered selection.
- **Use included copy** to restore the CLI supplied with GK Tuner.
- A self-contained `GKFlasher` folder containing the CLI executable, runtime files, configuration, and recovery resources, so another compatible CLI release can be selected independently.

### Changed

- Folder selection replaces the previous executable picker. The selected CLI supplies the ECU and speed catalogs.
- Migrated earlier executable-path settings to folders and the previous bundled path to the new bundled location.
- Missing custom CLI folders are reported instead of silently switching to the included version.
- Changing the CLI is blocked during an operation or adapter discovery.

## [0.17.0]

### Added

- Native PCAN, SLCAN, and Vector interface choices alongside GS-USB in flashing and CAN logging.
- Driver-specific channel, CAN bitrate, and SLCAN serial baud settings.
- Cancellation for reads, monitors, and writes. Cancelling a write requires a warning confirmation because interruption can leave the ECU requiring recovery.
- Recovery write confirmation showing checksum validity, mismatches, or unavailable validation, with an explicit option to proceed regardless.

### Fixed

- Ctrl+C now copies selected flashing-console text instead of being intercepted by map/browser clipboard commands.
- ADX commands without their own baud setting return to the profile baud after fast initialization. The supplied ADX had otherwise continued at 360 baud and timed out.
- K-line timeout messages identify the command, baud, and received byte count.
- Flashing layout fits the tested 1366 x 768 laptop workspace at 100% scaling, with Recovery and Advanced split into sub-tabs.
- Driver cleanup and cancellation no longer depend on a monitor-only stop button.

## [0.16.0]

### Changed

- Main Save icon and Ctrl+S save the current BIN. Save BIN as is separate, using Ctrl+Shift+S.
- Save As makes the chosen file the current BIN for subsequent saves.
- BIN saves resolve pending editor drafts and use atomic file replacement; a failed save preserves the previous file and active path.

### Added and fixed

- Help > About displays the application logo and current version.
- Property and other large dialogs fit the available screen, with scrollable content and fixed action buttons.
- Main-window sizing respects the available desktop area on laptop screens.

## [0.15.1]

### Fixed

- Light-theme editor title-bar controls remain visible on the active blue title bar; inactive, hover, and Dark states also use contrasting glyphs.
- Button hover descriptions include assigned keyboard shortcuts and update when shortcuts change, without duplicate hints.

## [0.15.0]

### Changed

- Revised the Dark theme with charcoal surfaces, readable controls/icons, and working/comparison heatmaps with contrasting text. Custom palettes remain preserved.
- Stored configuration in `%APPDATA%/GK Tuner`, temporary/cache data in `%LOCALAPPDATA%/GK Tuner`, and configurable default user folders under the user's home directory.
- Moved Help to the right of the menu bar, placed Edit after File, and added Exit with Alt+F4.
- Added Ctrl+Shift+K for BIN checksum correction.

### Added

- Recent ADX files, restoration of the last ADX and selected channels, and ADX header creation/editing/saving while preserving unrelated XML.
- Editable and refreshable serial-port selection, supported-channel Select all/Clear, and Shift/Space channel selection.
- Automatic adapter discovery in the background and a deadline for stalled driver cleanup.

### Fixed

- Removed the phantom COM3 default.
- Improved four-decimal cell editing, property descriptions, editor resize borders, dark Help links, and active logger button readability.
- Preserved configuration, captures, and external BIN/XDF files through the tested uninstall workflow.

## [0.14.0]

### Changed

- Flashing, diagnostics, file tools, checksums, recovery, progress, and interactive prompts use the separate process.
- Removed installed GKFlasher Python sources and the embedded source ZIP; build sources and notices are distributed separately.

### Added and fixed

- Structured CLI requests/results, prompt identifiers, cancellation handling, and checks against malformed or failed responses.
- Original BIN/SIE conversion and checksum handling over the CLI, with source preservation and checksum write-range validation.
- Installed builds require an executable and cannot silently fall back to a development Python backend.
- Installer upgrade cleanup removes the old bundled source folder.

## [0.13.0]

### Added

- Windows x64 installer, portable ZIP, source ZIP, release hashes, application metadata, shortcuts, and uninstaller.
- Bundled Python/Qt, CAN logger, GKFlasher, and required resources for testing on other PCs without a separate Python installation.
- Separation of installed resources from writable application data, release source/resource allowlists, and third-party notices.

### Changed

- Moved the OpenGK logo to the left of the GK Tuner name.
- Added frozen-application smoke checks for startup, demo editing/Undo, checksum calculation, recovery resources, embedded logger graphs, and palette integration.

## [0.12.0]

### Added

- Editable per-theme palettes for interface elements, working heatmaps, and comparison heatmaps, with persistence and theme reset.
- Palette propagation to tables, 3D graphs, and the embedded CCP dashboard, with readable table text selected for the cell color.
- Map Editor checksum action using GKFlasher's original calculation on a temporary copy of the loaded BIN.
- Save/Cancel handling before checksum correction, old/new checksum preview, and an undoable correction to the working BIN.

### Changed and fixed

- Bounded, scale-aware widths for Flashing and Settings instead of stretching controls across large screens.
- Unsupported checksum layouts and already-correct files are reported without unintended edits.
- Invalid palette settings recover to defaults.

## [0.11.0] / [0.10.0]

These development versions covered logger integration and the flashing redesign.
The retained notes establish the changes below but do not reliably separate them
between 0.10.0 and 0.11.0.

### Added and changed

- Embedded the existing CCP logger dashboard with CSV logging/live monitoring, Start/Stop, connection settings, searchable signals, DAQ information, live values, configurable traces, and CSV import/export.
- Integrated the existing logger session and decoders through a browser bridge, with shared adapter ownership between logging and flashing.
- Restored the blue time scrollbar and circular handle, repaired graph settings clicks and cursor/data-point alignment, and applied program scaling after page load.
- Fixed the stray control window encountered when switching between K-line and CCP.
- Reorganized flashing around K-Line as the default protocol, adapter and ECU selection, session speed, and Read/Write, File tools, Diagnostics, Immobilizer, Recovery, and Advanced sections.
- Exposed GKFlasher checksum/conversion, VIN/DTC/immobilizer tools, RSW and BSL recovery, custom-address reads, MTOS, and the legacy KWP monitor through the integrated UI.
- Made navigation close after choosing a page, push the workspace aside while open, and use the OpenGK logo/application icon with a revised wordmark.
- Simplified comparison menus into hover submenus for each BIN slot, removed the duplicate top-level Compare menu, and removed unnecessary explanatory text.

## [0.9.0]

### Added

- Copy/paste of multiple XDF items, preserving metadata/categories and remapping linked scales when copying across definitions.
- Type-first new-item creation followed by the relevant Properties dialog.
- Linked-scale selection with name filtering and category browsing.
- Editable nonnumeric text output in a dedicated fixed-length text editor, with padding, Undo, and comparison support.

### Changed and fixed

- Address fields accept both `0xXX` and bare hexadecimal `XX`.
- Patch mismatch lists show affected entry names/start addresses instead of expanding individual differing bytes.
- XDF Header Apply saves the header; removed the separate Save XDF header action and Restore XDF item order actions.
- Navigation stays open or closed until its button is toggled, retaining animation instead of relying on hover activation.

## [0.8.0]

### Added

- Raw hexadecimal table display/editing without conversion, including zero-padded storage values and paste.
- Plus/minus and numpad adjustment of the selected cells by one stored count, with bounds checking and one Undo operation.
- Force-apply for conflicting patch data after an explicit warning.

### Changed and fixed

- Saving a table accepts its edits and closes that editor.
- Fixed map-to-patch lookup for mixed-case hexadecimal XDF IDs, including the reported `0x2CB2` and `0x53C5` cases.
- Patch displays emphasize status and mismatches, with a larger, clearer heading.
- Raw editing preserves byte order and storage patterns; converted batch/comparison controls are disabled in raw mode.

## [0.7.0]

### Added

- Independent editor drafts: table Save accepts edits into the working BIN; BIN Save writes accepted changes to disk.
- Save/Discard/Cancel prompts on closing unsaved editors, draft conflict checks, changed-item text colors, and active-editor highlighting in the item list.
- Restoration of the last BIN/XDF, open editors, active item, window positions, arrangement, browser width, and selected page.
- XDF item creation/removal, header editing, and direct XDF/header save with metadata preservation.
- Editable overwrite patches with manual entries, optional expected base bytes, applied/base/conflicting state detection, and undoable apply/remove.
- Isolated map-to-patch generation, retaining original base bytes and preserving stride gaps.

### Changed

- Restored the X/Y axis icons to their previous size.
- Removed Focus workspace.

## [0.6.0]

### Added

- A separate themed 3D graph window with filled heatmap, mesh, and wireframe modes.
- Axis breakpoint/unit labels, synchronized table/graph selection, and selected-point markers.
- Vertical dragging to raise/lower selected points, preview, one-step commit/Undo, Esc cancellation, rotation, zoom, and view reset.

### Fixed

- Typing with an area selected updates every selected cell as one atomic operation.
- Reduced lettering inside BIN/XDF icons without shrinking X/Y controls.
- Comparison graphs remain read-only; invalid drag values are rejected and graph windows close with their table editors.

## [0.5.0]

### Added

- Separate File and XDF menus, distinct BIN/XDF load/save icons, recent files, and curved-arrow Undo/Redo controls.
- Six global comparison BIN slots with selection, replacement, reload, and unloading.
- XDF/category ordering and persistent manual browser reordering.

### Fixed

- Items open on double-click; single-click selects and right-click opens the context menu.
- Workspace backgrounds remain stable when opening items and follow the selected theme.
- Window fitting is reapplied after scaling changes settle.

## [0.4.0] / [0.3.0]

The earlier validation notes combine these workspace revisions. The compact,
type-specific multi-window workflow was explicitly verified by 0.4.0; the exact
division of changes between 0.3.0 and 0.4.0 was not retained.

### Added and changed

- Multiple maps visible simultaneously in movable/resizable windows, with tiling, side-by-side, cascade, and automatic arrangement.
- Persistent interface scaling, clearer heatmap colors, and a visibly different comparison palette/state.
- Distinct icons for constants, tables, functions, patches, and flags/switches.
- Content-sized editors and easier-to-grab resize borders.
- Compact constant editors and dedicated inspectors for other item types.
- Icon-based toolbars, an animated navigation drawer, and reduced workspace chrome.
- Selection operations moved above the table; removed embedded table/trace/3D tabs, with 3D entered through its toolbar action.
- Double-click axis editing that updates the underlying BIN, including linked/internal axis storage and Undo.

## [0.2.0]

### Added and changed

- Renamed Calibration to Map Editor and organized the browser with category/folder icons and initially collapsed categories.
- Multiple open tables with independent selection and graph state.
- Per-table Save, Close, 3D, Compare, comparison mode, X/Y axis editing, and Properties controls.
- Absolute, Difference, and Percentage comparison modes, including undefined-percentage handling.
- General, Rows, Columns, Conversion, and DA association properties with transactional editing and separate XDF saving.
- Support for scoped equations, row/column-major and reversed/padded storage, and shared linked/internal axes.

## [0.1.0]

Initial development preview, reconstructed from the baseline feature and validation
records; a separate 0.1.0 installer/archive is not retained.

### Added

- Native Windows tuning application with XDF/BIN import, numeric table decoding/editing, conversions, heatmaps, selection operations, clipboard editing, and Undo/Redo.
- Initial comparison and graph views, demonstration data, and definition inspection.
- Integration with the existing CCP CAN logger and GKFlasher operations.
- Experimental ADX fixed-frame serial acquisition with command-plan review, numeric channel compatibility checks, CSV capture, timeouts, cancellation, and packet validation.
- Live tuning reserved for future development; full TunerPro compatibility remained a target rather than a completed feature.
