"""Tests del checker, incluido el caso real galería iniciativa #74/#75."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from artifact_checker import check  # noqa: E402

INDEX = """<!doctype html><html><head>
<link rel="stylesheet" href="styles.css?v=3">
</head><body>
<div id="gallery"></div>
<a href="mailto:hola@example.com">contacto</a>
<a href="https://example.com/externo">externo</a>
<a href="#seccion">ancla</a>
<script src="scripts/showcase-gallery.js"></script>
<script src="scripts/social-embeds.js"></script>
</body></html>"""

GALLERY_JS = "fetch('content/catalog.manifest.json').then(r=>r.json())"


def build(root: Path, complete: bool) -> None:
    (root / "index.html").write_text(INDEX)
    (root / "styles.css").write_text("body{background:url(img/bg.png)}")
    (root / "img").mkdir()
    (root / "img" / "bg.png").write_bytes(b"\x89PNG")
    if complete:
        (root / "scripts").mkdir()
        (root / "scripts" / "showcase-gallery.js").write_text(GALLERY_JS)
        (root / "scripts" / "social-embeds.js").write_text("// embeds")
        (root / "content").mkdir()
        (root / "content" / "catalog.manifest.json").write_text(json.dumps(
            {"items": [{"image": "img/bg.png", "synthetic": True}]}))


class ArtifactCheckerTest(unittest.TestCase):
    def test_galeria_rota_como_en_pages(self):
        # allowlist excluyó scripts/ y content/: el checker debe fallar
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp), complete=False)
            result = check(Path(tmp))
            self.assertFalse(result["ok"])
            refs = {m["reference"] for m in result["missing"]}
            self.assertIn("scripts/showcase-gallery.js", refs)
            self.assertIn("scripts/social-embeds.js", refs)

    def test_artefacto_completo_pasa(self):
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp), complete=True)
            result = check(Path(tmp))
            self.assertTrue(result["ok"], result["missing"])
            self.assertGreaterEqual(result["checked"], 5)

    def test_manifest_ausente_detectado_desde_js(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, complete=True)
            (root / "content" / "catalog.manifest.json").unlink()
            result = check(root)
            self.assertFalse(result["ok"])
            self.assertTrue(any("catalog.manifest" in m["reference"]
                                for m in result["missing"]))

    def test_externos_y_mailto_ignorados(self):
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp), complete=True)
            result = check(Path(tmp))
            refs = {m["reference"] for m in result["missing"]}
            self.assertFalse(any(r.startswith(("http", "mailto", "#"))
                                 for r in refs))


if __name__ == "__main__":
    unittest.main()
