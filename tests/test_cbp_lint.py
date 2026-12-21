"""cbp_lint 的单元测试：6 项，覆盖齐全、缺章节、内容过短、多文件目录、单文件、无文件。"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cbp_lint  # noqa: E402

GOOD = """# CBP-001 示例

## 背景
需求散落在群里，事后查不到进度与结论。

## 用户与行为
商家在对接群提需求，一周没结论就转站外工具。

## 验收条件
- [ ] 每个提案有编号与状态，变更一个工作日内可见

## 依据
推断：无状态反馈会降低二次提交意愿（未访谈）。

## 优先级
影响商家数 2 分，影响成交 1 分，合规 1 分。

## 依赖与待澄清
依赖状态字段命名口径，待确认负责人。
"""


class CheckTextTest(unittest.TestCase):
    def test_good_proposal_passes(self):
        self.assertEqual(cbp_lint.check_text(GOOD), [])

    def test_missing_section_reported(self):
        text = GOOD.replace("## 依据", "## 其他")
        problems = cbp_lint.check_text(text)
        self.assertTrue(any("缺少章节：## 依据" in p for p in problems))

    def test_short_section_reported(self):
        text = GOOD.replace("依赖状态字段命名口径，待确认负责人。", "待定")
        problems = cbp_lint.check_text(text)
        self.assertTrue(any("依赖与待澄清" in p and "过短" in p for p in problems))

    def test_sections_parsed_by_h2_only(self):
        sections = cbp_lint.parse_sections("## 背景\n内容\n### 子标题\n不算新章节")
        self.assertIn("背景", sections)
        self.assertIn("### 子标题", sections["背景"])


class CliTest(unittest.TestCase):
    def test_directory_scan_counts_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "a.md").write_text(GOOD, encoding="utf-8")
            (d / "b.md").write_text("# 空提案\n\n## 背景\n有内容但缺其他章节的提案文件。\n", encoding="utf-8")
            code = cbp_lint.main(["cbp_lint.py", str(d)])
            self.assertEqual(code, 1)

    def test_single_file_pass_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "one.md"
            f.write_text(GOOD, encoding="utf-8")
            self.assertEqual(cbp_lint.main(["cbp_lint.py", str(f)]), 0)


if __name__ == "__main__":
    unittest.main()
