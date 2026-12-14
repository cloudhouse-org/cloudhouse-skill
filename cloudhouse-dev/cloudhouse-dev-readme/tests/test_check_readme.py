from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "check_readme.py"
SPEC = importlib.util.spec_from_file_location("check_readme", SCRIPT_PATH)
assert SPEC and SPEC.loader
checker = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = checker
SPEC.loader.exec_module(checker)


class CheckReadmeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / ".git").mkdir()
        (self.root / "docs").mkdir()
        (self.root / "docs" / "guide.md").write_text(
            "# Guide\n\n## Usage\n\nUse the package.\n", encoding="utf-8"
        )
        (self.root / "LICENSE").write_text("MIT\n", encoding="utf-8")
        (self.root / "package.json").write_text(
            json.dumps({"name": "example", "description": "A tiny example package for tests."}),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_readme(self, content: str, name: str = "README.md") -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def codes(self, path: Path, repo_type: str = "code") -> list[str]:
        diagnostics, _ = checker.check_readme(path, self.root, repo_type)
        return [item.code for item in diagnostics]

    def valid_readme(self) -> str:
        return """# Example _(example)_

[![build](https://example.com/build.svg)](https://example.com/build)

A tiny example package for tests.

**项目状态：** 活跃维护。

**文档：** [Guide](docs/guide.md#usage)

## 安装

```sh
npm install
```

## 使用

```js
import { run } from "example";
run();
```

## 贡献

Ask in Issues and submit pull requests.

## 许可证

[MIT](LICENSE) © Example
"""

    def test_valid_code_readme(self) -> None:
        path = self.write_readme(self.valid_readme())
        diagnostics, metadata = checker.check_readme(path, self.root, "code")
        self.assertEqual([], diagnostics)
        self.assertEqual("code", metadata["repo_type"])

    def test_docs_repo_can_omit_install_and_usage(self) -> None:
        content = """# Example Docs

A tiny example package for tests.

## 贡献

Ask in Issues.

## 许可证

[MIT](LICENSE) © Example
"""
        path = self.write_readme(content)
        self.assertEqual([], self.codes(path, repo_type="docs"))

    def test_code_repo_requires_install_and_usage(self) -> None:
        content = """# Example Docs

A tiny example package for tests.

## 贡献

Ask in Issues.

## 许可证

[MIT](LICENSE) © Example
"""
        path = self.write_readme(content)
        codes = self.codes(path)
        self.assertIn("required-section-missing", codes)
        self.assertEqual(2, codes.count("required-section-missing"))

    def test_broken_local_link_and_anchor(self) -> None:
        content = self.valid_readme().replace(
            "[Guide](docs/guide.md#usage)", "[Guide](docs/missing.md#usage)"
        )
        path = self.write_readme(content)
        self.assertIn("broken-local-link", self.codes(path))

        content = self.valid_readme().replace(
            "[Guide](docs/guide.md#usage)", "[Guide](docs/guide.md#missing)"
        )
        path = self.write_readme(content)
        self.assertIn("broken-anchor", self.codes(path))

    def test_short_description_mismatch_and_length(self) -> None:
        content = self.valid_readme().replace(
            "A tiny example package for tests.", "Different description."
        )
        path = self.write_readme(content)
        self.assertIn("description-mismatch", self.codes(path))

        content = self.valid_readme().replace(
            "A tiny example package for tests.", "x" * 120
        )
        path = self.write_readme(content)
        self.assertIn("short-description-length", self.codes(path))

    def test_section_order_and_license_last(self) -> None:
        content = self.valid_readme().replace(
            "## 安装\n\n```sh\nnpm install\n```",
            "## 安装\n\n```sh\nnpm install\n```\n\n## 许可证\n\n[MIT](LICENSE) © Example",
        )
        path = self.write_readme(content)
        codes = self.codes(path)
        self.assertIn("section-order", codes)
        self.assertIn("license-not-last", codes)

    def test_security_can_follow_usage(self) -> None:
        content = self.valid_readme().replace(
            "## 贡献", "## 安全\n\nReport vulnerabilities privately.\n\n## 贡献"
        )
        path = self.write_readme(content)
        self.assertEqual([], self.codes(path))

    def test_unclosed_code_fence_and_placeholder(self) -> None:
        content = self.valid_readme() + "\n```sh\nnpm install"
        path = self.write_readme(content)
        self.assertIn("unclosed-code-fence", self.codes(path))

        content = self.valid_readme().replace("Ask in Issues", "Ask in TODO")
        path = self.write_readme(content)
        self.assertIn("placeholder", self.codes(path))

    def test_toc_required_at_100_lines(self) -> None:
        content = self.valid_readme() + "\n" + ("line\n" * 100)
        path = self.write_readme(content)
        self.assertIn("toc-required", self.codes(path))

    def test_valid_toc_and_missing_toc_section(self) -> None:
        content = self.valid_readme().replace(
            "## 安装",
            "## 目录\n\n- [安装](#安装)\n- [使用](#使用)\n"
            "- [贡献](#贡献)\n- [许可证](#许可证)\n\n## 安装",
        )
        content += "\n" * 100
        path = self.write_readme(content)
        self.assertEqual([], self.codes(path))

        content = content.replace("- [使用](#使用)\n", "")
        path = self.write_readme(content)
        self.assertIn("toc-missing-section", self.codes(path))

    def test_filename_and_multiline_short_description(self) -> None:
        path = self.write_readme(self.valid_readme(), name="readme.md")
        self.assertIn("filename", self.codes(path))

        content = self.valid_readme().replace(
            "A tiny example package for tests.\n\n**项目状态：**",
            "A tiny example package for tests.\n**项目状态：**",
        )
        path = self.write_readme(content)
        self.assertIn("short-description-multiline", self.codes(path))

    def test_json_output_and_exit_codes(self) -> None:
        path = self.write_readme(self.valid_readme())
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = checker.main([str(path), "--repo-root", str(self.root), "--format", "json"])
        self.assertEqual(0, code)
        self.assertEqual(0, json.loads(stdout.getvalue())["summary"].get("error", 0))

        path = self.write_readme(self.valid_readme().replace("Ask in Issues", "Ask in TODO"))
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = checker.main([str(path), "--repo-root", str(self.root), "--strict"])
        self.assertEqual(1, code)


if __name__ == "__main__":
    unittest.main()
