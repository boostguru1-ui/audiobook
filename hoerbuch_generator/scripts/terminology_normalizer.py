import re
from typing import List, Tuple


class TerminologyNormalizer:
    def __init__(self, enable_logging: bool = True):
        self.enable_logging = enable_logging

        # 🔴 PRIORITÄT 1: KOMPLEXE MUSTER (Reihenfolge entscheidend!)
        self.complex_patterns: List[Tuple[str, str]] = [
            # STATE
            (r"\bdes States\b", "des Zustands"),
            (r"\beines States\b", "eines Zustands"),
            (r"\bim State\b", "im Zustand"),
            (r"\bim States\b", "im Zustand"),
            (r"\bden State\b", "den Zustand"),
            (r"\bdem State\b", "dem Zustand"),
            (r"\bder State\b", "der Zustand"),
            (r"\bein State\b", "ein Zustand"),

            # SURVIVAL MODE
            (r"\bdes Survival Mode\b", "des Überlebensmodus"),
            (r"\bim Survival Mode\b", "im Überlebensmodus"),
            (r"\bden Survival Mode\b", "den Überlebensmodus"),
            (r"\bder Survival Mode\b", "der Überlebensmodus"),

            # CO-REGULATION
            (r"\bder Co-Regulation\b", "der Koregulation"),
            (r"\bdie Co-Regulation\b", "die Koregulation"),
        ]

        # 🔵 PRIORITÄT 2: MITTLERE MUSTER
        self.medium_patterns: List[Tuple[str, str]] = [
            (r"\bSurvival Mode\b", "Überlebensmodus"),
            (r"\bCo-Regulation\b", "Koregulation"),
        ]

        # 🟢 PRIORITÄT 3: BASISWÖRTER
        self.base_patterns: List[Tuple[str, str]] = [
            (r"\bState\b", "Zustand"),
        ]

        # 🟡 PHONETIC FIXES
        self.phonetic_patterns: List[Tuple[str, str]] = [
            (r"\bTanden\b", "Tandän"),
            (r"\bQi\b", "Tschi"),
            (r"\bQigong\b", "Tschi Gong"),
        ]

        # 🟣 FORMAT FIXES
        self.format_patterns: List[Tuple[str, str]] = [
            (r"\bPolyvagal-Theorie\b", "Polyvagal Theorie"),
            (r"\bembodied cognition\b", "verkörperte Kognition"),
        ]

    def _log(self, original: str, replaced: str):
        if self.enable_logging and original != replaced:
            print(f"[INFO] '{original}' → '{replaced}'")

    def _apply_patterns(self, text: str, patterns: List[Tuple[str, str]]) -> str:
        for pattern, replacement in patterns:
            new_text = re.sub(pattern, replacement, text)
            if new_text != text:
                self._log(pattern, replacement)
                text = new_text
        return text

    def normalize(self, text: str) -> str:
        original_text = text

        # Reihenfolge ist KRITISCH!
        text = self._apply_patterns(text, self.complex_patterns)
        text = self._apply_patterns(text, self.medium_patterns)
        text = self._apply_patterns(text, self.base_patterns)
        text = self._apply_patterns(text, self.phonetic_patterns)
        text = self._apply_patterns(text, self.format_patterns)

        if self.enable_logging:
            print("\n--- FINAL TEXT ---")
            print(text)
            print("------------------\n")

        return text