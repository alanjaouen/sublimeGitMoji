import json
import sublime
import sublime_plugin


class sublimeGitMojiSettings:
    def __init__(self, parent=None):
        self.parent = parent
        self.global_settings = sublime.load_settings(
            "SublimeGitMoji.sublime-settings")

    def get(self, key, default=None):
        window = sublime.active_window()
        view = window.active_view()
        project_sublimeGitMoji_settings = view.settings().get("SublimeGitMoji", {}) or {}
        if key in project_sublimeGitMoji_settings:
            return project_sublimeGitMoji_settings[key]

        # fall back to old style project setting

        project_data = window.project_data()
        if project_data and "SublimeGitMoji" in project_data:
            project_sublimeGitMoji_settings = project_data["SublimeGitMoji"]
            if key in project_sublimeGitMoji_settings:
                return project_sublimeGitMoji_settings.get(key)

        return self.global_settings.get(key, default)


def parse_json():
    my_file = sublime.load_binary_resource(
        "/".join(("Packages", __package__, "gitmojis.json")))
    return json.loads(my_file.decode("utf-8"))['gitmojis']

class SelectGitmojiGlobalCommand(sublime_plugin.TextCommand):

    def run(self, edit):
        setting = sublimeGitMojiSettings()
        default_data = parse_json()
        custom_data = setting.get(key='custom_gitmojis', default=[])
        data = default_data + custom_data
        data = [[emoji[self.to_insert], emoji['description'], self.presentation.format(
            emoji[self.to_insert], emoji['description'])] for emoji in data]
        list_item = [item[-1] for item in data]

        def callback(selection):
            if selection >= 0:
                emoji = data[selection][0]
                self.view.run_command("insert", {"characters": emoji})

        self.view.window().show_quick_panel(list_item, callback)


class SelectGitmojiCommand(SelectGitmojiGlobalCommand):

    to_insert = 'emoji'
    presentation = '{} {}'


class SelectGitmojiShortcodeCommand(SelectGitmojiGlobalCommand):

    to_insert = 'code'
    presentation = '|{}| {}'
