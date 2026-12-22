import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from academic_fact_gate import compare

class GateTests(unittest.TestCase):
    def same(self, a,b,terms=()):
        self.assertTrue(compare(a,b,terms)["passed"])
    def diff(self, a,b,terms=()):
        self.assertFalse(compare(a,b,terms)["passed"])
    def test_valid_rewrite(self):
        self.same(["结果显示，变量A系数为-0.12（p=0.083），样本有1,500家。"],
                  ["变量A的估计系数是-0.12（p=0.083）。样本包含1,500家。"])
    def test_leading_decimal(self): self.diff(["p=.083"],["p=083"])
    def test_sign(self): self.diff(["β=-0.12"],["β=0.12"])
    def test_p_value(self): self.diff(["p=0.083"],["p=0.0083"])
    def test_sample(self): self.diff(["样本1500家"],["样本150家"])
    def test_citation_change(self): self.diff(["已有研究[12]"],["已有研究[13]"])
    def test_citation_author(self): self.diff(["张三（2022）指出"],["李四（2022）指出"])
    def test_number_added(self): self.diff(["存在关联"],["存在10%的关联"])
    def test_year(self): self.diff(["2014—2024年"],["2014—2023年"])
    def test_label(self): self.diff(["见表2、模型3"],["见表3、模型2"])
    def test_unit(self): self.diff(["增加2个百分点"],["增加2%"])
    def test_range(self): self.diff(["95% CI [-0.2, 0.1]"],["95% CI [0.2, 0.1]"])
    def test_project(self): self.diff(["26BGL137"],["26BGL138"])
    def test_math(self): self.diff(["$x^2+1$"],["$x^2-1$"])
    def test_term(self): self.diff(["研发投入"],["研发产出"],["研发投入"])
    def test_cross_paragraph_swap(self): self.diff(["A=10","B=20"],["A=20","B=10"])
    def test_same_paragraph_semantics_are_not_proven(self):
        # Explicit limitation: manual evidence/meaning check must catch this.
        self.same(["AI与创新相关"],["AI导致创新"])
    def test_quote(self): self.diff(["政策称“开展试验”"],["政策称“完成试验”"])
    def test_format_normalization(self): self.same(["p = 0.083"],["p=0.083"])
    def test_paragraph_missing(self): self.diff(["无数字","另一句"],["无数字"])
    def test_duplicate_value_count(self): self.diff(["p=0.05，p=0.05"],["p=0.05"])

if __name__=="__main__": unittest.main()
