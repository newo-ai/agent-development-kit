"""python3 -m unittest test_sound   (in the folder tools)"""
import unittest

import sound


class Sound(unittest.TestCase):
    def test_the_sound_fits_the_place(self):
        for words, track in (("Dental practice", "reception"), ("Restaurant", "restaurant"), ("IVR for a clinic", "call_center"), ("Support", "call_center"),
                             ("home services", "call_center"), ("a bank", "call_center"), ("hair salon", "reception"), ("teeth cleaning, dental clinic, dentist", "reception")):
            with self.subTest(words):
                self.assertEqual({sound.ON: "True", sound.TRACK: track, sound.VOLUME: "low"}, sound.settings(words))

    def test_unknown_words_give_an_office_and_say_so(self):
        self.assertEqual([], sound.fitting("flower shop"))
        self.assertEqual("call_center", sound.settings("flower shop")[sound.TRACK])


if __name__ == "__main__":
    unittest.main()
