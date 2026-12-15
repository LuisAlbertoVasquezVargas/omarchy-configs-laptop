# tests/test_setup.py

import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import call, patch

import setup

class SudoTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, XDG_RUNTIME_DIR=directory))
        self.password_file = Path(directory) / "omarchy-configs-laptop.sudo-password"
        self.run_command = self.enterContext(patch("setup.subprocess.run"))
        self.run_command.return_value.returncode = 0
        self.install_theme = self.enterContext(patch("setup.install_ghost_pastel", side_effect=RuntimeError("first step")))

    def run_setup(self):
        with patch("setup.sys.argv", ["setup.py"]), patch("setup.shutil.which", return_value="/usr/bin/omarchy"):
            setup.main()

    def test_sudo_is_validated_before_the_first_setup_step(self):
        with self.assertRaisesRegex(RuntimeError, "first step"):
            self.run_setup()
        self.run_command.assert_called_once_with(["/usr/bin/sudo", "-v"], check=True)

    def test_failed_sudo_prompt_stops_setup(self):
        self.run_command.side_effect = subprocess.CalledProcessError(1, ["/usr/bin/sudo", "-v"])
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_setup()
        self.install_theme.assert_not_called()
        self.run_command.assert_called_once_with(["/usr/bin/sudo", "-v"], check=True)

    def test_password_file_replaces_the_startup_prompt(self):
        self.password_file.write_bytes(b"test")
        self.password_file.chmod(0o600)
        with self.assertRaisesRegex(RuntimeError, "first step"):
            self.run_setup()
        self.run_command.assert_called_once_with(["/usr/bin/sudo", "-S", "-p", "", "-v"], input=b"test\n")

    def test_installer_does_not_repeat_the_interactive_prompt(self):
        setup.run_omarchy_installer("pkg", "add", "zathura")
        self.run_command.assert_called_once_with(["omarchy", "pkg", "add", "zathura"], check=True)

    def test_password_is_only_passed_to_sudo_stdin(self):
        self.password_file.write_bytes(b"  test $value with spaces  \n")
        self.password_file.chmod(0o600)
        setup.run_omarchy_installer("install", "gaming", "steam")
        self.assertEqual(self.run_command.call_args_list, [
            call(["/usr/bin/sudo", "-S", "-p", "", "-v"], input=b"  test $value with spaces  \n"),
            call(["omarchy", "install", "gaming", "steam"], check=True),
        ])

    def test_empty_multiline_and_readable_by_others_are_rejected(self):
        for contents, mode in [(b"", 0o600), (b"first\nsecond", 0o600), (b"test", 0o644)]:
            with self.subTest(mode=mode, size=len(contents)):
                self.password_file.write_bytes(contents)
                self.password_file.chmod(mode)
                with self.assertRaises(RuntimeError):
                    setup.run_omarchy_installer("pkg", "add", "zathura")
        self.run_command.assert_not_called()

    def test_symbolic_link_is_rejected(self):
        target = self.password_file.with_name("target")
        target.write_bytes(b"test")
        target.chmod(0o600)
        self.password_file.symlink_to(target)
        with self.assertRaises(OSError):
            setup.authorize_sudo_from_file()
        self.run_command.assert_not_called()

    def test_wrong_owner_or_multiple_links_are_rejected(self):
        self.password_file.write_bytes(b"test")
        self.password_file.chmod(0o600)
        with patch("setup.os.getuid", return_value=os.getuid() + 1):
            with self.assertRaises(RuntimeError):
                setup.authorize_sudo_from_file()
        self.password_file.with_name("other-link").hardlink_to(self.password_file)
        with self.assertRaises(RuntimeError):
            setup.authorize_sudo_from_file()
        self.run_command.assert_not_called()

    def test_failed_password_file_authentication_stops_setup(self):
        self.password_file.write_bytes(b"test")
        self.password_file.chmod(0o600)
        self.run_command.return_value.returncode = 1
        with self.assertRaisesRegex(RuntimeError, "sudo authentication failed"):
            self.run_setup()
        self.install_theme.assert_not_called()
        self.run_command.assert_called_once_with(["/usr/bin/sudo", "-S", "-p", "", "-v"], input=b"test\n")

    def test_installed_software_does_not_require_sudo(self):
        self.password_file.touch()
        with patch("setup.shutil.which", return_value="/usr/bin/steam"):
            setup.install_steam()
        self.run_command.assert_not_called()

class CodexTests(unittest.TestCase):
    check = ["omarchy", "install", "ai", "cli", "--check", "codex"]
    install = ["omarchy", "install", "ai", "cli", "codex"]

    @patch("setup.subprocess.run")
    def test_installed_cli_is_skipped(self, run_command):
        run_command.return_value = subprocess.CompletedProcess(self.check, 0)
        setup.install_codex()
        run_command.assert_called_once_with(self.check)

    @patch("setup.subprocess.run")
    def test_unexpected_check_failure_does_not_trigger_installation(self, run_command):
        run_command.return_value = subprocess.CompletedProcess(self.check, 2)
        with self.assertRaises(subprocess.CalledProcessError):
            setup.install_codex()
        run_command.assert_called_once_with(self.check)

    @patch("setup.subprocess.run")
    def test_missing_cli_is_installed_and_checked_again(self, run_command):
        run_command.side_effect = [
            subprocess.CompletedProcess(self.check, 1),
            subprocess.CompletedProcess(self.install, 0),
            subprocess.CompletedProcess(self.check, 0),
        ]
        setup.install_codex()
        self.assertEqual(run_command.call_args_list, [call(self.check), call(self.install, check=True), call(self.check)])

    @patch("setup.subprocess.run")
    def test_missing_cli_after_install_is_an_error(self, run_command):
        run_command.side_effect = [
            subprocess.CompletedProcess(self.check, 1),
            subprocess.CompletedProcess(self.install, 0),
            subprocess.CompletedProcess(self.check, 1),
        ]
        with self.assertRaisesRegex(RuntimeError, "not found after installation"):
            setup.install_codex()

    @patch("setup.subprocess.run")
    def test_selected_account_is_configured_and_validated_once(self, run_command):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        config = Path(directory) / "config.toml"
        config.write_text("[other]\nkeep = true\n")
        with patch.dict(os.environ, CODEX_HOME=""), patch("setup.omarchy_output", return_value=directory):
            setup.configure_codex_defaults()
            setup.configure_codex_defaults()
        run_command.assert_called_once()
        self.assertEqual(run_command.call_args.kwargs["env"]["CODEX_HOME"], directory)
        parsed = setup.tomlkit.parse(config.read_text())
        self.assertTrue(parsed["other"]["keep"])
        self.assertEqual(parsed["approvals_reviewer"], "auto_review")
        self.assertEqual(len(list(config.parent.glob("config.toml.backup-*"))), 1)

    @patch("setup.subprocess.run")
    def test_explicit_home_wins_and_failed_validation_restores_config(self, run_command):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        config = Path(directory) / "config.toml"
        original = 'approval_policy = "untrusted"\n'
        config.write_text(original)
        run_command.side_effect = subprocess.CalledProcessError(1, ["codex", "features", "list"])
        with patch.dict(os.environ, CODEX_HOME=directory), patch("setup.omarchy_output") as account_home:
            with self.assertRaises(subprocess.CalledProcessError):
                setup.configure_codex_defaults()
            account_home.assert_not_called()
        self.assertEqual(config.read_text(), original)

class PowerModelTests(unittest.TestCase):
    def test_packaged_rule_is_recognized_and_applied_only_once(self):
        root = Path(os.environ.get("OMARCHY_PATH") or "/usr/share/omarchy")
        model = root / "shell/plugins/panels/power/Model.js"
        if not model.is_file():
            self.skipTest("Requires the packaged Omarchy power widget.")
        original = model.read_text()
        updated = setup.update_charge_hold_rule(original)
        self.assertNotEqual(updated, original)
        self.assertEqual(setup.update_charge_hold_rule(updated), updated)
        with self.assertRaises(RuntimeError):
            setup.update_charge_hold_rule(original + updated)

    def test_unrecognized_rule_stops_for_review(self):
        with self.assertRaisesRegex(RuntimeError, "review the model"):
            setup.update_charge_hold_rule("function chargeThresholdActive() { return true }")
