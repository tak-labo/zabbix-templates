import importlib.util
import tempfile
import textwrap
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("v", Path(__file__).resolve().parent.parent / "scripts" / "validate_templates.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

U = ["a" * 12 + "4" + "b" * 3 + "8" + "c" * 15, "1" * 12 + "4" + "2" * 3 + "9" + "3" * 15,
     "4" * 12 + "4" + "5" * 3 + "a" + "6" * 15]

GOOD = textwrap.dedent("""\
    zabbix_export:
      version: '8.0'
      template_groups:
        - uuid: '{g}'
          name: Templates/X
      templates:
        - uuid: '{t}'
          template: '{name}'
          name: '{name}'
          groups:
            - name: Templates/X
          items:
            - uuid: '{i}'
              name: item
              key: x.y
              delay: '{{$X.DELAY}}'
              description: '{desc}'
          dashboards:
            - uuid: '{d}'
              name: dash
          macros:
            - macro: '{{$X.DELAY}}'
              value: 1m
            {extra}
    """)


def make(root, name="T", uuids=None, desc="ok", extra="", dash=True, files=("template_t.yaml",), readme=True, cat="c", dirname="t"):
    u = uuids or [U[0], U[1], U[2], "7" * 12 + "4" + "8" * 3 + "b" + "9" * 15]
    d = Path(root) / "templates" / cat / dirname
    d.mkdir(parents=True, exist_ok=True)
    text = GOOD.format(g=u[0], t=u[1], i=u[2], d=u[3], name=name, desc=desc, extra=extra)
    if not dash:
        text = text.replace("      dashboards:", "      nodash:") if False else text.split("      dashboards:")[0] + "      macros:" + text.split("      macros:")[1]
    for f in files:
        (d / f).write_text(text)
    if readme:
        (d / "README.md").write_text("# T\n")
    return d


class Validate(unittest.TestCase):
    def run_v(self, root):
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = v.main(["x", str(root)])
        return rc, buf.getvalue()

    def test_good(self):
        with tempfile.TemporaryDirectory() as r:
            make(r)
            rc, out = self.run_v(r)
            self.assertEqual(rc, 0, out)

    def test_no_dashboard(self):
        with tempfile.TemporaryDirectory() as r:
            make(r, dash=False)
            rc, out = self.run_v(r)
            self.assertEqual(rc, 1)
            self.assertIn("no dashboard", out)

    def test_missing_readme_and_two_templates(self):
        with tempfile.TemporaryDirectory() as r:
            make(r, readme=False, files=("template_a.yaml", "template_b.yaml"))
            rc, out = self.run_v(r)
            self.assertIn("README.md missing", out)
            self.assertIn("exactly one", out)

    def test_wrong_version(self):
        with tempfile.TemporaryDirectory() as r:
            d = make(r)
            f = d / "template_t.yaml"
            f.write_text(f.read_text().replace("'8.0'", "'7.0'"))
            self.assertIn("expected '8.0'", self.run_v(r)[1])

    def test_duplicate_uuid_and_name_across_templates(self):
        with tempfile.TemporaryDirectory() as r:
            make(r)
            make(r, dirname="t2", files=("template_t2.yaml",))
            out = self.run_v(r)[1]
            self.assertIn("duplicates", out)
            self.assertIn("template name 'T' duplicates", out)

    def test_shared_group_uuid_is_fine(self):
        with tempfile.TemporaryDirectory() as r:
            make(r)
            u = [U[0], "8" * 12 + "4" + "1" * 3 + "8" + "1" * 15, "9" * 12 + "4" + "1" * 3 + "8" + "1" * 15, "a" * 12 + "4" + "1" * 3 + "8" + "2" * 15]
            make(r, name="T2", uuids=u, dirname="t2", files=("template_t2.yaml",))
            self.assertEqual(self.run_v(r)[0], 0, self.run_v(r)[1])

    def test_bad_uuid(self):
        with tempfile.TemporaryDirectory() as r:
            make(r, uuids=["xyz", U[1], U[2], U[0][::-1]])
            self.assertIn("not 32 lowercase hex", self.run_v(r)[1])

    def test_not_uuid4(self):
        with tempfile.TemporaryDirectory() as r:
            make(r, uuids=["1" * 32, U[1], U[2], "7" * 12 + "4" + "8" * 3 + "b" + "9" * 15])
            self.assertIn("not a UUIDv4", self.run_v(r)[1])

    def test_undefined_macro(self):
        with tempfile.TemporaryDirectory() as r:
            make(r, desc="uses {$NOPE.X:\"ctx\"}")
            self.assertIn("{$NOPE.X}", self.run_v(r)[1])

    def test_private_data(self):
        for bad in ("host 192.168.1.5", "172.20.1.1", "10.0.0.7", "pdu01", "zabbix01", "me@example.com"):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as r:
                make(r, desc=bad)
                rc, out = self.run_v(r)
                self.assertEqual(rc, 1, out)

    def test_oid_is_not_an_ip(self):
        with tempfile.TemporaryDirectory() as r:
            make(r, desc="get[1.3.6.1.4.1.13742.6.5.2.3.1.4]")
            self.assertEqual(self.run_v(r)[0], 0)

    def test_credential_macro(self):
        with tempfile.TemporaryDirectory() as r:
            make(r, extra="- macro: '{$SNMP_COMMUNITY}'\n          value: hunter2")
            self.assertIn("looks like a credential", self.run_v(r)[1])
        with tempfile.TemporaryDirectory() as r:
            make(r, extra="- macro: '{$SNMP_COMMUNITY}'\n          value: public")
            self.assertEqual(self.run_v(r)[0], 0)
        with tempfile.TemporaryDirectory() as r:
            make(r, extra="- macro: '{$API.PASSWORD}'\n          type: SECRET_TEXT\n          value: x")
            self.assertIn("must not carry a value", self.run_v(r)[1])


if __name__ == "__main__":
    unittest.main()
