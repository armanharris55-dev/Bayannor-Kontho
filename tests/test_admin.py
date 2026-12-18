"""python tests/test_admin.py   (uses a temporary data folder and a test owner password, never yours)"""
import os, sys, tempfile
os.environ["APPDATA"] = tempfile.mkdtemp(); os.environ["HOME"] = os.environ["APPDATA"]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bayannor_kontho import admin
admin.IS_ADMIN_BUILD = True
if admin._b is None:
    import types; admin._b = types.SimpleNamespace()
admin._b.PASSWORDS = [admin.hash_password("Owner Secret 1")]
ok = True
def t(name, cond):
    global ok; print(("PASS " if cond else "FAIL ") + name); ok &= bool(cond)
t("wrong owner password is refused", not admin.unlock("nope"))
t("owner password works (spaces and case are forgiving, as before)", admin.unlock("owner secret 1") and admin.is_owner() and admin.who() == "owner")
t("a short password is refused", admin.create_id("rina", "short")[0] is False)
t("a bad name is refused", admin.create_id("a b", "longenough1")[0] is False)
t("owner creates an ID", admin.create_id("rina", "Rina-Pass-99")[0] is True)
t("the same ID cannot be created twice (any case)", admin.create_id("RINA", "Another-Pass-1")[0] is False)
t("only salted hashes are stored, never the password", "Rina-Pass-99" not in open(admin._ids_path(), encoding="utf-8").read())
admin.lock(); t("locked again", not admin.unlocked() and admin.who() == "")
t("the ID with a wrong password is refused", not admin.unlock("rina-pass-99", "rina"))
t("the ID password is case-sensitive; the right one works", admin.unlock("Rina-Pass-99", "rina") and admin.who() == "rina")
t("an ID cannot create or delete IDs", not admin.is_owner() and admin.create_id("bob", "Bob-Pass-1234")[0] is False and admin.delete_id("rina") is False)
t("last login is recorded for the ID", admin.list_ids()[0]["last"] > 0)
admin.lock(); admin.unlock("Owner Secret 1")
t("owner deletes the ID", admin.delete_id("rina") and admin.list_ids() == [])
admin.lock(); t("a deleted ID cannot log in", not admin.unlock("Rina-Pass-99", "rina"))
lg = admin.login_log(); t("the login log shows who and when (newest first)", lg[0]["who"] == "rina" and lg[0]["ok"] is False and any(e["ok"] for e in lg))
for _ in range(5): admin.unlock("bad", "x")
t("five wrong tries lock logins for a minute, even the right password", not admin.unlock("Owner Secret 1") and admin.wait_seconds() > 0)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
