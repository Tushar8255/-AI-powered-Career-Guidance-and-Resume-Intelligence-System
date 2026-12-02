import unittest
from unittest.mock import Mock, patch
from src.ai_client import GeminiClient, AIError
from src.chatbot import interactive
from evaluate import counts, metrics

class ServiceError(Exception):
    def __init__(self, code): self.code=code

class Phase5Tests(unittest.TestCase):
    def client(self):
        c=GeminiClient.__new__(GeminiClient); c.client=Mock(); c.model='primary'; c.fallback_model='fallback'; return c
    @patch('src.ai_client.time.sleep')
    def test_retry(self,sleep):
        c=self.client(); c.client.models.generate_content.side_effect=[ServiceError(503),Mock(text='ok')]
        self.assertEqual(c.generate('prompt'),'ok'); self.assertEqual(c.client.models.generate_content.call_count,2); sleep.assert_called_once()
    @patch('src.ai_client.time.sleep')
    def test_fallback(self,sleep):
        c=self.client(); c.client.models.generate_content.side_effect=[ServiceError(503),ServiceError(503),Mock(text='ok')]
        self.assertEqual(c.generate('prompt'),'ok'); self.assertEqual(c.client.models.generate_content.call_args.kwargs['model'],'fallback')
    def test_quota_no_retry(self):
        c=self.client(); c.client.models.generate_content.side_effect=ServiceError(429)
        with self.assertRaises(AIError): c.generate('prompt')
        self.assertEqual(c.client.models.generate_content.call_count,1)
    @patch('builtins.input',side_effect=['y','6','first','failure','second','/clear','third','/back','0'])
    @patch('src.chatbot.GeminiClient')
    @patch('src.chatbot.suggest')
    def test_memory(self,suggest,client,inp):
        seen=[]
        def respond(c,r,t,q,h):
            seen.append((q,list(h)))
            if q=='failure': raise AIError('temporary')
            return 'answer'
        suggest.side_effect=respond; interactive({})
        self.assertEqual(seen[2][1],[{'user':'first'},{'assistant':'answer'}]); self.assertEqual(seen[3][1],[])
    def test_metrics(self):
        self.assertEqual(counts(['a','b'],['b','c']),(1,1,1)); self.assertEqual(metrics([(1,1,1)])['f1'],.5)
