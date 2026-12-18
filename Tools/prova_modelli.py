"""Prove dell'importatore senza editor. Eseguire python Tools/prova_modelli.py."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import modelli


class ModelImportTests(unittest.TestCase):
    def test_studio_catalog(self):
        tools = Path(__file__).resolve().parent
        names = (tools / "studi.txt").read_text(encoding="utf-8-sig").splitlines()
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual({name for name in names if name.startswith("SM_NumeroStudio")}, set(modelli.ROOM_NUMBERS))
        for name in names:
            self.assertTrue((tools.parent / "Modelli" / "Stanze" / (name + ".py")).is_file(), name)

    def test_dynamic_lighting_keeps_authored_uvs(self):
        with patch.dict(sys.modules, {"unreal": Mock()}):
            ui = modelli._options(False)
        settings = ui.get_editor_property("static_mesh_import_data")
        settings.set_editor_property.assert_any_call("generate_lightmap_u_vs", False)
        settings.set_editor_property.assert_any_call("auto_generate_collision", True)

    def run_import(self, names, materials, importer, *options):
        with tempfile.TemporaryDirectory() as tmp:
            source, result = Path(tmp) / "lista.json", Path(tmp) / "esito.json"
            source.write_text(json.dumps([{"nome": name, "fbx": f"fbx/{name}.fbx"} for name in names]), encoding="utf-8")
            with patch.dict(sys.modules, {"unreal": Mock(), "materiali": materials}), \
                    patch.object(sys, "path", sys.path.copy()), patch.object(modelli, "import_one", importer):
                code = modelli.main(["--lista", str(source), "--esito", str(result), *options])
            return code, json.loads(result.read_text(encoding="utf-8"))

    def test_studio_plants_generate_only_their_own_materials(self):
        for name, species in modelli.STUDIO_PLANTS.items():
            materials = Mock()
            importer = Mock(return_value={"nome": name, "ok": True})
            code, _ = self.run_import([name], materials, importer, "--riusa-materiali")
            self.assertEqual(code, 0)
            extra = ["Gres"+species] if species in ("Ficus", "Sansevieria", "Monstera") else []
            materials.foliage.assert_called_once_with(Path("fbx"), species, *extra)
            materials.strelitzia.assert_not_called()
            self.assertEqual(modelli.STUDIO_UCX[name], 1)
            self.assertEqual(modelli.fallback_fraction(name, 240000), .15)
            self.assertIn(name, modelli.AUTHORED_NORMALS)

    def test_plant_rebuilds_its_own_atlases(self):
        engine = Mock()
        with patch.dict(sys.modules, {"unreal": engine}):
            plant = modelli._options(False, "SM_Pianta")
        data = plant.get_editor_property("static_mesh_import_data")
        data.set_editor_property.assert_any_call("normal_import_method", engine.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        materials = Mock()
        importer = Mock(return_value={"nome": "SM_Pianta", "ok": True})
        code, _ = self.run_import(["SM_Pianta"], materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        materials.prepare.assert_not_called()
        materials.strelitzia.assert_called_once_with(Path("fbx"))
        importer.assert_called_once()
        self.assertEqual(modelli.STUDIO_UCX["SM_Pianta"], 1)

    def test_lamp_keeps_its_shade_and_cable(self):
        materials = Mock()
        importer = Mock(return_value={"nome": "SM_Lettura", "ok": True})
        code, _ = self.run_import(["SM_Lettura"], materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        materials.prepare.assert_not_called()
        materials.piantana.assert_called_once_with(Path("fbx"))
        self.assertEqual(modelli.STUDIO_UCX["SM_Lettura"], 2)
        fraction = modelli.fallback_fraction("SM_Lettura", 176000)
        self.assertEqual(fraction, .25)
        self.assertFalse(modelli.use_explicit_tangents("SM_Lettura", fraction))

    def test_control_room_and_screen_finishes(self):
        names = ["SM_Archivio", "SM_Bobina", "SM_Schermo", "SM_OnAir"]
        materials = Mock()
        importer = Mock(side_effect=lambda item: dict(item, ok=True))
        code, results = self.run_import(names, materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertEqual([item["nome"] for item in results], names)
        materials.prepare.assert_not_called()
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "Canaletto", "Catalogo", "TelaArchivio", "Sughero",
                               "Cartellino", "Flangia", "Nastro", "TramaTelo", "TargaTelo", "OpalinaSpia", "TargaSpia"])
        self.assertEqual([modelli.STUDIO_UCX.get(name) for name in names], [12, 1, None, None])

    def test_framed_prints_use_their_own_atlas(self):
        materials = Mock()
        importer = Mock(side_effect=lambda item: dict(item, ok=True))
        code, _ = self.run_import(["SM_Stampe"], materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        materials.prints.assert_called_once_with(Path("fbx"))
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "Cartone", "NoceCornice", "Edizione"])
        self.assertAlmostEqual(modelli.fallback_fraction("SM_Stampe", 60000) * 60000, 14500)

    def test_wood_diffuser_has_end_grain_and_four_sides(self):
        materials = Mock()
        importer = Mock(side_effect=lambda item: dict(item, ok=True))
        code, _ = self.run_import(["SM_Diffrazione"], materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "NoceLeggio", "TestaTasselli", "VenaTasselli", "TargaDiffusore"])
        self.assertEqual(modelli.STUDIO_UCX["SM_Diffrazione"], 1)
        self.assertAlmostEqual(modelli.fallback_fraction("SM_Diffrazione", 64000)*64000, 22500)

    def test_studio_shade_and_slat_wall(self):
        names = ["SM_Listelli", "SM_Piega", "SM_Finestra"]
        materials = Mock()
        importer = Mock(side_effect=lambda item: dict(item, ok=True))
        code, _ = self.run_import(names, materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "TestaDoghe", "FeltroCosta", "CimosaSala"])
        self.assertEqual([modelli.STUDIO_UCX.get(name) for name in names], [1, None, None])

    def test_studio_glazing(self):
        materials = Mock()
        code, results = self.run_import(["SM_Vetrata"], materials, lambda item: dict(item, ok=True),
                                        "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertEqual(results[0]["nome"], "SM_Vetrata")
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list], ["Officina", "PiumaNoce"])
        self.assertEqual(modelli.STUDIO_UCX["SM_Vetrata"], 7)
        self.assertAlmostEqual(modelli.fallback_fraction("SM_Vetrata", 90064)*90064, 24000)

    def test_studio_glass(self):
        materials = Mock()
        code, results = self.run_import(["SM_LastraRegia"], materials, lambda item: dict(item, ok=True),
                                        "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertTrue(results[0]["ok"])
        materials.studio_glass.assert_called_once_with()
        self.assertEqual(modelli.STUDIO_UCX["SM_LastraRegia"], 1)
        self.assertEqual(modelli.fallback_fraction("SM_LastraRegia", 428), 1.)

    def test_studio_parquet(self):
        materials = Mock()
        code, results = self.run_import(["SM_ParquetStudio"], materials, lambda item: dict(item, ok=True),
                                        "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertEqual(results[0]["nome"], "SM_ParquetStudio")
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list], ["Officina", "RovereStudio"])
        self.assertEqual(modelli.STUDIO_UCX["SM_ParquetStudio"], 1)
        self.assertAlmostEqual(modelli.fallback_fraction("SM_ParquetStudio", 90064)*90064, 32000)

    def test_studio_cladding_keeps_both_openings(self):
        materials = Mock()
        name = "SM_ParetiStudio"
        importer = Mock(return_value={"nome": name, "ok": True})
        code, _ = self.run_import([name], materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        materials.prepare.assert_not_called()
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "TramaPareti", "NocePareti"])
        self.assertEqual(modelli.STUDIO_UCX[name], 9)

    def test_studio_ceiling(self):
        materials = Mock()
        code, results = self.run_import(["SM_SoffittoStudio"], materials, lambda item: dict(item, ok=True),
                                        "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertEqual(results[0]["nome"], "SM_SoffittoStudio")
        materials.ceiling_finishes.assert_called_once_with()
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "NoceLeggio", "ForiStudio"])
        self.assertEqual(modelli.STUDIO_UCX["SM_SoffittoStudio"], 1)
        self.assertAlmostEqual(modelli.fallback_fraction("SM_SoffittoStudio", 55180)*55180, 32000)

    def test_studio_room_numbers(self):
        names = [f"SM_NumeroStudio{i:02}" for i in range(1, 9)]+["SM_NicchiaStudio"]
        materials = Mock()
        importer = Mock(side_effect=lambda item: dict(item, ok=True))
        code, results = self.run_import(names, materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertEqual([item["nome"] for item in results], names)
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "ScrittaNicchia", "NoceLeggio", "FeltroNicchia"])
        self.assertEqual([modelli.STUDIO_UCX.get(name) for name in names], [None]*8+[1])
        self.assertEqual(modelli.fallback_fraction(names[7], 18832), 1.)

    def test_light_control(self):
        names = ["SM_PannelloLuce", "SM_ManopolaLuce"]
        materials = Mock()
        importer = Mock(side_effect=lambda item: dict(item, ok=True))
        code, results = self.run_import(names, materials, importer, "--riusa-materiali")
        self.assertEqual(code, 0)
        self.assertEqual([item["nome"] for item in results], names)
        materials.lectern.assert_not_called()
        materials.prepare.assert_not_called()
        code, _ = self.run_import(names, materials, importer)
        self.assertEqual(code, 0)
        self.assertCountEqual([c.args[1] for c in materials.lectern.call_args_list],
                              ["Officina", "NoceLeggio", "ScrittaNicchia"])
        self.assertEqual([modelli.STUDIO_UCX[n] for n in names], [1, 1])
        self.assertAlmostEqual(modelli.fallback_fraction(names[0], 49840)*49840, 26000)
        self.assertEqual(modelli.fallback_fraction(names[1], 10176), 1.)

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
        self.assertEqual(len(set(modelli.CINEMA_MODELS)), 29)
        self.assertFalse(modelli.use_explicit_tangents("SM_Fauteuil", .55))
        self.assertFalse(modelli.use_explicit_tangents("SM_Pianta", .15))
        self.assertTrue(modelli.use_explicit_tangents("SM_Pianta", 1.))
        self.assertTrue(modelli.use_explicit_tangents("SM_FoderaCabina", 1.))
        for model in modelli.AUTHORED_NORMALS:
            self.assertFalse(modelli.use_explicit_tangents(model, .75), model)
            self.assertTrue(modelli.use_explicit_tangents(model, 1.), model)

    def test_repeated_meshes(self):
        for name, source, target in (("SM_Piega", 60668, 12500), ("SM_Finestra", 96506, 17500),
                                     ("SM_Listelli", 29400, 11000),
                                     ("SM_Leggio", 97200, 62000), ("SM_Porta", 3500, 3500),
                                     ("SM_Computer", 193240, 78000), ("SM_Fogli", 35660, 22000),
                                     ("SM_Archivio", 249248, 114000), ("SM_Bobina", 172264, 172264),
                                     ("SM_Schermo", 216656, 64000), ("SM_OnAir", 84944, 18400),
                                     ("SM_Fauteuil", 52864, 35600), ("SM_FronteFila", 12288, 11000),
                                     ("SM_Corsia", 23544, 14800), ("SM_PassatoiaSala", 50624, 47600),
                                     ("SM_Ribalta", 43698, 24000), ("SM_DiffusoreSala", 30912, 24400),
                                     ("SM_ScalaCabina", 119984, 98700), ("SM_VanoScala", 84416, 73500),
                                     ("SM_Proiettore", 171058, 171058), ("SM_Rullo", 30216, 24500),
                                     ("SM_ArchivioCabina", 129896, 124300), ("SM_BancoCabina", 185522, 179800),
                                     ("SM_ConsolleCabina", 116288, 103500), ("SM_SoffittoCabina", 200870, 195800),
                                     ("SM_FilaSala", 9890, 8500), ("SM_PortaSala", 55864, 48000),
                                     ("SM_ParquetCabina", 40140, 36000), ("SM_BoiserieCabina", 44020, 41000),
                                     ("SM_FoderaCabina", 17080, 17080), ("SM_PareteBanco", 135286, 109000),
                                     ("SM_CieloSala", 84464, 25500), ("SM_AppliqueSala", 43106, 23200),
                                     ("SM_Pianta", 290932, 43639.8)):
            self.assertAlmostEqual(source * modelli.fallback_fraction(name, source), target)
        with self.assertRaises(ValueError):
            modelli.fallback_fraction("SM_Porta", 0)


if __name__ == "__main__":
    unittest.main()
