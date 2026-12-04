import tempfile
import unittest
from pathlib import Path

from bitora_organizer import build_plan, category_for, unique_destination


class OrganizerHelpersTests(unittest.TestCase):
    def test_category_matching_is_case_insensitive(self):
        self.assertEqual(category_for(Path("photo.JPG")), "Images")
        self.assertEqual(category_for(Path("notes.txt")), "Documents")
        self.assertEqual(category_for(Path("data.unknown")), "Others")

    def test_unique_destination_adds_number_without_overwriting(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            original = folder / "report.pdf"
            original.write_text("existing", encoding="utf-8")

            candidate = unique_destination(original)

            self.assertEqual(candidate.name, "report (1).pdf")
            self.assertTrue(original.exists())
            self.assertFalse(candidate.exists())

    def test_build_plan_includes_only_visible_immediate_files(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "photo.jpg").write_text("image", encoding="utf-8")
            (folder / "notes.txt").write_text("text", encoding="utf-8")
            (folder / ".hidden").write_text("hidden", encoding="utf-8")
            (folder / "nested").mkdir()
            (folder / "nested" / "inside.pdf").write_text("nested", encoding="utf-8")

            plan = build_plan(folder)

            self.assertEqual(len(plan), 2)
            self.assertEqual(
                {item.destination.parent.name for item in plan},
                {"Images", "Documents"},
            )
            self.assertTrue(all(item.source.parent == folder for item in plan))

    def test_existing_category_file_is_renamed_in_plan(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            image_dir = folder / "Images"
            image_dir.mkdir()
            (folder / "photo.png").write_text("new", encoding="utf-8")
            (image_dir / "photo.png").write_text("old", encoding="utf-8")

            plan = build_plan(folder)

            self.assertEqual(len(plan), 1)
            self.assertEqual(plan[0].destination.name, "photo (1).png")
            self.assertEqual(plan[0].status, "Rename to avoid overwrite")


if __name__ == "__main__":
    unittest.main()
