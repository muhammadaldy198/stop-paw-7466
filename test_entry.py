import os, struct, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class EntryTest(unittest.TestCase):
    def run_entry(self, out):
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out)
        p = subprocess.run([sys.executable, '-P', '-s',
                            os.path.join(HERE, 'main.py')],
                           cwd='/', env=env, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return open(os.path.join(out, 'entry.png'), 'rb').read()

    def test_gate_png_1024_under_1mib(self):
        with tempfile.TemporaryDirectory() as out:
            data = self.run_entry(out)
        self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
        self.assertEqual(struct.unpack('>II', data[16:24]), (1024, 1024))
        self.assertLessEqual(len(data), 1048576)

    def test_deterministic_two_runs(self):
        with tempfile.TemporaryDirectory() as a, \
                tempfile.TemporaryDirectory() as b:
            self.assertEqual(self.run_entry(a), self.run_entry(b))

    def test_pure_stdlib_no_pillow(self):
        src = open(os.path.join(HERE, 'main.py')).read()
        for bad in ('PIL', 'numpy', 'import requests'):
            self.assertNotIn(bad, src)


if __name__ == '__main__':
    unittest.main()
