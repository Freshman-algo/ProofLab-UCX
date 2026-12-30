import unittest
from validate_proof import validate
def sample():
    return {"objective":"fixture","environment":"mock","version":"v1","builder":"a",
            "criteria":[{"id":"C1","expected":"one","actual":"one","status":"pass","evidence":"mock.log"}],
            "review_required":True,"review":{"reviewer":"b","status":"accept","evidence":"review.md"},"irreversible":False}
class TestProof(unittest.TestCase):
    def test_ready(self): self.assertEqual(validate(sample()),[])
    def test_failed(self):
        r=sample(); r["criteria"][0]["status"]="fail"; self.assertTrue(validate(r))
    def test_not_run(self):
        r=sample(); r["criteria"][0]["status"]="not-run"; self.assertTrue(validate(r))
    def test_missing_evidence(self):
        r=sample(); del r["criteria"][0]["evidence"]; self.assertTrue(validate(r))
    def test_duplicate(self):
        r=sample(); r["criteria"].append(r["criteria"][0].copy()); self.assertTrue(validate(r))
    def test_self_review(self):
        r=sample(); r["review"]["reviewer"]=" A "; self.assertTrue(validate(r))
    def test_irreversible_missing_approval(self):
        r=sample(); r["irreversible"]=True; self.assertTrue(validate(r))
    def test_irreversible_record(self):
        r=sample(); r["irreversible"]=True; r["approval"]={"scope":"mock","evidence":"approval record"}; self.assertEqual(validate(r),[])
    def test_missing_flag(self):
        r=sample(); del r["irreversible"]; self.assertTrue(validate(r))
    def test_malformed(self): self.assertTrue(validate([]))
if __name__ == "__main__": unittest.main()
