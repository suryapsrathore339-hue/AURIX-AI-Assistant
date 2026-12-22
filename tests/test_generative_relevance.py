import unittest
from unittest.mock import Mock
from aurix.generative import GenerationResult
from aurix.generative.conversation import GenerativeConversation
from aurix.generative.relevance import terms, select_relevant
from aurix.generative.working_memory import Turn, turn_size


BINARY = Turn("Explain binary search", "Search a sorted array by halving.")
GRADIENT = Turn("Explain gradient descent", "Update parameters using a learning rate.")
RECURSION = Turn("Explain recursion", "A function calls itself until the base case.")


class RelevanceTests(unittest.TestCase):
    def test_reference_latest(self):
        self.assertEqual(select_relevant("What is its learning rate?", (BINARY,GRADIENT)), (GRADIENT,))

    def test_explicit_old_topic(self):
        self.assertEqual(select_relevant("What about binary search complexity?", (BINARY,GRADIENT)), (BINARY,))

    def test_new_topic_no_unnecessary_context(self):
        self.assertEqual(select_relevant("Explain photosynthesis", (BINARY,GRADIENT)), ())

    def test_rewrite_latest_only(self):
        for query in ["Hinglish mein samjhao.", "In English", "Make it shorter"]:
            with self.subTest(query=query):
                self.assertEqual(select_relevant(query, (BINARY,GRADIENT)), (GRADIENT,))

    def test_linked_pairs_order(self):
        second = Turn("Explain binary search complexity", "Logarithmic comparisons.")
        self.assertEqual(select_relevant("binary search", (BINARY,GRADIENT,second)), (BINARY,second))

    def test_byte_budget(self):
        size = turn_size(GRADIENT)
        self.assertEqual(select_relevant("What is its learning rate?", (BINARY,GRADIENT), byte_budget=size-1), ())
        self.assertEqual(select_relevant("gradient descent", (BINARY,GRADIENT), byte_budget=size), (GRADIENT,))

    def test_max_three_pairs(self):
        history = tuple(Turn("Python algorithm", f"Answer {i}") for i in range(6))
        self.assertEqual(select_relevant("Python", history), history[-3:])

    def test_unicode_and_stopwords(self):
        self.assertIn("रिकर्शन", terms("रिकर्शन क्या है?"))
        self.assertNotIn("क्या", terms("रिकर्शन क्या है?"))
        self.assertIn("c++", terms("Explain C++"))
        self.assertEqual(terms("Explain IT in English"), frozenset())

    def test_user_terms_rank_above_answer_terms(self):
        user = Turn("Python memory", "Python objects.")
        answer = Turn("Java", "Python is a language.")
        self.assertEqual(select_relevant("Python", (user,answer), byte_budget=turn_size(user)), (user,))

    def test_invalid(self):
        for bad in [[], ({"role":"system"},), tuple([BINARY]*7)]:
            with self.subTest(bad=type(bad).__name__), self.assertRaises(ValueError):
                select_relevant("binary search", bad)
        with self.assertRaises(ValueError):
            select_relevant("binary search", (BINARY,), byte_budget=-1)

    def test_integration_no_irrelevant_history(self):
        provider = Mock()
        provider.generate.side_effect = [
            GenerationResult("completed", "Sorted array."),
            GenerationResult("completed", "Updates parameters."),
            GenerationResult("completed", "Logarithmic complexity."),
        ]
        conv = GenerativeConversation(provider, context_enabled=True)
        conv.answer("Explain binary search")
        conv.answer("Explain gradient descent")
        self.assertNotIn("history", provider.generate.call_args.kwargs)
        conv.answer("What about binary search?")
        self.assertEqual(provider.generate.call_args.kwargs["history"], (Turn("Explain binary search","Sorted array."),))

if __name__ == "__main__":
    unittest.main()
