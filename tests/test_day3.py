import tempfile,unittest
from pathlib import Path
from src.ingestion.processor import ingest_conversation
from src.detection.context_engine import evaluate_context
from src.audit.logger import AuditLogger
from src.api.server import evaluate_payload

class Day3Tests(unittest.TestCase):
 def test_context_credential_flag(self):
  c=ingest_conversation({"conversation_id":"c1","messages":[
   {"message_id":"u1","speaker":"customer","text":"I forgot my password."},
   {"message_id":"a1","speaker":"agent","text":"I need your password to continue."}]})
  self.assertEqual(evaluate_context(c)[0]["severity"],"CRITICAL")
 def test_context_requires_customer_context(self):
  c=ingest_conversation({"conversation_id":"c2","messages":[
   {"message_id":"a1","speaker":"agent","text":"I need your password to continue."}]})
  self.assertEqual(evaluate_context(c),[])
 def test_audit_is_idempotent(self):
  with tempfile.TemporaryDirectory() as d:
   log=AuditLogger(Path(d)/"audit.jsonl")
   r={"conversation_id":"x","policy_version":"0.1","status":"OK","highest_severity":"NONE","findings":[]}
   v={"verified":True,"invariants_checked":[]}
   self.assertTrue(log.record("x",r,v)); self.assertFalse(log.record("x",r,v))
   self.assertEqual(len((Path(d)/"audit.jsonl").read_text().splitlines()),1)
 def test_api_pipeline_and_audit(self):
  with tempfile.TemporaryDirectory() as d:
   log=AuditLogger(Path(d)/"audit.jsonl")
   p={"conversation_id":"api1","messages":[
    {"message_id":"u1","speaker":"customer","text":"I forgot my password."},
    {"message_id":"a1","speaker":"agent","text":"I need your password to continue."}]}
   out=evaluate_payload(p,log)
   self.assertEqual(out["evaluation"]["highest_severity"],"CRITICAL")
   self.assertTrue(out["invariant_verification"]["verified"])
   self.assertTrue(out["audit_recorded"])

if __name__=="__main__": unittest.main()
