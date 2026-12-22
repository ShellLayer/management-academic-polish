"""Invented fixtures only. No research records are required."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from academic_fact_gate import compare
from review_claims import compare_claims


class CueTests(unittest.TestCase):
    def flag(self, left, right, rule):
        result = compare([left], [right])
        self.assertFalse(result["passed"])
        self.assertIn(rule, result["review_flags"][0]["rules"])

    def test_order(self):
        self.flag("A、B分别为8、4", "A、B分别为4、8", "ordered_values")
        self.flag("M与N依次为2和7", "N与M依次为2和7", "ordered_variables")

    def test_groups(self):
        self.flag("甲组显著，乙组不显著。", "乙组显著，甲组不显著。", "group_result")

    def test_planned_work(self):
        self.flag("计划招募志愿者", "已招募志愿者", "project_stage")

    def test_attribution(self):
        self.flag("被访者说“尚早”", "作者说“尚早”", "quote_source")

    def test_method_extension(self):
        self.flag("采用分层模型估计均值。比较趋势。", "采用分层模型估计均值并比较趋势。", "method_task")

    def test_method_question(self):
        self.flag("如何衡量需求？", "衡量需求。", "question_task")

    def test_scope(self):
        self.flag("全体读者", "部分读者", "population_scope")

    def test_negation(self):
        self.flag("未检出差异", "检出差异", "negation")

    def test_qualification(self):
        self.flag("可能改变选择并影响满意度", "改变选择并可能影响满意度", "qualified_action")

    def test_direction(self):
        self.flag("降低耗时", "增加耗时", "direction")

    def test_quantity(self):
        self.assertFalse(compare(["十二轮"], ["二十轮"])["passed"])
        self.assertTrue(compare(["十二轮"], ["12轮"])["passed"])
        self.assertTrue(compare(["约有 48 名"], ["48名左右"])["passed"])
        self.assertFalse(compare(["约48名"], ["48名"])["passed"])
        self.assertFalse(compare(["两套"], ["2套"], ["两套"])["passed"])

    def test_hypothesis_and_citation(self):
        self.assertTrue(compare(["支持H9b。"], ["假设H9b获得支持。"])["passed"])
        self.assertFalse(compare(["支持H9b。"], ["支持H9c。"])["passed"])
        self.assertTrue(compare(["本研究参照王五（2017）"], ["参照王五（2017）"])["passed"])
        self.assertFalse(compare(["参照王五（2017）"], ["参照宋六（2017）"])["passed"])

    def test_not_a_semantic_proof(self):
        self.assertTrue(compare(["先访甲后访乙"], ["先访乙后访甲"])["passed"])


class LedgerTests(unittest.TestCase):
    def sample(self, text="表6中K和R分别为7、9", pos=1):
        return dict(id="k", paragraph=1, quote=text, actor="K", relation="count",
                    outcome="visits", scope="annual", direction="positive",
                    certainty="reported", stage="reported", evidence="Table 6",
                    statistics={"n": "7"},
                    binding={"source":"表6", "variable":"K", "statistic":"n", "position":pos})

    def check(self, first, last):
        return compare_claims([first["quote"]], [last["quote"]], [first], [last])

    def test_correct(self):
        self.assertEqual(self.check(self.sample(), self.sample())["status"], "ANNOTATIONS_MATCH")

    def test_copied_statistics(self):
        report = self.check(self.sample(), self.sample("表6中K和R分别为9、7"))
        self.assertEqual(report["status"], "REVIEW_REQUIRED")
        self.assertIn("value_position_mismatch", [v["issue"] for v in report["after_annotation_issues"]])

    def test_no_locator(self):
        a, b = self.sample(), self.sample("表6中K和R分别为9、7")
        del a["binding"], b["binding"]
        self.assertEqual(self.check(a,b)["status"], "REVIEW_REQUIRED")

    def test_unanchored_value(self):
        for text in ["表6中K和R分别为17、9", "表6中K和R分别为-7、9"]:
            self.assertIn("value_not_in_quote", [r["issue"] for r in self.check(self.sample(),self.sample(text))["after_annotation_issues"]])

    def test_ambiguous_anchor(self):
        a = self.sample()
        q = a["quote"]
        r = compare_claims([q], [q + "。" + q], [a], [a])
        self.assertEqual(r["status"], "REVIEW_REQUIRED")

    def test_missing_source(self):
        self.assertEqual(self.check(self.sample(),self.sample("K和R分别为7、9"))["status"], "REVIEW_REQUIRED")

    def test_outside_list(self):
        self.assertEqual(self.check(self.sample(), self.sample(pos=3))["status"], "REVIEW_REQUIRED")

    def test_additional_fields(self):
        a, b = self.sample(), self.sample()
        a["speech_act"], b["speech_act"] = "question", "conclusion"
        self.assertEqual(self.check(a,b)["status"], "ANNOTATION_DELTA")


if __name__ == "__main__":
    unittest.main()
