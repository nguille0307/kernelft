from importlib import resources

from PIL import Image

from kernelft.ui.themes import THEMES


def test_theme_catalog_keeps_existing_palettes_and_settings_additions():
    assert set(THEMES) == {
        "blue_amber", "terminal_dark", "monochrome_light", "tokyo_night",
        "catppuccin_mocha", "dracula", "nord", "gruvbox", "solarized_dark",
    }
    assert THEMES["terminal_dark"].accent == "#00E5FF"
    assert THEMES["monochrome_light"].background == "#F4F4F5"


def test_brand_assets_are_packaged_and_keep_expected_geometry():
    asset_root = resources.files("kernelft.ui").joinpath("assets")
    with resources.as_file(asset_root.joinpath("kft_logo.png")) as path:
        assert Image.open(path).size == (354, 313)
    with resources.as_file(asset_root.joinpath("kft_icon.png")) as path:
        assert Image.open(path).size == (354, 354)
    with resources.as_file(asset_root.joinpath("kft_icon.ico")) as path:
        assert Image.open(path).format == "ICO"
