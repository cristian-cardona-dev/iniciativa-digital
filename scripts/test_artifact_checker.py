"""Tests del checker de dependencias runtime del artefacto (#75/#82)."""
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
<div id="cards"></div>
<a href="mailto:hola@example.com">contacto</a>
<a href="https://example.com/externo">externo</a>
<a href="#seccion">ancla</a>
<script src="scripts/site-ui.js"></script>
<script src="scripts/optional-widget.js"></script>
</body></html>"""

UI_JS = "const icon = 'img/bg.png';\nconst data = fetch('data/cards.json').then(r=>r.json());"


def build(root: Path, complete: bool) -> None:
    (root / "index.html").write_text(INDEX, encoding="utf-8")
    (root / "styles.css").write_text("body{background:url(img/bg.png)}", encoding="utf-8")
    (root / "img").mkdir()
    (root / "img" / "bg.png").write_bytes(b"\x89PNG")
    if complete:
        (root / "scripts").mkdir()
        (root / "scripts" / "site-ui.js").write_text(UI_JS, encoding="utf-8")
        (root / "scripts" / "optional-widget.js").write_text("// widget", encoding="utf-8")
        (root / "data").mkdir()
        (root / "data" / "cards.json").write_text(
            json.dumps({"cards": [{"image": "img/bg.png"}]}), encoding="utf-8"
        )


class ArtifactCheckerTest(unittest.TestCase):
    def test_dependencias_rotas_como_en_pages(self):
        # allowlist excluyó scripts/ y data/: el checker debe fallar
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp), complete=False)
            result = check(Path(tmp))
            self.assertFalse(result["ok"])
            refs = {m["reference"] for m in result["missing"]}
            self.assertIn("scripts/site-ui.js", refs)
            self.assertIn("scripts/optional-widget.js", refs)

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
            (root / "data" / "cards.json").unlink()
            result = check(root)
            self.assertFalse(result["ok"])
            self.assertTrue(any("cards.json" in m["reference"]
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
