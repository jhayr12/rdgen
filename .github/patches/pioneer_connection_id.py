"""Pioneer: ipakita ang sariling device ID sa Connection page (Android).

Idinadagdag ang isang maliit na bar sa itaas ng "Remote ID" input:
    [person] Your ID  123 456 789            [copy]

Tap = copy. May lock button sa dulo na nagbubukas ng "Set permanent password"
dialog para hindi na kailangan ng Accept sa tuwing kokonekta.

Idempotent: kapag na-patch na, wala nang gagawin.
"""

import os
import re
import sys

PAGE = os.path.join('flutter', 'lib', 'mobile', 'pages', 'connection_page.dart')
MARK = '_PioneerMyIdBar'
SERVICES_IMPORT = "import 'package:flutter/services.dart';"
DESKTOP_IMPORT = "import 'package:flutter_hbb/desktop/pages/desktop_home_page.dart';"

WIDGET = '''
/// Pioneer: sariling device ID sa Connection page.
class _PioneerMyIdBar extends StatefulWidget {
  const _PioneerMyIdBar();

  @override
  State<_PioneerMyIdBar> createState() => _PioneerMyIdBarState();
}

class _PioneerMyIdBarState extends State<_PioneerMyIdBar> {
  String _id = '';

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final id = await bind.mainGetMyId();
      if (mounted) setState(() => _id = id);
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 46,
      child: InkWell(
        borderRadius: BorderRadius.circular(13),
        onTap: _id.isEmpty
            ? null
            : () {
                Clipboard.setData(ClipboardData(text: _id));
                showToast(translate('Copied'));
              },
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 8),
          child: Row(
            children: [
              const Icon(Icons.perm_identity, size: 18, color: MyTheme.darkGray),
              const SizedBox(width: 8),
              Text(
                translate('Your ID'),
                style: const TextStyle(fontSize: 14, color: MyTheme.darkGray),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  _id.isEmpty ? '...' : _id,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    fontFamily: 'WorkSans',
                  ),
                ),
              ),
              IconButton(
                visualDensity: VisualDensity.compact,
                tooltip: translate('Set permanent password'),
                icon: const Icon(Icons.lock_outline, size: 18, color: MyTheme.darkGray),
                onPressed: () => setPasswordDialog(),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
'''


def patch(path: str) -> int:
    with open(path, encoding='utf-8') as f:
        src = f.read()

    if MARK in src:
        print(f'{path}: naka-patch na, skip')
        return 0

    anchor = re.search(r'(?m)^([ \t]*)_buildRemoteIDTextField\(\),\s*$', src)
    if not anchor:
        print(f'{path}: HINDI makita ang anchor "_buildRemoteIDTextField(),"')
        return 1

    indent = anchor.group(1)
    src = src[:anchor.start()] + f'{indent}const _PioneerMyIdBar(),\n' + src[anchor.start():]

    if SERVICES_IMPORT not in src:
        first = re.search(r'(?m)^import .*$', src)
        src = src[:first.start()] + SERVICES_IMPORT + '\n' + src[first.start():]

    if SERVICES_IMPORT and DESKTOP_IMPORT not in src:
        first = re.search(r'(?m)^import .*$', src)
        src = src[:first.start()] + DESKTOP_IMPORT + '\n' + src[first.start():]

    src = src.rstrip('\n') + '\n' + WIDGET

    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)
    print(f'{path}: na-patch')
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    sys.exit(patch(os.path.join(root, PAGE)))
