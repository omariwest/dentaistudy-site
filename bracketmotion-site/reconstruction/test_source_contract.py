"""Standard-library tests; do not require TensorFlow, Open3D or clinical images."""
import ast
import pathlib
import unittest

from source_contract import (
    FDI_ORDER, LOWER_FDI, UPPER_FDI, UPSTREAM_COMMIT,
    research_photo_order, tooth_structure_id,
)


class SourceContractTests(unittest.TestCase):
    def test_research_pinned_and_28_unique_teeth(self):
        self.assertEqual(len(UPSTREAM_COMMIT), 40)
        self.assertEqual(len(UPPER_FDI), 14)
        self.assertEqual(len(LOWER_FDI), 14)
        self.assertEqual(len(set(FDI_ORDER)), 28)
        self.assertEqual(len({tooth_structure_id(fdi) for fdi in FDI_ORDER}), 28)

    def test_structure_ids_match_existing_viewer(self):
        self.assertEqual(tooth_structure_id(11), "upper-right-central-incisor")
        self.assertEqual(tooth_structure_id(17), "upper-right-second-molar")
        self.assertEqual(tooth_structure_id(21), "upper-left-central-incisor")
        self.assertEqual(tooth_structure_id(37), "lower-left-second-molar")
        self.assertEqual(tooth_structure_id(41), "lower-right-central-incisor")
        self.assertEqual(tooth_structure_id(47), "lower-right-second-molar")
        for invalid in (0, 18, 28, 38, 48, 99):
            with self.assertRaises(ValueError):
                tooth_structure_id(invalid)

    def test_research_photo_enum_mapping(self):
        images = {
            "frontal": "front.png",
            "upperOcclusal": "upper.png",
            "lowerOcclusal": "lower.png",
            "rightBuccal": "right.png",
            "leftBuccal": "left.png",
        }
        self.assertEqual(
            research_photo_order(images),
            (
                (0, "upperOcclusal", "upper.png"),
                (1, "lowerOcclusal", "lower.png"),
                (2, "leftBuccal", "left.png"),
                (3, "rightBuccal", "right.png"),
                (4, "frontal", "front.png"),
            ),
        )
        with self.assertRaises(ValueError):
            research_photo_order({key: value for key, value in images.items() if key != "frontal"})
        with self.assertRaises(ValueError):
            research_photo_order({**images, "pano": "pano.png"})
        with self.assertRaises(ValueError):
            research_photo_order({**images, "leftBuccal": ""})

    def test_exporter_parses_without_third_party_dependencies(self):
        script = pathlib.Path(__file__).with_name("export_emopt.py")
        ast.parse(script.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
