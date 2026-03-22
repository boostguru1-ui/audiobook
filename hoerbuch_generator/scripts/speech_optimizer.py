import re


class SpeechOptimizer:
    def __init__(self, enable_logging: bool = True):
        self.enable_logging = enable_logging

        # Konnektoren = natürliche Bruchstellen
        self.connectors = [
            "obwohl", "weil", "doch", "denn", "während",
            "aber", "jedoch", "sodass", "weshalb", "wenn", "dann", "oder"
        ]

    def _log(self, message: str):
        if self.enable_logging:
            print(f"[SpeechOptimizer] {message}")

    def split_sentences(self, text: str):
        # einfache Satztrennung
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def word_count(self, sentence: str) -> int:
        return len(sentence.split())

    def split_by_connector(self, sentence: str):
        for connector in self.connectors:
            pattern = rf"\b{connector}\b"
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                idx = match.start()
                part1 = sentence[:idx].strip(", ")
                part2 = sentence[idx:].strip(", ")

                if len(part1.split()) > 3 and len(part2.split()) > 3:
                    self._log(f"Split by connector '{connector}'")
                    return [part1 + ".", part2]

        return [sentence]

    def split_by_comma(self, sentence: str):
        parts = sentence.split(",")
        if len(parts) >= 3:
            self._log("Split by commas")
            return [p.strip().capitalize() + "." for p in parts if p.strip()]
        return [sentence]

    def split_long_sentence(self, sentence: str):
        # 1. Konnektor
        parts = self.split_by_connector(sentence)
        if len(parts) > 1:
            return parts

        # 2. Komma
        parts = self.split_by_comma(sentence)
        if len(parts) > 1:
            return parts

        # 3. Fallback (Mitte)
        words = sentence.split()
        if len(words) > 20:
            self._log("Fallback split")
            mid = len(words) // 2
            return [
                " ".join(words[:mid]) + ".",
                " ".join(words[mid:])
            ]

        return [sentence]

    def break_lists(self, sentence: str):
        # erkennt einfache Listen: X, Y und Z
        if "," in sentence and " und " in sentence:
            parts = re.split(r",|\bund\b", sentence)
            parts = [p.strip() for p in parts if p.strip()]

            if len(parts) >= 3:
                self._log("Breaking list")
                result = []
                for i, p in enumerate(parts):
                    if i == len(parts) - 1:
                        result.append("Und " + p + ".")
                    else:
                        result.append(p.capitalize() + ".")
                return result

        return [sentence]

    def optimize(self, text: str) -> str:
        sentences = self.split_sentences(text)
        optimized = []

        for sentence in sentences:
            if self.word_count(sentence) > 18:
                parts = self.split_long_sentence(sentence)
            else:
                parts = [sentence]

            final_parts = []
            for part in parts:
                broken = self.break_lists(part)
                final_parts.extend(broken)

            optimized.extend(final_parts)

        result = "\n".join([s.strip() for s in optimized if s.strip()])

        if self.enable_logging:
            print("\n--- SPEECH OPTIMIZED ---")
            print(result)
            print("------------------------\n")

        return result