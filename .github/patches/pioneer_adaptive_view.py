"""Pioneer: buong remote screen ang makita sa normal (hindi full screen) window.

Ang custom client ay may ``view-style: adaptive`` sa ``override-settings``, kaya
nasa ``OVERWRITE_DISPLAY_SETTINGS`` ito. Iyon ang pinakamalakas na source: hindi
ito nadadaig ng naka-save na ``view_style`` sa ``config/peers/<id>.toml`` ng mga
dating install, at hindi rin nadadaig ng user default.

Idempotent: kapag na-patch na, wala nang gagawin.

    python pioneer_adaptive_view.py <rustdesk-root>
"""

import os
import sys

CLIENT = os.path.join('src', 'client.rs')

ANCHOR = """        let config = self.load_config();
        self.remember = !config.password.is_empty();
        self.config = config;
"""

INSERT = """        // Pioneer: fit the whole remote screen in a normal window.
        if let Ok(settings) = config::OVERWRITE_DISPLAY_SETTINGS.read() {
            if let Some(view_style) = settings.get(config::keys::OPTION_VIEW_STYLE) {
                if !view_style.is_empty() {
                    self.config.view_style = view_style.clone();
                }
            }
        }
"""


def main(path: str) -> int:
    with open(path, encoding='utf-8') as f:
        src = f.read()
    if 'Pioneer: fit the whole remote screen' in src:
        print(f'{path}: naka-patch na, skip')
        return 0
    if src.count(ANCHOR) != 1:
        print(f'{path}: HINDI unique ang anchor ({src.count(ANCHOR)})')
        return 1
    src = src.replace(ANCHOR, ANCHOR + INSERT, 1)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)
    print(f'{path}: na-patch')
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    sys.exit(main(os.path.join(root, CLIENT)))
