import unittest
from demo import Assistant, Lamp, SCENARIO


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.lamp = Lamp()
        self.bot = Assistant(self.lamp)
        self.say = self.bot.reply

    def test_suggestion_needs_consent(self):
        self.say(SCENARIO[0][0])
        self.assertEqual(self.lamp.level, 0)
        self.say(SCENARIO[1][0])
        self.assertEqual(self.lamp.level, 20)

    def test_stale_consent(self):
        self.say(SCENARIO[0][0])
        self.say("Cancel")
        self.say(SCENARIO[1][0])
        self.assertEqual(self.lamp.level, 0)

    def test_relative_change(self):
        self.say("Set the lights to 20%")
        self.say("Make it a little brighter")
        self.assertEqual(self.lamp.level, 30)

    def test_upper_limit(self):
        self.say("Set the lights to 98%")
        self.say("Make it a little brighter")
        self.assertEqual(self.lamp.level, 100)

    def test_invalid_value(self):
        self.say("Set the lights to 101%")
        self.assertEqual(self.lamp.level, 0)

    def test_timeout_and_recovery(self):
        self.say("Set the lights to 30%")
        self.lamp.online = False
        self.assertIn("unknown", self.say("Set the lights to 65%"))
        self.lamp.online = True
        self.say("Make it a little brighter")
        self.assertEqual(self.lamp.level, 30)
        self.say("Set the lights to 35%")
        self.assertEqual(self.bot.confirmed, 35)
