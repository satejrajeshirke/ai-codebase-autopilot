"""Runnable CLI demo for CodebaseAutopilot."""

from __future__ import annotations

from .engine import CodebaseAutopilot


def main() -> None:
    bot = CodebaseAutopilot()
    bot.index_file("app/auth.py", "def verify_jwt(token): return token.startswith('Bearer ')")
    print("Search hits:", bot.search("verify_jwt"))
    findings = bot.review_diff("+api_key = 'sk-12345678'\n+eval(x)")
    print("PR findings:", findings)
    prop = bot.propose_patch("p1", "app/auth.py", "Add unit test", "+def test_jwt(): assert True")
    print("Approved:", bot.approve_patch(prop.patch_id).approved)


if __name__ == "__main__":
    main()
