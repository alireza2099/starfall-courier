import random
import unittest

from game import Game, FallingObject, WIDTH, PLAYER_Y, PLAYER_HALF_WIDTH, TARGET_SCORE


class GameTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(random.Random(42))
        self.game.state = "playing"
        self.game.spawn_timer = 100

    def add_object(self, kind, x=None, y=PLAYER_Y):
        self.game.objects.append(FallingObject(
            self.game.player_x if x is None else x, y, 12, 0, kind
        ))

    def test_collect_star(self):
        self.add_object("star")
        self.game.update(0)
        self.assertEqual(self.game.score, 1)
        self.assertEqual(self.game.objects, [])

    def test_meteor_costs_life(self):
        self.add_object("meteor")
        self.game.update(0)
        self.assertEqual(self.game.lives, 2)

    def test_player_stays_inside_screen(self):
        self.game.update(10, -1)
        self.assertEqual(self.game.player_x, PLAYER_HALF_WIDTH)
        self.game.update(10, 1)
        self.assertEqual(self.game.player_x, WIDTH - PLAYER_HALF_WIDTH)

    def test_win(self):
        self.game.score = TARGET_SCORE - 1
        self.add_object("star")
        self.game.update(0)
        self.assertEqual(self.game.state, "won")

    def test_loss(self):
        self.game.lives = 1
        self.add_object("meteor")
        self.game.update(0)
        self.assertEqual(self.game.state, "lost")

    def test_pause(self):
        self.game.state = "paused"
        before = self.game.player_x
        self.add_object("star")
        self.game.update(1, 1)
        self.assertEqual(self.game.player_x, before)
        self.assertEqual(self.game.score, 0)

    def test_reset(self):
        self.game.score = 5
        self.game.lives = 1
        self.add_object("meteor")
        self.game.reset()
        self.assertEqual((self.game.score, self.game.lives, self.game.state), (0, 3, "ready"))
        self.assertEqual(self.game.objects, [])

    def test_spawn_and_fall(self):
        self.game.spawn_timer = 0
        self.game.update(0.1)
        self.assertEqual(len(self.game.objects), 1)
        initial_y = self.game.objects[0].y
        self.game.update(0.1)
        self.assertGreater(self.game.objects[0].y, initial_y)

    def test_missed_object_removed(self):
        self.add_object("star", x=0, y=1000)
        self.game.update(0)
        self.assertEqual(self.game.objects, [])
        self.assertEqual(self.game.score, 0)


if __name__ == "__main__":
    unittest.main()
