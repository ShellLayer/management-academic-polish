import unittest
import sys
from copy import deepcopy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from academic_fact_gate import compare
from review_claims import compare_claims

def row(key, quote, **kwargs):
    r = dict(id=key, paragraph=1, quote=quote, actor="AI application",
        relation="association", outcome="innovation", scope="manufacturing firms",
        direction="positive", certainty="p<0.10", stage="observed",
        evidence="Table 2, model 1", statistics={"coefficient":"0.21", "p":"0.08"})
    r.update(kwargs)
    return r

class ClaimTests(unittest.TestCase):
    def test_safe_rewrite(self):
        b="AI正相关，表2模型1系数0.21，p=0.08。"
        a="表2模型1表明AI与创新正相关，系数0.21，p=0.08。"
        self.assertEqual(compare_claims([b],[a],[row("A",b)],[row("A",a)])["status"],"ANNOTATIONS_MATCH")
    def test_same_paragraph_swapped_coefficients(self):
        b="模型1 β=0.21；模型2 β=0.08"
        a="模型1 β=0.08；模型2 β=0.21"
        gate = compare([b], [a])
        self.assertTrue(gate["literal_match"])
        self.assertFalse(gate["passed"])
        self.assertIn("model_value", gate["review_flags"][0]["rules"])
        x = [row("A","模型1 β=0.21",statistics={"coefficient":"0.21"}),
             row("B","模型2 β=0.08",evidence="模型2",statistics={"coefficient":"0.08"})]
        y = [row("A","模型1 β=0.08",statistics={"coefficient":"0.08"}),
             row("B","模型2 β=0.21",evidence="模型2",statistics={"coefficient":"0.21"})]
        self.assertEqual(compare_claims([b],[a],x,y)["status"],"ANNOTATION_DELTA")
    def test_stage_change(self):
        b="企业计划试用该技术。"; a="企业已正式采用该技术。"
        self.assertEqual(compare_claims([b],[a],[row("A",b,stage="planned")],[row("A",a,stage="observed")])["status"],"ANNOTATION_DELTA")
    def test_p_threshold(self):
        b="p=0.08，在10%水平上显著"; a="p=0.08，在5%水平上显著"
        self.assertEqual(compare_claims([b],[a],[row("A",b)],[row("A",a,certainty="p<0.05")])["status"],"ANNOTATION_DELTA")
    def test_noncausal_to_causal(self):
        b="AI与创新相关"; a="AI导致创新"
        self.assertEqual(compare_claims([b],[a],[row("A",b)],[row("A",a,relation="causal")])["status"],"ANNOTATION_DELTA")
    def test_non_significant_to_positive(self):
        b="未发现显著关系"; a="发现正向显著关系"
        self.assertEqual(compare_claims([b],[a],[row("A",b,certainty="not_significant")],[row("A",a)])["status"],"ANNOTATION_DELTA")
    def test_missing_claim(self):
        self.assertEqual(compare_claims(["A"],["B"],[row("A","A")],[])["status"],"ANNOTATION_DELTA")
    def test_missing_anchor(self):
        self.assertEqual(compare_claims(["A"],["B"],[row("A","A")],[row("A","wrong")])["status"],"REVIEW_REQUIRED")
    def test_empty_ledger(self):
        self.assertEqual(compare_claims(["A"],["B"],[],[])["status"],"REVIEW_REQUIRED")
    def test_unknown(self):
        x=row("A","A",actor="unknown")
        self.assertEqual(compare_claims(["A"],["A"],[x],[x])["status"],"REVIEW_REQUIRED")
    def test_reorder(self):
        x=[row("A","句一",statistics={}),row("B","句二",paragraph=2,statistics={})]
        y=[row("A","句一",paragraph=2,statistics={}),row("B","句二",statistics={})]
        self.assertEqual(compare_claims(["句一","句二"],["句二","句一"],x,y)["status"],"ANNOTATIONS_MATCH")
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            compare_claims(["A"],["A"],[row("A","A")]*2,[row("A","A")])
    def test_attribution_swap(self):
        x=row("A","学者甲认为",evidence="甲2024")
        y=row("A","学者乙认为",evidence="乙2024")
        self.assertEqual(compare_claims(["学者甲认为"],["学者乙认为"],[x],[y])["status"],"ANNOTATION_DELTA")

if __name__ == "__main__":
    unittest.main()
