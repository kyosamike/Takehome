import os
import re
from collections import Counter


class TextAnalyzer:
    """Handles parsing, file operations, and statistical calculations for text files."""

    def __init__(self, filepath):
        self.filepath = filepath
        self.lines_count = 0
        self.words_count = 0
        self.chars_count = 0
        self.word_frequencies = Counter()

        # Execute analysis upon object initialization
        self._analyze_file()

    def _analyze_file(self):
        """Internal processor that reads the target file and calculates text metrics."""
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"The file path '{self.filepath}' could not be located.")

        with open(self.filepath, 'r', encoding='utf-8') as file:
            for line in file:
                self.lines_count += 1
                self.chars_count += len(line)

                # Clean and break down the string into raw words
                # re.findall ensures we grab words while ignoring punctuation tags (e.g., commas, periods)
                words = re.findall(r'\b\w+\b', line.lower())
                self.words_count += len(words)

                # Bulk update word frequency tracker list
                self.word_frequencies.update(words)

    def display_metrics(self):
        """Outputs a clean statistical report to the terminal layout."""
        print("\n" + "=" * 40)
        print(f"📊 TEXT FILE METRICS REPORT: {os.path.basename(self.filepath)}")
        print("=" * 40)
        print(f"🔹 Total Lines      : {self.lines_count:,}")
        print(f"🔹 Total Words      : {self.words_count:,}")
        print(f"🔹 Total Characters : {self.chars_count:,}")
        print("-" * 40)

        # Pull top 5 elements from our counter map tracking structure
        print("🔝 5 MOST COMMON WORDS:")
        top_five = self.word_frequencies.most_common(5)

        if not top_five:
            print("   (No trackable words found inside document matrix)")
        for index, (word, frequency) in enumerate(top_five, 1):
            print(f"   {index}. '{word}' ➡️ seen {frequency} times")

        print("=" * 40 + "\n")

    def display_full_frequency(self):
        """Optional utility to inspect all counted occurrences alphabetically."""
        print("🔤 COMPREHENSIVE ALPHABETICAL WORD INDEX FREQUENCY:")
        for word in sorted(self.word_frequencies.keys()):
            print(f"  • {word}: {self.word_frequencies[word]}")


# =====================================================================
# OPERATION ENVIRONMENT & EXECUTION SETUP
# =====================================================================
if __name__ == "__main__":
    # Create a quick mock sample text file automatically for test verification
    sample_filename = "sample_document.txt"
    mock_content = """Hello World! This is a simple python file processing test script.
Python is great for data extraction tasks. This program utilizes dictionaries and regular
expressions to count words, lines, characters, and word frequency arrays.
Testing... One, Two, Three. Testing Python scripts should be straightforward!"""

    with open(sample_filename, 'w', encoding='utf-8') as mock_file:
        mock_file.write(mock_content)

    try:
        # Run the tracking engine program
        analyzer = TextAnalyzer(sample_filename)
        analyzer.display_metrics()

    except Exception as err:
        print(f"❌ Application Error: {err}")

    finally:
        # Clean up created file asset after simulation run loops close out
        if os.path.exists(sample_filename):
            os.remove(sample_filename)