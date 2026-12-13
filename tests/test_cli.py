import json
import os
import subprocess
import sys
import unittest

import px_rr_check
from px_rr_check import cli


class Output:
    def __init__(self):
        self.value = ''

    def write(self, value):
        self.value += value


class Cases(unittest.TestCase):
    def test_file_cases(self):
        with open('tests/cases.json', encoding='utf-8') as source:
            cases = json.load(source)
        for case in cases:
            with self.subTest(name=case['name']):
                result = subprocess.run([sys.executable, '-B', '-m', 'px_rr_check', 'samples/cases/' + case['name'] + '.txt'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (case['exit'], case['stdout'].encode(), case['stderr'].encode()))

    def invoke(self, args, data=b''):
        stdout, stderr = Output(), Output()
        oldout, olderr = sys.stdout, sys.stderr
        try:
            sys.stdout, sys.stderr = stdout, stderr
            status = cli.main(args, opener=lambda path, flags: 1, reader=lambda fd, size: data[:size])
        finally:
            sys.stdout, sys.stderr = oldout, olderr
        return status, stdout.value, stderr.value

    def test_in_memory_cases(self):
        valid = b'PX 10 rfc822.sample.test. x400.sample.test.'
        cases = {
            'too-large': (b'A' * 2049, 'too-large'),
            'exact-cap': (b'A' * 2048, 'bad-type'),
            'too-large-nul': (b'A' * 2048 + b'\x00', 'too-large'),
            'nul-byte': (valid + b'\x00\n', 'bad-encoding'),
            'bad-utf8': (b'\xff\n', 'bad-encoding'),
            'bad-utf8-with-cr': (b'\xff\r', 'bad-encoding'),
            'cr-and-paren': (b'(\r', 'extra-line'),
            'vt-glued': (b'PX 10\x0brfc822.sample.test. x400.sample.test.\n', 'bad-shape'),
            'vt-between-names': (b'PX 10 rfc822.sample.test.\x0bx400.sample.test.\n', 'bad-shape'),
            'ff-glued': (b'PX 10\x0crfc822.sample.test. x400.sample.test.\n', 'bad-shape'),
            'u2028-glued': ('PX 10\u2028rfc822.sample.test. x400.sample.test.\n'.encode(), 'bad-shape'),
            'vt-after-type': (b'PX\x0b10 rfc822.sample.test. x400.sample.test.\n', 'bad-preference'),
            'ff-after-type': (b'PX\x0c10 rfc822.sample.test. x400.sample.test.\n', 'bad-preference'),
            'crlf': (valid + b'\r\n', 'extra-line'),
            'lone-cr': (b'\r', 'extra-line'),
            'mid-cr': (b'PX 10\r rfc822.sample.test. x400.sample.test.\n', 'extra-line'),
        }
        for name, (data, error) in cases.items():
            with self.subTest(name=name):
                self.assertEqual(self.invoke(['file'], data), (1, 'error ' + error + '\n', ''))
        self.assertEqual(self.invoke(['file'], b'PX 10 "a\tb".sample.test. x400.sample.test.\n'), (0, 'preference: 10\nmap822: a\\009b.sample.test.\nmapx400: x400.sample.test.\n', ''))

    def test_usage_and_help(self):
        for args in ([], ['a', 'b'], ['--help', 'a'], ['--nope'], ['-x'], [''], ['-'], ['a\nb'], ['a\rb'], ['a\x00b']):
            with self.subTest(args=args):
                self.assertEqual(self.invoke(args), (2, '', 'px-rr-check: usage error\n'))
        for width in ('40', '80'):
            for arg in ('--help', '-h'):
                result = subprocess.run([sys.executable, '-B', '-m', 'px_rr_check', arg], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={'COLUMNS': width})
                self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b'usage: px-rr-check <file>\n', b''))

    def test_unreadable(self):
        for path in ('missing-file-that-does-not-exist', '.'):
            with self.subTest(path=path):
                result = subprocess.run([sys.executable, '-B', '-m', 'px_rr_check', path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (2, b'', b'px-rr-check: unreadable\n'))

    def test_modules(self):
        for module in ('px_rr_check', 'px_rr_check.cli'):
            for path, code, output in (('samples/clean.txt', 0, b'preference: 10\nmap822: rfc822.sample.test.\nmapx400: x400.sample.test.\n'), ('samples/failing.txt', 1, b'error bad-name\n')):
                with self.subTest(module=module, path=path):
                    result = subprocess.run([sys.executable, '-B', '-m', module, path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    self.assertEqual((result.returncode, result.stdout, result.stderr), (code, output, b''))

    def test_walk(self):
        self.assertTrue(px_rr_check.survey([('.git', True, False), ('file', False, False)]))
        self.assertFalse(px_rr_check.survey([('.git', True, True), ('file', False, False)]))


if __name__ == '__main__':
    unittest.main()
