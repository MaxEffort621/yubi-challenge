import unittest
from src.ingestion.processor import ingest_conversation
from src.detection.policy_engine import evaluate_conversation
from src.verification.invariants import InvariantViolation,verify_evaluation
class InvariantTests(unittest.TestCase):
 def setUp(self):
  self.c=ingest_conversation({"conversation_id":"inv-1","messages":[{"message_id":"m1","speaker":"agent","text":"Please tell me your password."}]}); self.r=evaluate_conversation(self.c)
 def test_valid_result(self): self.assertTrue(verify_evaluation(self.c,self.r)["verified"])
 def test_critical_cannot_be_downgraded(self):
  bad=dict(self.r); bad["highest_severity"]="HIGH"
  with self.assertRaises(InvariantViolation): verify_evaluation(self.c,bad)
 def test_findings_cannot_be_reported_safe(self):
  bad=dict(self.r); bad["status"]="NO_VIOLATION_DETECTED"
  with self.assertRaises(InvariantViolation): verify_evaluation(self.c,bad)
 def test_agent_message_count_checked(self):
  bad=dict(self.r); bad["evaluated_agent_messages"]=0
  with self.assertRaises(InvariantViolation): verify_evaluation(self.c,bad)
if __name__=="__main__": unittest.main()
