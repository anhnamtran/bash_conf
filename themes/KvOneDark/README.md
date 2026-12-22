# KvOneDark

One Dark theme for every Qt app (Qt5 widgets, Qt6 widgets, Qt Quick/QML),
built from Kvantum's KvArcDark.

| File | Used by | Hooked up via |
|---|---|---|
| `kvantum/` | Kvantum (Qt5 + Qt6 widget style) | `~/.config/Kvantum/KvOneDark` → `../../themes/KvOneDark/kvantum` (tracked symlink), `~/.config/Kvantum/kvantum.kvconfig` selects it |
| `qtct-OneDark.conf` | qt5ct / qt6ct palette (22nd entry = Accent role) | `color_scheme_path` in `qt5ct.conf` / `qt6ct.conf` |
| `KvOneDark.colors` | KDE color scheme for `org.kde.desktop` QML style and KDE apps | copied into `~/.config/kdeglobals` (see below) |
| `make_kvonedark.py` | regenerates `kvantum/` from `/usr/share/Kvantum/KvArcDark` | `python make_kvonedark.py` |

## Required settings elsewhere

- `qt5ct.conf` / `qt6ct.conf`: `style=kvantum`, no qss stylesheets.
  qt6ct `custom_palette=true` (QML apps paint panels from the plain Qt palette);
  qt5ct `custom_palette=false`.
- `dotfiles/xprofile`: `export QT_QUICK_CONTROLS_STYLE=org.kde.desktop`
  (`QT_QPA_PLATFORMTHEME=qt5ct:qt6ct` is in `/etc/environment`).
- Packages: `kvantum kvantum-qt5 qqc2-desktop-style qt5ct qt6ct`.
- `~/.config/kdeglobals` is written by KDE apps, so it is not tracked. Recreate it with:

  ```sh
  { cat ~/themes/KvOneDark/KvOneDark.colors
    printf '\n[Icons]\nTheme=OneDark\n'; } |
    sed '/^\[KDE\]/a widgetStyle=kvantum' > ~/.config/kdeglobals
  ```

  `widgetStyle=kvantum` matters: QML apps without QApplication (e.g. lsfg-vk-ui)
  otherwise fall back to Fusion; `[Icons] Theme` is what Kirigami uses for icons.

## Colors

Window `#282c34`, inputs `#21252b`, buttons `#31353f`, text `#abb2bf`.
Selection `#264569` with light text (readable even for apps that keep
`#abb2bf` on it, like lsfg-vk-ui's profile list), accent `#61afef` with dark text.

## Known limits

Kvantum hardcodes Qt Quick spin boxes to stacked +/− buttons and a 3px text margin.
