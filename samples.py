"""Sample diffs so visitors with nothing to paste can try the app instantly."""

SAMPLES = {
    "🐛 Bug fix (null check)": """diff --git a/auth/login.py b/auth/login.py
index 83c1f2a..b4d9e77 100644
--- a/auth/login.py
+++ b/auth/login.py
@@ -12,6 +12,9 @@ def login(request):
     session = request.get("session")
-    user = session.user
+    if session is None:
+        return error("no active session", status=401)
+    user = session.user
     return ok(user)
""",
    "✨ New feature (dark mode)": """diff --git a/ui/settings.js b/ui/settings.js
index 1a2b3c4..5d6e7f8 100644
--- a/ui/settings.js
+++ b/ui/settings.js
@@ -4,6 +4,14 @@ export function Settings() {
   const [lang, setLang] = useState("en");
+  const [theme, setTheme] = useState("light");
+
+  function toggleTheme() {
+    setTheme((t) => (t === "light" ? "dark" : "light"));
+    document.body.dataset.theme = theme;
+  }
   return (
     <div className="settings">
+      <button onClick={toggleTheme}>Toggle dark mode</button>
     </div>
   );
 }
""",
    "♻️ Refactor (extract helper)": """diff --git a/orders/service.py b/orders/service.py
index aaa111..bbb222 100644
--- a/orders/service.py
+++ b/orders/service.py
@@ -20,8 +20,12 @@ def checkout(cart):
-    total = 0
-    for item in cart.items:
-        total += item.price * item.qty
+    total = _cart_total(cart)
     charge(total)
+
+def _cart_total(cart):
+    return sum(item.price * item.qty for item in cart.items)
""",
}
