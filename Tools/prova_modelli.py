"""Prove dell'importatore senza editor. Eseguire python Tools/prova_modelli.py."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import modelli


class ModelImportTests(unittest.TestCase):
    def run_import(self, names, materials, importer):
        with tempfile.TemporaryDirectory() as tmp:
            source, result = Path(tmp) / "lista.json", Path(tmp) / "esito.json"
            source.write_text(json.dumps([{"nome": name} for name in names]), encoding="utf-8")
            with patch.dict(sys.modules, {"unreal": Mock(), "materiali": materials}), \
                    patch.object(sys, "path", sys.path.copy()), patch.object(modelli, "import_one", importer):
                code = modelli.main(["--lista", str(source), "--esito", str(result)])
            return code, json.loads(result.read_text(encoding="utf-8"))

    def test_isolated_failures(self):
        def import_one(item):
            if item["nome"] == "SM_Porta":
                raise ValueError("FBX danneggiato")
            return dict(item, ok=True)

        materials = Mock()
        materials.pop_screen.side_effect = PermissionError("antipop in sola lettura")
        materials.headphones.side_effect = PermissionError("archetto in sola lettura")
        names = ["SM_Porta", "SM_Microfono", "SM_Leggio", "SM_Cuffie", "SM_Rack"]
        code, results = self.run_import(names, materials, import_one)
        self.assertEqual(code, 1)
        self.assertEqual([r["nome"] for r in results], names)
        self.assertEqual([r["ok"] for r in results], [False, False, True, False, True])
        self.assertIn("antipop", results[1]["errore"])
        self.assertIn("archetto", results[3]["errore"])

    def test_finishes_without_models(self):
        materials, importer = Mock(), Mock()
        code, results = self.run_import([], materials, importer)
        self.assertEqual(code, 0)
        self.assertEqual(results, [{"nome": "Finiture", "ok": True}])
        self.assertEqual(materials.prepare.call_args.args[1].name, "fbx")
        importer.assert_not_called()

    def test_repeated_meshes(self):
        for name, source, target in (("SM_Piega", 13028, 3500), ("SM_Finestra", 9168, 5000),
                                     ("SM_Leggio", 19736, 5000), ("SM_Porta", 3500, 3500),
                                     ("SM_Fauteuil", 49392, 28800), ("SM_FronteFila", 8952, 8952),
                                     ("SM_Corsia", 18104, 14800),
                                     ("SM_Ribalta", 35244, 22600), ("SM_DiffusoreSala", 24456, 24400),
                                     ("SM_ScalaCabina", 82456, 51000), ("SM_VanoScala", 43316, 25500),
                                     ("SM_Proiettore", 108540, 82500), ("SM_Rullo", 13080, 13080),
                                     ("SM_ArchivioCabina", 53912, 34500), ("SM_BancoCabina", 88452, 65500),
                                     ("SM_ConsolleCabina", 36108, 36108), ("SM_SoffittoCabina", 39320, 25500),
                                     ("SM_FilaSala", 7684, 7684), ("SM_PortaSala", 41152, 41152),
                                     ("SM_Pianta", 291350, 43702.5)):
            self.assertAlmostEqual(source * modelli.fallback_fraction(name, source), target)
        with self.assertRaises(ValueError):
            modelli.fallback_fraction("SM_Porta", 0)


if __name__ == "__main__":
    unittest.main()
