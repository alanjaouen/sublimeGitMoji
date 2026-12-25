import io
import sublime
from unittest.mock import patch
from unittesting import DeferrableTestCase


CUSTOM = {
    "emoji": "🐓",
    "code": ":rooster:",
    "description": "custom gitmoji for tests",
}


class TestGitmoji(DeferrableTestCase):

    def setUp(self):
        self.window = sublime.active_window()
        self.view = self.window.new_file()
        self.view.set_scratch(True)
        self.view.settings().set("SublimeGitMoji", {"custom_gitmojis": [CUSTOM]})

    def tearDown(self):
        self.window.run_command("hide_overlay")
        self.view.close()

    def content(self):
        return self.view.substr(sublime.Region(0, self.view.size()))

    def pick(self, command, query=""):
        """Run the command, filter the quick panel and choose the first match."""
        self.window.focus_view(self.view)
        self.view.run_command(command)
        yield 500
        if query:
            self.window.run_command("insert", {"characters": query})
            yield 500
        self.window.run_command("select")
        yield lambda: self.view.size() > 0 or None

    def test_insert_emoji(self):
        yield from self.pick("select_gitmoji")
        self.assertEqual(self.content(), "🎨")

    def test_insert_shortcode(self):
        yield from self.pick("select_gitmoji_shortcode")
        self.assertEqual(self.content(), ":art:")

    def test_insert_custom_gitmoji(self):
        yield from self.pick("select_gitmoji", CUSTOM["description"])
        self.assertEqual(self.content(), CUSTOM["emoji"])

    def test_no_console_output(self):
        for command in ("select_gitmoji", "select_gitmoji_shortcode"):
            with patch("sys.stdout", new=io.StringIO()) as stdout:
                self.view.run_command(command)
            self.window.run_command("hide_overlay")
            self.assertEqual(stdout.getvalue(), "")
