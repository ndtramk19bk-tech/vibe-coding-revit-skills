# -*- coding: utf-8 -*-
"""Kiểm tra tĩnh giao diện tool (chạy bằng Python 3 trên máy bất kỳ, không cần Revit):

    python kiem_tra.py <script.py> [<script.py> ...]

- XAML trong chuỗi (bắt đầu bằng <Window hoặc <UserControl) mở rộng marker <!--UI_STYLES-->
  rồi parse được (XML hợp lệ).
- x:Name không trùng; mọi {StaticResource X} đều có định nghĩa.
- Tên dùng trong find('...') / FindName('...') có trong XAML.
- Cảnh báo: f-string (IronPython 2.7 không có), json.dumps thiếu ensure_ascii=False,
  chuỗi có dấu không có tiền tố u'', label có đơn vị kiểu 'Spacing (mm)'.
Đây là kiểm tra tĩnh: vẫn phải mở thử cửa sổ trong Revit.
"""
import ast
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
STYLES = os.path.join(HERE, '..', 'lib', 'ui_kit', 'styles.py')
MARKER = '<!--UI_STYLES-->'
XAML_NS = 'http://schemas.microsoft.com/winfx/2006/xaml'


def _style_resources():
    tree = ast.parse(io.open(STYLES, encoding='utf-8').read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'RESOURCES':
            return node.value.value
    raise SystemExit('Không đọc được RESOURCES trong ' + STYLES)


def _strings(tree):
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            yield node


def check(path, resources):
    errors, warnings = [], []
    source = io.open(path, encoding='utf-8').read()
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return ['Lỗi cú pháp: %s' % error], warnings
    names = set()
    for node in _strings(tree):
        text = node.value.lstrip()
        if not (text.startswith('<Window') or text.startswith('<UserControl')):
            continue
        xaml = node.value.replace(MARKER, resources) if MARKER in node.value else node.value
        try:
            root = ET.fromstring(xaml)
        except ET.ParseError as error:
            errors.append('XAML dòng %d: không parse được: %s' % (node.lineno, error))
            continue
        seen = []
        keys = set()
        for element in root.iter():
            name = element.get('{%s}Name' % XAML_NS) or element.get('Name')
            if name:
                seen.append(name)
            key = element.get('{%s}Key' % XAML_NS)
            if key:
                keys.add(key)
        for name in set(seen):
            if seen.count(name) > 1 and not _in_template(xaml, name):
                errors.append('XAML dòng %d: x:Name trùng: %s' % (node.lineno, name))
        names.update(seen)
        for key in set(re.findall(r'\{(?:StaticResource|DynamicResource)\s+([\w.]+)\}', xaml)):
            if key not in keys:
                errors.append('XAML dòng %d: {StaticResource %s} chưa định nghĩa' % (node.lineno, key))
        for label in re.findall(r'Text="([^"]*\((?:mm|m|cm|ft|deg|°)\))"', node.value):
            warnings.append('XAML dòng %d: label có đơn vị "%s": bỏ đơn vị, nói đơn vị trong câu báo lỗi / hướng dẫn'
                            % (node.lineno, label))
    if names:
        for match in re.finditer(r"""(?:find|FindName)\(\s*['"]([\w]+)['"]""", source):
            if match.group(1) not in names:
                line = source.count('\n', 0, match.start()) + 1
                errors.append('dòng %d: find(%r) không có trong XAML' % (line, match.group(1)))
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            docstrings.update(range(node.lineno, node.end_lineno + 1))
    for index, line in enumerate(source.splitlines(), 1):
        if index in docstrings:
            continue
        stripped = line.split('#', 1)[0]
        if re.search(r"""(?<![\w])[fF][rR]?['"]""", stripped) and re.search(r"""(?<![\w])[fF][rR]?(['"]).*\{""", stripped):
            errors.append('dòng %d: f-string (IronPython 2.7 không hỗ trợ): dùng .format()' % index)
        if 'json.dumps(' in stripped and 'ensure_ascii=False' not in stripped:
            warnings.append('dòng %d: json.dumps thiếu ensure_ascii=False (tên có dấu / ± sẽ lỗi trong IronPython)' % index)
        for match in re.finditer(r"""(?<![\w])(['"])([^'"\n]*[^\x00-\x7f][^'"\n]*)\1""", stripped):
            prefix = stripped[max(0, match.start() - 1):match.start()]
            if prefix not in ('u', 'U'):
                warnings.append('dòng %d: chuỗi có dấu thiếu u\'\': %s' % (index, match.group(0)[:40]))
    return errors, warnings


def _in_template(xaml, name):
    """Tên trong ControlTemplate (ví dụ 'bd') được phép lặp lại giữa các style."""
    return re.search(r'<ControlTemplate\b(?:(?!</ControlTemplate>).)*x:Name="%s"' % re.escape(name), xaml, re.S) is not None


def main(paths):
    # Cửa sổ lệnh Windows mặc định không in được tiếng Việt: chuyển đầu ra sang UTF-8.
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if not paths:
        print(__doc__)
        return 2
    resources = _style_resources()
    failed = 0
    for path in paths:
        errors, warnings = check(path, resources)
        for message in errors:
            print('LỖI  %s: %s' % (path, message))
        for message in warnings:
            print('CẢNH BÁO  %s: %s' % (path, message))
        failed += len(errors)
    print('%d file, %d lỗi. %s' % (len(paths), failed, 'ĐẠT' if not failed else 'CHƯA ĐẠT'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
