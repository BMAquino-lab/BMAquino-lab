import html
from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_profile_cards as cards
import update_profile_stats as stats


class ProfileCardsTests(unittest.TestCase):
    def assert_valid_svg(self, rendered: str, filename: str):
        self.assertEqual(rendered, (ROOT / "assets" / filename).read_text(encoding="utf-8"))
        root = ET.fromstring(rendered)
        ids = [node.get("id") for node in root.iter() if node.get("id")]
        self.assertEqual(len(ids), len(set(ids)), f"{filename}: SVG IDs must not collide")
        references = re.findall(r"url\(#([^)]+)\)", rendered)
        self.assertTrue(set(references).issubset(set(ids)), f"{filename}: every gradient reference must resolve")
        self.assertNotIn("<script", rendered.lower())
        self.assertNotIn("<image", rendered.lower())

    def test_cards_keep_every_skill_accessible(self):
        readme = html.unescape((ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("Skills as text", readme)
        for group, _, items in cards.GROUPS:
            with self.subTest(group=group):
                self.assertIn(group, readme)
                for skill, _ in items:
                    self.assertIn(skill, readme)

    def test_generated_assets_are_self_contained_and_reproducible(self):
        for theme in ("dark", "light"):
            cases = [
                (f"profile-banner-{theme}.svg", cards.render_banner(theme=theme)),
                (f"selected-work-heading-{theme}.svg", cards.render_selected_work_heading(theme=theme)),
                (f"tech-cards-{theme}.svg", cards.render_tech_cards(theme=theme)),
                (f"connect-heading-{theme}.svg", cards.render_connect_heading(theme=theme)),
                (f"contact-portfolio-{theme}.svg", cards.render_contact("Portfolio", "See my work and other projects.", "portfolio", theme=theme)),
                (f"contact-linkedin-{theme}.svg", cards.render_contact("LinkedIn", "Let’s connect.", "linkedin", theme=theme)),
                (f"contact-email-{theme}.svg", cards.render_contact("Email", "aquinobrianmichael@gmail.com", "email", theme=theme)),
                (f"profile-footer-{theme}.svg", cards.render_footer(theme=theme)),
            ]
            for filename, rendered in cases:
                with self.subTest(filename=filename):
                    self.assert_valid_svg(rendered, filename)

    def test_readme_avoids_compound_theme_width_media_queries(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for media_attr in re.findall(r'<source[^>]+media="([^"]+)"', readme):
            with self.subTest(media=media_attr):
                self.assertFalse(
                    "prefers-color-scheme" in media_attr and "max-width" in media_attr,
                    "GitHub's theme switcher strips max-width from compound prefers-color-scheme queries",
                )

    def test_theme_icon_contrast_colors(self):
        dark_cards = (ROOT / "assets" / "tech-cards-dark.svg").read_text(encoding="utf-8")
        light_cards = (ROOT / "assets" / "tech-cards-light.svg").read_text(encoding="utf-8")
        self.assertIn('fill="#eef1f2"', dark_cards)
        self.assertNotIn('fill="#eef1f2"', light_cards)
        self.assertIn('fill="#1f2328"', light_cards)
        self.assertIn('fill="#087ea4"', light_cards)
        self.assertIn("Google Apps Script", dark_cards)
        self.assertIn("Google Apps Script", light_cards)
        self.assertIn("SQL", dark_cards)
        self.assertIn("SQL", light_cards)

    def test_readme_referenced_assets_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        refs = re.findall(r'(?:src|srcset)="(assets/[^"]+)"', readme)
        self.assertTrue(refs, "README should reference local assets")
        for rel in refs:
            with self.subTest(asset=rel):
                self.assertTrue((ROOT / rel).is_file(), f"Missing asset referenced in README: {rel}")

    def test_contact_destinations_are_the_verified_ones(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn('href="https://bmaquino-lab.github.io/PORTFOLIO-WEBSITE/"', readme)
        self.assertIn('href="https://www.linkedin.com/in/aquino-brian/"', readme)
        self.assertIn('href="mailto:aquinobrianmichael@gmail.com"', readme)
        self.assertNotIn("brian.aquino.dev@gmail.com", readme)

    def test_daily_stats_refresh_preserves_cards_and_links(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        updated = stats.update_readme(readme, {"repositories": 7, "stars": 2, "contributions": 31})
        self.assertEqual(readme.split(stats.END, 1)[1], updated.split(stats.END, 1)[1])

    def test_footer_describes_membership(self):
        for theme in ("dark", "light"):
            rendered = cards.render_footer(theme=theme)
            self.assertIn("YSES RESIDENT MEMBER", rendered)


if __name__ == "__main__":
    unittest.main()
