import json
import unittest
from email.message import Message
from unittest.mock import Mock, MagicMock
from urllib.error import HTTPError
from scripts.package_identity import lookup, release_url

def opener_for(data):
    opener = MagicMock()
    response = opener.open.return_value.__enter__.return_value
    response.getcode.return_value = 200
    response.headers = Message()
    response.read.return_value = json.dumps(data).encode()
    return opener

def pypi():
    return {"info":{"name":"Example_Pkg","version":"1.0"},
            "urls":[{"filename":"example.whl","digests":{"sha256":"a"*64},"yanked":False}]}

class PackageIdentityTests(unittest.TestCase):
    def test_pypi(self):
        r = lookup("PyPI","example-pkg","1.0",opener_for(pypi()))
        self.assertTrue(r["registry_release_confirmed"])
        self.assertFalse(r["artifact_identity_verified"])
        self.assertFalse(r["enabler_identity_verified"])

    def test_npm_scoped(self):
        data = {"name":"@scope/tool","version":"1.0.0","dist":{"shasum":"a"*40}}
        o = opener_for(data)
        self.assertTrue(lookup("npm","@scope/tool","1.0.0",o)["registry_release_confirmed"])
        self.assertEqual(o.open.call_args.args[0].full_url, "https://registry.npmjs.org/%40scope%2Ftool/1.0.0")

    def test_version_mismatch(self):
        self.assertEqual(lookup("PyPI","example-pkg","2.0",opener_for(pypi()))["status"],"unknown")

    def test_name_mismatch(self):
        self.assertFalse(lookup("PyPI","other","1.0",opener_for(pypi()))["registry_release_confirmed"])

    def test_missing_files(self):
        d = pypi()
        d["urls"] = []
        self.assertFalse(lookup("PyPI","example-pkg","1.0",opener_for(d))["registry_release_confirmed"])

    def test_invalid_digest(self):
        d = pypi()
        d["urls"][0]["digests"]["sha256"] = "wrong"
        self.assertFalse(lookup("PyPI","example-pkg","1.0",opener_for(d))["registry_release_confirmed"])

    def test_yanked(self):
        d = pypi()
        d["urls"][0]["yanked"] = True
        self.assertTrue(lookup("PyPI","example-pkg","1.0",opener_for(d))["distributions"][0]["yanked"])

    def test_404(self):
        o = Mock()
        o.open.side_effect = HTTPError("https://pypi.org/",404,"Not Found",None,None)
        self.assertEqual(lookup("PyPI","example","1.0",o)["status"],"not_found_reported")

    def test_rate_limit(self):
        o = Mock()
        o.open.side_effect = HTTPError("https://pypi.org/",429,"Rate limited",None,None)
        self.assertEqual(lookup("PyPI","example","1.0",o)["status"],"unknown")

    def test_bad_json(self):
        o = opener_for({})
        o.open.return_value.__enter__.return_value.read.return_value = b'{"info":{},"info":{}}'
        self.assertEqual(lookup("PyPI","example","1.0",o)["status"],"unknown")

    def test_invalid_inputs(self):
        for eco,name,v in [("PyPI","../x","1.0"),("npm","x","latest"),("npm","x","^1.0.0"),("Go","x","1.0"),("PyPI","x","latest")]:
            with self.assertRaises(ValueError):
                release_url(eco,name,v)

    def test_timeout(self):
        o = Mock()
        o.open.side_effect = TimeoutError()
        self.assertEqual(lookup("PyPI","example","1.0",o)["status"],"unknown")

    def test_short_body_does_not_confirm_release(self):
        opener = opener_for(pypi())
        response = opener.open.return_value.__enter__.return_value
        response.headers["Content-Length"] = str(len(response.read.return_value) + 10)
        result = lookup("PyPI", "example-pkg", "1.0", opener)
        self.assertEqual(result["status"], "unknown")
        self.assertFalse(result["registry_release_confirmed"])
