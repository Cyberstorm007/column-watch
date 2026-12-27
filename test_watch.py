# Cyberstorm007 | github.com/Cyberstorm007
import io
import unittest
from watch import profile, compare


def sample(s):
    return profile(io.StringIO(s))


class Exports(unittest.TestCase):
    def test_reorder(self):
        self.assertFalse(compare(sample("x,y\n1,2"), sample("y,x\n1,2"))["review"])

    def test_added(self):
        self.assertFalse(compare(sample("x\n1"), sample("x,y\n1,2"))["review"])

    def test_removed(self):
        self.assertEqual(compare(sample("x,y\n1,2"), sample("x\n1"))["removed"], ["y"])

    def test_new_types(self):
        self.assertEqual(compare(sample("x\n1"), sample('x\n""\nabc'))["new_value_types"], {"x": ["blank", "text"]})

    def test_bad_csv(self):
        for data in ["", "a,a\n1,2", "a\n1,2", "a\n"]:
            with self.assertRaises(ValueError):
                sample(data)


class AdditionalCoverage(unittest.TestCase):
    def test_jump(self):
        a = sample('x\n""\n1\n1\n1')
        b = sample('x\n""\n1')
        self.assertEqual(compare(a, b, 25)["blank_increase_pp"], {"x":25})
        self.assertFalse(compare(b, a, 0)["review"])

    def test_bad_threshold(self):
        with self.assertRaises(ValueError):
            compare({}, {}, 101)
