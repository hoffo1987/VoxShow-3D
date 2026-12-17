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

    def test_cinema_tangents(self):
        self.assertEqual(len(set(modelli.CINEMA_MODELS)), 28)
        self.assertFalse(modelli.use_explicit_tangents("SM_Fauteuil", .55))
        self.assertTrue(modelli.use_explicit_tangents("SM_FoderaCabina", 1.))
        self.assertTrue(modelli.use_explicit_tangents("SM_Microfono", .75))

    def test_repeated_meshes(self):
        for name, source, target in (("SM_Piega", 13028, 3500), ("SM_Finestra", 9168, 5000),
                                     ("SM_Leggio", 19736, 5000), ("SM_Porta", 3500, 3500),
                                     ("SM_Fauteuil", 52864, 35600), ("SM_FronteFila", 12288, 11000),
                                     ("SM_Corsia", 23544, 14800), ("SM_PassatoiaSala", 50624, 47600),
                                     ("SM_Ribalta", 43698, 24000), ("SM_DiffusoreSala", 30912, 24400),
                                     ("SM_ScalaCabina", 113264, 92000), ("SM_VanoScala", 82112, 39600),
                                     ("SM_Proiettore", 137774, 82500), ("SM_Rullo", 17208, 13500),
                                     ("SM_ArchivioCabina", 71268, 45600), ("SM_BancoCabina", 109808, 105500),
                                     ("SM_ConsolleCabina", 48532, 38000), ("SM_SoffittoCabina", 61336, 25500),
                                     ("SM_FilaSala", 9890, 8500), ("SM_PortaSala", 55864, 48000),
                                     ("SM_ParquetCabina", 16680, 16000), ("SM_BoiserieCabina", 32352, 28000),
                                     ("SM_FoderaCabina", 11816, 11816),
                                     ("SM_CieloSala", 84464, 25500), ("SM_AppliqueSala", 43106, 23200),
                                     ("SM_Pianta", 291350, 43702.5)):
            self.assertAlmostEqual(source * modelli.fallback_fraction(name, source), target)
        with self.assertRaises(ValueError):
            modelli.fallback_fraction("SM_Porta", 0)


if __name__ == "__main__":
    unittest.main()
