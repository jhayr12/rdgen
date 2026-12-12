"""Pioneer: buksan agad sa full screen ang remote session sa Windows.

Dalawang entry point ang tinatamaan:

  * flutter/lib/main.dart
        Bagong window per connection (default). Pagkatapos i-restore at
        ipakita ang window, pumasok agad sa full screen.

  * flutter/lib/desktop/pages/remote_tab_page.dart
        Bagong tab sa existing remote window. Doon ay sadyang lumalabas
        muna sa full screen para ma-restore ang frame, kaya ibinalik natin
        pagkatapos.

Idempotent: kapag na-patch na, wala nang gagawin.

    python pioneer_fullscreen.py <rustdesk-root>
"""

import os
import sys

MAIN = os.path.join('flutter', 'lib', 'main.dart')
TAB = os.path.join('flutter', 'lib', 'desktop', 'pages', 'remote_tab_page.dart')

MAIN_ANCHOR = "  WindowController.fromWindowId(kWindowId!).show();"
MAIN_INSERT = """
  // Pioneer: bagong remote session window -> full screen agad.
  if (appType == kAppTypeDesktopRemote && Platform.isWindows) {
    pioneerEnterFullscreenOnConnect();
  }"""

MAIN_HELPER = """
// Pioneer: auto full screen para sa remote session sa Windows.
void pioneerEnterFullscreenOnConnect() {
  Future.delayed(const Duration(milliseconds: 400), () {
    if (!stateGlobal.fullscreen.isTrue) {
      stateGlobal.setFullscreen(true);
    }
  });
}
"""

TAB_ANCHOR = """        Future.delayed(Duration(milliseconds: isWindows ? 100 : 0), () async {
          await windowOnTop(windowId());"""
TAB_INSERT = """
          // Pioneer: full screen agad pagkatapos ma-restore ang frame.
          if (isWindows && !stateGlobal.fullscreen.isTrue) {
            stateGlobal.setFullscreen(true);
          }"""


def patch_main(path: str) -> int:
    with open(path, encoding='utf-8') as f:
        src = f.read()
    if 'pioneerEnterFullscreenOnConnect' in src:
        print(f'{path}: naka-patch na, skip')
        return 0
    if src.count(MAIN_ANCHOR) != 1:
        print(f'{path}: HINDI unique ang anchor ({src.count(MAIN_ANCHOR)})')
        return 1
    src = src.replace(MAIN_ANCHOR, MAIN_ANCHOR + MAIN_INSERT, 1)
    src = src.rstrip('\n') + '\n' + MAIN_HELPER
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)
    print(f'{path}: na-patch')
    return 0


def patch_tab(path: str) -> int:
    with open(path, encoding='utf-8') as f:
        src = f.read()
    if 'Pioneer: full screen agad' in src:
        print(f'{path}: naka-patch na, skip')
        return 0
    if src.count(TAB_ANCHOR) != 1:
        print(f'{path}: HINDI unique ang anchor ({src.count(TAB_ANCHOR)})')
        return 1
    src = src.replace(TAB_ANCHOR, TAB_ANCHOR + TAB_INSERT, 1)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)
    print(f'{path}: na-patch')
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    rc = patch_main(os.path.join(root, MAIN))
    rc |= patch_tab(os.path.join(root, TAB))
    sys.exit(rc)
