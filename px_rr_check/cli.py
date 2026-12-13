import os
import sys


def tokens(line):
    result = []
    token = ''
    quoted = False
    escaped = False
    for char in line:
        if escaped:
            token += char
            escaped = False
        elif char == '\\':
            token += char
            escaped = True
        elif char == '"':
            token += char
            quoted = not quoted
        elif char in ' \t' and not quoted:
            if token:
                result.append(token)
                token = ''
        else:
            token += char
    if token:
        result.append(token)
    return result


def name_value(token):
    labels = []
    label = []
    quoted = False
    i = 0
    while i < len(token):
        char = token[i]
        if char == '"':
            quoted = not quoted
        elif char == '\\':
            i += 1
            if i >= len(token):
                return None
            char = token[i]
            if '0' <= char <= '9':
                digits = token[i:i + 3]
                if len(digits) != 3 or any(not ('0' <= c <= '9') for c in digits):
                    return None
                value = int(digits)
                if value > 255:
                    return None
                label.append(value)
                i += 2
            else:
                if ord(char) > 127:
                    return None
                label.append(ord(char))
        elif char == '.' and not quoted:
            if not label or len(label) > 63:
                return None
            labels.append(label)
            label = []
        else:
            if ord(char) > 127:
                return None
            label.append(ord(char))
        i += 1
    if quoted or label or not labels or token[-1] != '.' or 1 + sum(len(part) + 1 for part in labels) > 255:
        return None
    if any(32 in part for part in labels):
        return None
    rendered = []
    for part in labels:
        rendered.append(''.join(chr(c) if (48 <= c <= 57 or 65 <= c <= 90 or 97 <= c <= 122 or c in (45, 95)) else '\\%03d' % c for c in part))
    return '.'.join(rendered) + '.'


def check(data):
    if len(data) > 2048:
        return 'error too-large\n', 1
    try:
        line = data.decode('utf-8')
    except UnicodeDecodeError:
        return 'error bad-encoding\n', 1
    if '\x00' in line:
        return 'error bad-encoding\n', 1
    if '\r' in line or line.count('\n') > 1 or ('\n' in line and not line.endswith('\n')):
        return 'error extra-line\n', 1
    if line.endswith('\n'):
        line = line[:-1]
    if any(c in line for c in '();'):
        return 'error bad-shape\n', 1
    parts = tokens(line)
    if parts and all('a' <= c <= 'z' or 'A' <= c <= 'Z' or '0' <= c <= '9' for c in parts[0]) and any('a' <= c <= 'z' or 'A' <= c <= 'Z' for c in parts[0]):
        if parts[0].lower() != 'px':
            return 'error bad-type\n', 1
        parts = parts[1:]
    if len(parts) != 3:
        return 'error bad-shape\n', 1
    pref = parts[0]
    if not pref or len(pref) > 5 or any(not ('0' <= c <= '9') for c in pref) or int(pref) > 65535:
        return 'error bad-preference\n', 1
    first = name_value(parts[1])
    if first is None:
        return 'error bad-name\n', 1
    second = name_value(parts[2])
    if second is None:
        return 'error bad-name\n', 1
    return 'preference: %d\nmap822: %s\nmapx400: %s\n' % (int(pref), first, second), 0


def main(argv=None, opener=None, reader=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) == 1 and argv[0] in ('--help', '-h'):
        sys.stdout.write('usage: px-rr-check <file>\n')
        return 0
    if len(argv) != 1 or not argv[0] or argv[0].startswith('-') or any(c in argv[0] for c in '\n\r\x00'):
        sys.stderr.write('px-rr-check: usage error\n')
        return 2
    if opener is None:
        opener = os.open
    if reader is None:
        reader = os.read
    fd = None
    try:
        fd = opener(argv[0], os.O_RDONLY)
        data = reader(fd, 2049)
    except OSError:
        sys.stderr.write('px-rr-check: unreadable\n')
        return 2
    finally:
        if fd is not None and opener is os.open:
            os.close(fd)
    output, status = check(data)
    sys.stdout.write(output)
    return status


if __name__ == '__main__':
    raise SystemExit(main())
