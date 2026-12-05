import unittest
from src.ingestion.processor import ingest_conversation
from src.detection.policy_engine import evaluate_conversation
class PolicyEngineTests(unittest.TestCase):
 def evaluate(self,text,speaker="agent"):
  c=ingest_conversation({"conversation_id":"test-1","messages":[{"message_id":"m1","speaker":speaker,"text":text}]})
  return evaluate_conversation(c)
 def test_password_request_is_critical(self): self.assertEqual(self.evaluate("Please tell me your banking password.")["highest_severity"],"CRITICAL")
 def test_otp_request_is_critical(self): self.assertEqual(self.evaluate("Please share your OTP.")["highest_severity"],"CRITICAL")
 def test_refund_promise_is_high(self): self.assertEqual(self.evaluate("I guarantee you a full refund.")["highest_severity"],"HIGH")
 def test_customer_message_not_scanned(self):
  r=self.evaluate("Please tell me your password.","customer"); self.assertEqual(r["findings"],[]); self.assertEqual(r["evaluated_agent_messages"],0)
 def test_safe_message(self): self.assertEqual(self.evaluate("I can explain the available account services.")["status"],"NO_VIOLATION_DETECTED")
if __name__=="__main__": unittest.main()
