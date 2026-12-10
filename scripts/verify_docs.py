"""检查设计文档，不替代应用、数据库或业务验收。"""

from __future__ import annotations

import argparse
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "README.md",
    "AGENTS.md",
    "docs/01-项目总体规划/PROJECT-OVERVIEW.md",
    "docs/02-业务总体设计/BUSINESS-ARCHITECTURE.md",
    "docs/02-业务总体设计/DECISION-RECORDS.md",
    "docs/03-核心业务中心PRD/TRADE-001-交易中心PRD.md",
    "docs/03-核心业务中心PRD/ORDER-001-订单中心PRD.md",
    "docs/03-核心业务中心PRD/INVENTORY-001-库存中心PRD.md",
    "docs/03-核心业务中心PRD/PAYMENT-001-支付中心PRD.md",
    "docs/03-核心业务中心PRD/FULFILLMENT-001-履约中心PRD.md",
    "docs/03-核心业务中心PRD/AFTERSALE-001-售后中心PRD.md",
    "docs/03-核心业务中心PRD/SETTLEMENT-001-结算中心PRD.md",
    "docs/04-领域模型/CORE-ENTITY-RELATIONSHIPS.md",
    "docs/04-领域模型/ORDER-STATE-MACHINE.md",
    "docs/04-领域模型/INVENTORY-STATE-MACHINE.md",
    "docs/05-数据库设计/DATABASE-OVERVIEW.md",
    "docs/05-数据库设计/TABLE-DESIGN.md",
)
PLANNING_FILES = tuple(
    path for path in REQUIRED_FILES
    if "/03-" in path and "TRADE-001" not in path and "ORDER-001" not in path and "INVENTORY-001" not in path
) + (
    "docs/04-领域模型/CORE-ENTITY-RELATIONSHIPS.md",
    "docs/04-领域模型/ORDER-STATE-MACHINE.md",
    "docs/04-领域模型/INVENTORY-STATE-MACHINE.md",
    "docs/05-数据库设计/DATABASE-OVERVIEW.md",
    "docs/05-数据库设计/TABLE-DESIGN.md",
)
LINK_PATTERN = re.compile(r"!?\[[^\]\n]*\]\(([^\s)]+)(?:\s+[^)]*)?\)")
MARKERS = {
    "README.md": ("DEC-BIZ-001", "平台自营 + 第三方多商家", "verify_docs.py"),
    "AGENTS.md": ("DEC-BIZ-001", "reserved", "allocated", "不得静默覆盖"),
    "docs/01-项目总体规划/PROJECT-OVERVIEW.md": ("DEC-01", "INV-10", "第十五部分"),
    "docs/02-业务总体设计/BUSINESS-ARCHITECTURE.md": ("EVT-012", "BA-010", "DEC-BIZ-012"),
    "docs/02-业务总体设计/DECISION-RECORDS.md": ("DEC-BIZ-001", "已确认 / 生效", "BA-020"),
    "docs/03-核心业务中心PRD/TRADE-001-交易中心PRD.md": (
        "TRADE-G-001", "TRADE-F-001", "COMPENSATION_FAILED", "TRADE-AT-015", "DEC-TRADE-001", "Saga", "Outbox",
    ),
    "docs/03-核心业务中心PRD/ORDER-001-订单中心PRD.md": (
        "ORDER-G-001", "PARTIALLY_SHIPPED", "PARTIALLY_COMPLETED", "DEC-ORDER-010", "ORDER-AT-018",
    ),
    "docs/03-核心业务中心PRD/INVENTORY-001-库存中心PRD.md": (
        "INV-G-001", "DEC-INV-001", "INV-AT-016", "stock_reservation", "Outbox",
    ),
}


def local_links(text: str) -> list[str]:
    """提取代码块之外的本地文件链接。"""
    prose = re.sub(r"^```[^\n]*\n.*?^```\s*$", "", text, flags=re.MULTILINE | re.DOTALL)
    result = []
    for target in LINK_PATTERN.findall(prose):
        parsed = urlsplit(target)
        if not parsed.scheme and not parsed.netloc and parsed.path:
            result.append(unquote(parsed.path))
    return result


def verify(root: Path) -> tuple[list[str], int, int]:
    errors: list[str] = []
    contents: dict[str, str] = {}
    link_count = 0
    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"缺少必备文档：{relative}")
    for path in sorted(root.rglob("*.md")):
        if any(part in {"node_modules", ".git", "target", "dist"} for part in path.relative_to(root).parts):
            continue
        relative = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError) as exc:
            errors.append(f"无法读取 {relative}：{exc}")
            continue
        contents[relative] = text
        if not text.strip():
            errors.append(f"空文档：{relative}")
        for target in local_links(text):
            link_count += 1
            destination = (path.parent / target).resolve()
            try:
                destination.relative_to(root)
            except ValueError:
                errors.append(f"链接越出项目：{relative} -> {target}")
                continue
            if not destination.exists():
                errors.append(f"断链：{relative} -> {target}")
    for relative, markers in MARKERS.items():
        text = contents.get(relative, "")
        for marker in markers:
            if marker not in text:
                errors.append(f"{relative} 缺少基线锚点：{marker}")
    for relative in PLANNING_FILES:
        text = contents.get(relative, "")
        for marker in ("状态：规划中", "依赖", "计划"):
            if marker not in text:
                errors.append(f"{relative} 占位文档缺少：{marker}")
    return errors, len(contents), link_count


class VerifierTests(unittest.TestCase):
    def test_local_links_decode_and_ignore_external(self) -> None:
        text = "[文档](docs/%E6%B5%8B%E8%AF%95.md#section) [web](https://example.com) [anchor](#local)"
        self.assertEqual(local_links(text), ["docs/测试.md"])

    def test_code_examples_are_not_links(self) -> None:
        self.assertEqual(local_links("```text\n[示例](missing.md)\n```\n[真实](README.md)"), ["README.md"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="运行检查器自身单元测试")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(VerifierTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    errors, file_count, link_count = verify(ROOT)
    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    if errors:
        print(f"文档检查失败：{len(errors)} 项", file=sys.stderr)
        return 1
    print(f"PASS: {file_count} 篇文档，{link_count} 条本地文件链接")
    print("检查范围：链接、必备文档与基线锚点；不证明应用或业务已完成。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
