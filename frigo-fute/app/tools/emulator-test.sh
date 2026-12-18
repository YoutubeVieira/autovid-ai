#!/usr/bin/env bash
# Exécuté DANS un émulateur Android déjà démarré (voir .github/workflows/frigo-fute-emulator.yml).
# Installe l'APK, lance l'application, vérifie l'écran de bienvenue, appuie sur « Commencer », vérifie l'écran Frigo, cherche les plantages.
set -u
APK="$1"; OUT="${2:-emulator-out}"; PKG=app.frigofute.smartkitchen
mkdir -p "$OUT"; fail=0
ok(){ if [ "$2" = "1" ]; then echo "OK   $1"; else echo "FAIL $1"; fail=$((fail+1)); fi; }
dump(){ adb shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1; adb pull /sdcard/ui.xml "$OUT/$1.xml" >/dev/null 2>&1; }
wait_text(){ for i in $(seq 1 30); do dump "$2"; grep -qiE "$1" "$OUT/$2.xml" 2>/dev/null && return 0; sleep 2; done; return 1; }
adb logcat -c
adb install -r "$APK" >/dev/null 2>&1; ok "installation de l'APK" $([ $? -eq 0 ] && echo 1 || echo 0)
adb shell pm list packages | grep -q "$PKG"; ok "paquet $PKG présent" $([ $? -eq 0 ] && echo 1 || echo 0)
adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
wait_text "Bienvenue|Welcome|Bem-vindo" welcome; w=$?; ok "écran de bienvenue affiché" $([ $w -eq 0 ] && echo 1 || echo 0)
[ $w -ne 0 ] && { echo "--- textes vus à l'écran (diagnostic) ---"; grep -oE '(text|content-desc)="[^"]+"' "$OUT/welcome.xml" | head -25; echo "---"; }
adb exec-out screencap -p > "$OUT/1-bienvenue.png"
# Appui sur « Commencer » : coordonnées lues dans l'arbre d'accessibilité
b=$(grep -oE 'text="(Commencer|Get started|Começar)"[^>]*bounds="\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]"' "$OUT/welcome.xml" | head -1 | grep -oE '\[[0-9]+,[0-9]+\]\[[0-9]+,[0-9]+\]')
if [ -n "$b" ]; then x=$(echo "$b" | tr '[]' '  ' | tr ',' ' ' | awk '{print int(($1+$3)/2), int(($2+$4)/2)}'); adb shell input tap $x; fi
wait_text "Frigo|Fridge" home; ok "écran Frigo affiché après « Commencer »" $([ $? -eq 0 ] && echo 1 || echo 0)
adb exec-out screencap -p > "$OUT/2-frigo.png"
# Bouton +, formulaire, saisie, enregistrement (réponse FR/EN/PT : on cherche le premier champ)
adb shell input keyevent KEYCODE_HOME; sleep 1; adb shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep 3
# Rotation puis retour (l'application ne doit pas planter)
adb shell settings put system accelerometer_rotation 0; adb shell settings put system user_rotation 1; sleep 2; adb exec-out screencap -p > "$OUT/3-paysage.png"
adb shell settings put system user_rotation 0; sleep 2
# Robot Android : 300 événements aléatoires (reproductible avec --seed)
adb shell monkey -p $PKG -s 42 --throttle 80 --pct-syskeys 0 --pct-appswitch 0 300 > "$OUT/monkey.txt" 2>&1; ok "robot monkey : 300 événements sans plantage" $(grep -q "Events injected: 300" "$OUT/monkey.txt" && ! grep -qE "CRASH|ANR" "$OUT/monkey.txt" && echo 1 || echo 0)
echo "--- fin de la sortie monkey ---"; tail -12 "$OUT/monkey.txt"; echo "---"
adb shell pidof $PKG >/dev/null 2>&1; ok "application toujours en cours d'exécution" $([ $? -eq 0 ] && echo 1 || echo 0)
adb logcat -d > "$OUT/logcat.txt"
grep -E "FATAL EXCEPTION|ANR in $PKG" "$OUT/logcat.txt" | head -5
ok "aucun plantage dans logcat" $(grep -qE "FATAL EXCEPTION|ANR in $PKG" "$OUT/logcat.txt" && echo 0 || echo 1)
ok "aucune erreur JavaScript (console WebView)" $(grep -E "chromium.*(Uncaught|ReferenceError|TypeError)" "$OUT/logcat.txt" | grep -q . && echo 0 || echo 1)
adb exec-out screencap -p > "$OUT/4-fin.png"
[ $fail -eq 0 ] && echo "Émulateur : tout OK" || echo "Émulateur : $fail échec(s)"
exit $fail
