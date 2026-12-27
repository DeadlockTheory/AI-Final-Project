"""Basic regression tests for chatbot.py. Run: python -m unittest -v"""

import unittest

from chatbot import get_response, new_memory, normalize, reflect


class ChatbotTests(unittest.TestCase):
    def setUp(self):
        self.memory = new_memory()

    def test_normalize_contractions_and_punctuation(self):
        self.assertEqual(normalize("I'm stressed!"), "i am stressed")

    def test_empty_input(self):
        self.assertIn("say something", get_response("   ", self.memory).lower())

    def test_name_is_remembered(self):
        get_response("my name is Sam", self.memory)
        answer = get_response("what is my name?", self.memory)
        self.assertIn("Sam", answer)

    def test_topic_memory(self):
        get_response("I have exams next week", self.memory)
        answer = get_response("what were we talking about?", self.memory)
        self.assertIn("exams", answer)

    def test_follow_up_without_topic_does_not_crash(self):
        answer = get_response("tell me more", self.memory)
        self.assertTrue(answer)

    def test_exit_with_punctuation_normalizes(self):
        self.assertEqual(normalize("BYE!!!"), "bye")

    def test_reflection_changes_pronouns(self):
        self.assertEqual(reflect("my friend understands me"), "your friend understands you")

    def test_unknown_question_gets_question_fallback(self):
        answer = get_response("Can you explain photosynthesis?", self.memory)
        self.assertTrue(answer)


if __name__ == "__main__":
    unittest.main()
