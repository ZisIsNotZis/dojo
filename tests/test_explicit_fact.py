from unittest import TestCase
from dojo.explicit_fact import explicit,labeled,verify
class Facts(TestCase):
    def test_zero_and_withdrawal(self):
        self.assertEqual(explicit('已到零人'),0)
        self.assertIsNone(explicit('撤回昨天的八份'))
        self.assertEqual(explicit('湿度百分之四十八'),48)
        self.assertIsNone(explicit('八份，昨天九份'))
    def test_context(self):
        self.assertEqual(labeled('型号X3，读数：十一。昨天九。'),11)
        self.assertIsNone(labeled('数量：未知，原来有十个。'))
        self.assertIsNone(labeled('数量：四千二百个。'))
        self.assertEqual(verify({'a':'三份'},{'a':(9,('b',))}),{'a':(9,('b',))})
