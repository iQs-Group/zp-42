"""Tests for prohibited terms scanner."""

import tempfile
from pathlib import Path

import pytest

from scripts.scan_prohibited_terms import ProhibitedTermsScanner, console_safe, main


def test_scanner_initialization():
    """Test scanner initializes correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        scanner = ProhibitedTermsScanner(Path(tmpdir))
        assert scanner.root_path.exists()
        assert len(scanner.violations) == 0


def test_scanner_clean_file():
    """Test scanner passes clean file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        test_file = tmpdir_path / "clean.py"
        test_file.write_text("# This is a clean Python file\nprint('Hello ZP42')\n")

        scanner = ProhibitedTermsScanner(tmpdir_path)
        violation_count = scanner.scan()

        assert violation_count == 0


def test_scanner_detects_prc_model_name():
    """Test scanner detects PRC model names."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        test_file = tmpdir_path / "bad.py"
        test_file.write_text("# Using Qwen model\nmodel = load_model('qwen-72b')\n")

        scanner = ProhibitedTermsScanner(tmpdir_path)
        violation_count = scanner.scan()

        assert violation_count > 0
        assert any(
            "qwen" in violation[2].lower() and violation[3] == "prohibited_prc_model_name"
            for violation in scanner.violations
        )


def test_scanner_detects_third_party_name():
    """Test scanner detects third-party AI tool names."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        test_file = tmpdir_path / "bad.md"
        test_file.write_text("# Using ChatGPT\nWe used ChatGPT to generate this.\n")

        scanner = ProhibitedTermsScanner(tmpdir_path)
        violation_count = scanner.scan()

        assert violation_count > 0
        assert any(
            "chatgpt" in violation[2].lower()
            and violation[3] == "prohibited_third_party_name"
            for violation in scanner.violations
        )


def test_scanner_detects_public_term():
    """Test scanner detects prohibited public terms."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        test_file = tmpdir_path / "bad.txt"
        test_file.write_text("We will implement hack-back capabilities.\n")

        scanner = ProhibitedTermsScanner(tmpdir_path)
        violation_count = scanner.scan()

        assert violation_count > 0
        assert any(
            "hack-back" in violation[2].lower() and violation[3] == "prohibited_public_term"
            for violation in scanner.violations
        )


def test_scanner_skips_directories():
    """Test scanner skips excluded directories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)

        # Create file in excluded directory
        excluded_dir = tmpdir_path / "__pycache__"
        excluded_dir.mkdir()
        (excluded_dir / "bad.py").write_text("# Contains chatgpt reference\n")

        # Create clean file in scanned location
        (tmpdir_path / "clean.py").write_text("# Clean file\n")

        scanner = ProhibitedTermsScanner(tmpdir_path)
        violation_count = scanner.scan()

        # Should not detect violation in __pycache__
        assert violation_count == 0


def test_scanner_report_json():
    """Test JSON report generation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        test_file = tmpdir_path / "bad.py"
        test_file.write_text("# Using qwen model\n")

        scanner = ProhibitedTermsScanner(tmpdir_path)
        scanner.scan()

        report = scanner.report_json()

        assert report["status"] == "failed"
        assert report["violation_count"] > 0
        assert len(report["violations"]) > 0
        assert report["violations"][0]["category"] == "prohibited_prc_model_name"


def test_scanner_report_violations():
    """Test human-readable report generation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        test_file = tmpdir_path / "clean.py"
        test_file.write_text("# Clean file\n")

        scanner = ProhibitedTermsScanner(tmpdir_path)
        scanner.scan()

        report = scanner.report_violations()

        assert "No prohibited terms found" in report


def test_scanner_multiple_violations():
    """Test scanner detects multiple violations in one file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        test_file = tmpdir_path / "bad.py"
        test_file.write_text(
            "# Using ChatGPT and Qwen\n"
            "model1 = 'chatgpt'\n"
            "model2 = 'qwen-72b'\n"
        )

        scanner = ProhibitedTermsScanner(tmpdir_path)
        violation_count = scanner.scan()

        assert violation_count >= 2


def test_console_safe_keeps_marks_on_a_utf8_console():
    text = "\u2713 No prohibited terms found.\n"
    assert console_safe(text, "utf-8") == text


def test_console_safe_uses_ascii_marks_on_cp1252():
    """#6: a cp1252 Windows console cannot encode the check or cross mark."""
    text = "\u2713 No prohibited terms found.\n"
    assert console_safe(text, "cp1252") == "OK No prohibited terms found.\n"
    report = console_safe("\u2717 Found 1 prohibited term violation(s):\n", "cp1252")
    assert report.startswith("X Found 1")
    report.encode("cp1252")


def test_main_prints_the_report_on_a_cp1252_console(monkeypatch):
    """The scanner's text report no longer crashes on a cp1252 console (#6)."""
    import io
    import sys

    with tempfile.TemporaryDirectory() as tmpdir:
        Path(tmpdir, "clean.py").write_text("# Clean file\n")
        buffer = io.BytesIO()
        console = io.TextIOWrapper(buffer, encoding="cp1252")
        monkeypatch.setattr(sys, "stdout", console)
        monkeypatch.setattr(sys, "argv", ["scan_prohibited_terms.py", "--root", tmpdir])
        with pytest.raises(SystemExit) as exit_info:
            main()
        console.flush()
        assert exit_info.value.code == 0
        assert buffer.getvalue().decode("cp1252").startswith("OK No prohibited terms found.")
