#!/usr/bin/env python3
"""Генератор цветовой схемы Northling Midnight для caelestia-shell.

Пишет shell/caelestia/scheme.json в формате ~/.local/state/caelestia/scheme.json.
Ключи взяты из схемы caelestia (default/dark), значения — из палитры Northling
(themes/northling-midnight/colors.env). Запуск:  python3 scripts/dev/gen-caelestia-scheme.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

C = {
    # ── поверхности: глубокий индиго, ступени от самого тёмного к самому светлому
    "background": "0E0A24", "onBackground": "E5E7F5",
    "surface": "0E0A24", "surfaceDim": "0A0719", "surfaceBright": "342676",
    "surfaceContainerLowest": "080517", "surfaceContainerLow": "130D33",
    "surfaceContainer": "1A1245", "surfaceContainerHigh": "241A5E",
    "surfaceContainerHighest": "2E2270",
    "onSurface": "E5E7F5", "surfaceVariant": "2E2270", "onSurfaceVariant": "B3AADB",
    "outline": "7A70AB", "outlineVariant": "3B3270",
    "inverseSurface": "E5E7F5", "inverseOnSurface": "2A2450",
    "shadow": "000000", "scrim": "000000", "surfaceTint": "A78BFA",
    # ── главный акцент: лаванда
    "primary": "A78BFA", "primaryDim": "9677EE", "onPrimary": "2A0F6B",
    "primaryContainer": "4B35A8", "onPrimaryContainer": "E6DDFF", "inversePrimary": "5B3FD0",
    "primaryFixed": "E6DDFF", "primaryFixedDim": "C9B8FF",
    "onPrimaryFixed": "1E0A5C", "onPrimaryFixedVariant": "4B35A8",
    # ── второй акцент: небесно-голубой
    "secondary": "82BFFF", "secondaryDim": "6FB0F5", "onSecondary": "0A3556",
    "secondaryContainer": "1F4E7A", "onSecondaryContainer": "D2E8FF",
    "secondaryFixed": "D2E8FF", "secondaryFixedDim": "A9D2FF",
    "onSecondaryFixed": "05243F", "onSecondaryFixedVariant": "1F4E7A",
    # ── третий акцент: розовый
    "tertiary": "D284E5", "tertiaryDim": "C46FDA", "onTertiary": "4A1458",
    "tertiaryContainer": "6B2E7E", "onTertiaryContainer": "F9D9FF",
    "tertiaryFixed": "F9D9FF", "tertiaryFixedDim": "EBB0F7",
    "onTertiaryFixed": "33053F", "onTertiaryFixedVariant": "6B2E7E",
    # ── ошибка
    "error": "FF8A9B", "errorDim": "E5677A", "onError": "540A18",
    "errorContainer": "7D1E30", "onErrorContainer": "FFD9DE",
    # ── ключевые цвета палитры (служебные)
    "primaryPaletteKeyColor": "7C5FD8", "secondaryPaletteKeyColor": "5B97D6",
    "tertiaryPaletteKeyColor": "B060C5", "neutralPaletteKeyColor": "7A76A0",
    "neutralVariantPaletteKeyColor": "7A70AB", "errorPaletteKeyColor": "D6566B",
    "primary_paletteKeyColor": "7C5FD8", "secondary_paletteKeyColor": "5B97D6",
    "tertiary_paletteKeyColor": "B060C5", "neutral_paletteKeyColor": "7A76A0",
    "neutral_variant_paletteKeyColor": "7A70AB",
    # ── терминальные цвета
    "term0": "1A1245", "term1": "FF8A9B", "term2": "8EE6B0", "term3": "F5D58A",
    "term4": "82BFFF", "term5": "D284E5", "term6": "7FE3E0", "term7": "E5E7F5",
    "term8": "5E5496", "term9": "FFA8B5", "term10": "A9F0C6", "term11": "FFE6A8",
    "term12": "A3D2FF", "term13": "E3A8F0", "term14": "A0F0EC", "term15": "FFFFFF",
    # ── именованные (Catppuccin-подобные) цвета, их читают приложения/виджеты
    "rosewater": "F5E0F7", "flamingo": "EBB0F7", "pink": "D284E5", "mauve": "A78BFA",
    "red": "FF8A9B", "maroon": "E5677A", "peach": "FFB38A", "yellow": "F5D58A",
    "green": "8EE6B0", "teal": "7FE3E0", "sky": "82BFFF", "sapphire": "6FB0F5",
    "blue": "8FA8FF", "lavender": "C9B8FF",
    "klink": "82BFFF", "klinkSelection": "82BFFF", "kvisited": "D284E5",
    "kvisitedSelection": "D284E5", "knegative": "FF8A9B", "knegativeSelection": "FF8A9B",
    "kneutral": "F5D58A", "kneutralSelection": "F5D58A", "kpositive": "8EE6B0",
    "kpositiveSelection": "8EE6B0",
    "text": "E5E7F5", "subtext1": "B3AADB", "subtext0": "9E94CD",
    "overlay2": "8A80BD", "overlay1": "7A70AB", "overlay0": "5E5496",
    "surface2": "3B3270", "surface1": "2E2270", "surface0": "241A5E",
    "base": "0E0A24", "mantle": "0A0719", "crust": "080517",
    "success": "8EE6B0", "onSuccess": "0A3A22", "successContainer": "1E5A3A",
    "onSuccessContainer": "C9F5DC",
}

# Ключи, которые обязаны быть (взяты из caelestia-cli: schemes/caelestia/default/dark.txt)
REQUIRED = """background onBackground surface surfaceDim surfaceBright surfaceContainerLowest
surfaceContainerLow surfaceContainer surfaceContainerHigh surfaceContainerHighest onSurface
surfaceVariant onSurfaceVariant outline outlineVariant inverseSurface inverseOnSurface shadow scrim
surfaceTint primary primaryDim onPrimary primaryContainer onPrimaryContainer inversePrimary
primaryFixed primaryFixedDim onPrimaryFixed onPrimaryFixedVariant secondary secondaryDim onSecondary
secondaryContainer onSecondaryContainer secondaryFixed secondaryFixedDim onSecondaryFixed
onSecondaryFixedVariant tertiary tertiaryDim onTertiary tertiaryContainer onTertiaryContainer
tertiaryFixed tertiaryFixedDim onTertiaryFixed onTertiaryFixedVariant error errorDim onError
errorContainer onErrorContainer text subtext1 subtext0 base mantle crust success onSuccess
successContainer onSuccessContainer""".split()

missing = [k for k in REQUIRED if k not in C]
if missing:
    raise SystemExit(f"в схеме не хватает ключей: {missing}")
for k, v in C.items():
    if len(v) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in v):
        raise SystemExit(f"плохой цвет {k}={v}")

out = {
    "name": "northling",
    "flavour": "midnight",
    "mode": "dark",
    "variant": "tonalspot",
    "colours": {k: v.lower() for k, v in C.items()},
}
dst = ROOT / "shell" / "caelestia" / "scheme.json"
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"записано: {dst.relative_to(ROOT)} ({len(C)} цветов)")
