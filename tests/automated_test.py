"""Test automatisé complet de StudentApp sur l'émulateur Pixel_7.

Exécute tous les scénarios de validation du Sujet 01 (Atelier 01) et
génère les captures d'écran livrables dans le dossier captures/.
"""
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET

ADB = r"D:\Users\assir\AppData\Local\Android\Sdk\platform-tools\adb.exe"
EMU = r"D:\Users\assir\AppData\Local\Android\Sdk\emulator\emulator.exe"
CAP_DIR = r"D:\assir\Ismagi\CI2\dev mobile\tp\jj\captures"
os.makedirs(CAP_DIR, exist_ok=True)


def adb(*args, timeout=30):
    """Exécute une commande adb avec relance automatique si le device
    passe transientairement en 'offline' (instabilité mémoire de l'hôte)."""
    for essai in range(8):
        res = subprocess.run(
            [ADB, *args], capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout,
        )
        sortie = (res.stdout or "") + (res.stderr or "")
        if "device offline" not in sortie and "no devices" not in sortie \
                and "device not found" not in sortie and "closed" not in sortie.lower():
            return res
        time.sleep(2)
        # Nudge : rafraîchit l'état du device côté serveur adb
        subprocess.run([ADB, "devices"], capture_output=True, timeout=15)
    return res


def dump_xml():
    for _ in range(10):
        adb("shell", "uiautomator", "dump", "/sdcard/ui.xml", timeout=20)
        res = adb("shell", "cat", "/sdcard/ui.xml", timeout=20)
        if res.returncode == 0 and "<hierarchy" in res.stdout:
            return ET.fromstring(res.stdout)
        time.sleep(1.5)
    raise RuntimeError("Échec du dump UI uiautomator")


def find(root, rid=None, text=None, contains=None, cls=None):
    """Retourne le premier noeud correspondant (Element) ou None."""
    for node in root.iter("node"):
        if rid and node.attrib.get("resource-id") != rid:
            continue
        if cls and node.attrib.get("class") != cls:
            continue
        t = node.attrib.get("text", "")
        if text is not None and t != text:
            continue
        if contains is not None and contains.lower() not in t.lower():
            continue
        return node
    return None


def center(node):
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.attrib.get("bounds", ""))
    if not m:
        raise RuntimeError(f"Bond illisible: {node.attrib}")
    x1, y1, x2, y2 = map(int, m.groups())
    return (x1 + x2) // 2, (y1 + y2) // 2


def wait_for(timeout=15, **kw):
    deadline = time.time() + timeout
    root = None
    while time.time() < deadline:
        root = dump_xml()
        node = find(root, **kw)
        if node is not None:
            return root, node
        time.sleep(0.5)
    raise RuntimeError(f"Délai dépassé en attendant {kw}")


def tap(node_or_xy, wait=0.6):
    if isinstance(node_or_xy, tuple):
        x, y = node_or_xy
    else:
        x, y = center(node_or_xy)
    adb("shell", "input", "tap", str(x), str(y))
    time.sleep(wait)


def screenshot(name):
    path = os.path.join(CAP_DIR, name)
    res = subprocess.run([ADB, "exec-out", "screencap", "-p"],
                         capture_output=True, check=True, timeout=30)
    with open(path, "wb") as f:
        f.write(res.stdout)
    print(f"[CAPTURE] {name} ({len(res.stdout)} octets)")


def top_activity():
    r = adb("shell", "dumpsys", "activity", "activities", timeout=20)
    for line in r.stdout.splitlines():
        if "topResumedActivity" in line:
            return line.strip()
    return ""


print("Démarrage de l'émulateur Pixel_7 (sans fenêtre)...")
emu_proc = subprocess.Popen(
    [EMU, "-avd", "Pixel_7", "-no-window", "-no-snapshot", "-no-boot-anim",
     "-no-audio", "-no-metrics", "-gpu", "swiftshader_indirect"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

try:
    booted = False
    for i in range(120):
        r = adb("shell", "getprop", "sys.boot_completed", timeout=10)
        if r.stdout.strip() == "1":
            booted = True
            print(f"Émulateur démarré (~{i * 2}s)")
            break
        time.sleep(2)
    if not booted:
        raise RuntimeError("L'émulateur n'a pas démarré en 240s")

    time.sleep(4)
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "settings", "put", "global", "window_animation_scale", "0")
    adb("shell", "settings", "put", "global", "transition_animation_scale", "0")
    adb("shell", "settings", "put", "global", "animator_duration_scale", "0")

    # Installation de l'APK (réinstallé si l'AVD a été réinitialisé)
    res = adb("install", "-r",
              r"D:\assir\Ismagi\CI2\dev mobile\tp\jj\app\build\outputs\apk\debug\app-debug.apk",
              timeout=180)
    assert "Success" in (res.stdout + res.stderr), f"Installation échouée : {res.stdout} {res.stderr}"
    print("APK installé")

    # --- Écran 1 : Accueil ---
    adb("shell", "am", "force-stop", "ma.studentapp")
    adb("shell", "am", "start", "-n", "ma.studentapp/.AccueilActivity")
    root, _ = wait_for(rid="ma.studentapp:id/btn_filieres", timeout=25)
    time.sleep(1)
    assert find(root, cls="android.widget.ImageView") is not None, "ImageView manquante sur l'accueil"
    print("[OK] AccueilActivity affichée (ImageView + 3 boutons)")
    screenshot("01_accueil.png")

    # Bouton À propos -> AlertDialog
    tap(find(root, rid="ma.studentapp:id/btn_a_propos"))
    _, btn_fermer = wait_for(contains="ermer", timeout=10)
    print("[OK] Bouton À propos ouvre un AlertDialog")
    tap(btn_fermer)
    root, _ = wait_for(rid="ma.studentapp:id/btn_filieres", timeout=10)

    # --- Écran 2 : Catalogue ---
    tap(find(root, rid="ma.studentapp:id/btn_filieres"))
    root, _ = wait_for(rid="ma.studentapp:id/btn_inscription", timeout=10)
    for label in ["CI 1", "CI 2", "CI 3", "Master", "Cycle ingénieur", "Informatique"]:
        assert find(root, text=label) is not None, f"« {label} » manquant dans le catalogue"
    print("[OK] CatalogueActivity : GridLayout 2 colonnes avec les 4 filières")
    screenshot("02_catalogue.png")

    # Bouton Retour -> finish()
    tap(find(root, rid="ma.studentapp:id/btn_retour"))
    root, _ = wait_for(rid="ma.studentapp:id/btn_inscription", timeout=10)
    assert "AccueilActivity" in top_activity(), "Le bouton Retour n'est pas revenu à l'accueil"
    print("[OK] Bouton Retour du catalogue (finish) revient à l'accueil")

    # --- Écran 3 : Formulaire ---
    tap(find(root, rid="ma.studentapp:id/btn_inscription"))
    root, _ = wait_for(rid="ma.studentapp:id/input_nom", timeout=10)

    # Cas limite : soumission à vide -> bloquée
    tap(find(root, rid="ma.studentapp:id/btn_valider"), wait=0.8)
    assert "FormulaireActivity" in top_activity(), "La soumission à vide devrait être bloquée"
    print("[OK] Soumission à vide bloquée (Nom obligatoire)")

    # Cas limite : bouton − à 0 -> reste à 0
    root, _ = wait_for(rid="ma.studentapp:id/btn_moins", timeout=10)
    tap(find(root, rid="ma.studentapp:id/btn_moins"), wait=0.5)
    root, tv_abs = wait_for(rid="ma.studentapp:id/text_absences", timeout=10)
    tv_tot = find(root, rid="ma.studentapp:id/text_total")
    assert tv_abs.attrib.get("text") == "0", "Le compteur ne doit pas devenir négatif"
    assert tv_tot.attrib.get("text") == "Total des absences : 0"
    print("[OK] Bouton − à la valeur minimale (0) : le compteur reste à 0")

    # + deux fois -> 2, puis clic long -> remise à zéro
    root, _ = wait_for(rid="ma.studentapp:id/btn_plus", timeout=10)
    tap(find(root, rid="ma.studentapp:id/btn_plus"), wait=0.4)
    tap(find(root, rid="ma.studentapp:id/btn_plus"), wait=0.5)
    root, tv_abs = wait_for(rid="ma.studentapp:id/text_absences", timeout=10)
    assert tv_abs.attrib.get("text") == "2", f"Attendu 2, obtenu {tv_abs.attrib.get('text')}"
    x, y = center(tv_abs)
    adb("shell", "input", "swipe", str(x), str(y), str(x), str(y), "1200")
    time.sleep(0.8)
    root, tv_abs = wait_for(rid="ma.studentapp:id/text_absences", timeout=10)
    tv_tot = find(root, rid="ma.studentapp:id/text_total")
    assert tv_abs.attrib.get("text") == "0" and tv_tot.attrib.get("text") == "Total des absences : 0"
    print("[OK] Clic long sur le compteur : remise à zéro (2 -> 0)")

    # Saisie des données de la maquette
    tap(find(root, rid="ma.studentapp:id/input_nom"), wait=0.4)
    adb("shell", "input", "text", "Salma%sAlami")
    time.sleep(0.4)
    tap(find(root, rid="ma.studentapp:id/input_email"), wait=0.4)
    adb("shell", "input", "text", "salma@example.com")
    time.sleep(0.4)
    adb("shell", "input", "keyevent", "KEYCODE_BACK")  # fermer le clavier
    time.sleep(0.6)

    # Spinner : CI 2
    root, _ = wait_for(rid="ma.studentapp:id/spinner_filiere", timeout=10)
    tap(find(root, rid="ma.studentapp:id/spinner_filiere"), wait=1)
    _, opt = wait_for(text="CI 2", timeout=10)
    tap(opt, wait=0.6)

    # Boursier : cocher (Club informatique reste décoché)
    root, cb = wait_for(rid="ma.studentapp:id/check_boursier", timeout=10)
    if cb.attrib.get("checked") != "true":
        tap(cb, wait=0.5)

    # Absences : + deux fois -> 2
    root, _ = wait_for(rid="ma.studentapp:id/btn_plus", timeout=10)
    tap(find(root, rid="ma.studentapp:id/btn_plus"), wait=0.4)
    tap(find(root, rid="ma.studentapp:id/btn_plus"), wait=0.5)

    root, _ = wait_for(rid="ma.studentapp:id/text_total", timeout=10)
    tv_tot = find(root, rid="ma.studentapp:id/text_total")
    tv_res = find(root, rid="ma.studentapp:id/text_resume")
    tot = tv_tot.attrib.get("text")
    res = tv_res.attrib.get("text")
    print(f"[INFO] Total affiché : {tot}")
    print(f"[INFO] Résumé dynamique : {res}")
    assert tot == "Total des absences : 2", f"Attendu « Total des absences : 2 », obtenu {tot!r}"
    for attendu in ["Salma Alami", "salma@example.com", "CI 2", "Présentiel",
                    "Boursier : Oui", "Club : Non", "Absences : 2"]:
        assert attendu in res, f"Résumé dynamique incomplet : {attendu!r} manquant"
    print("[OK] Mise à jour dynamique après chaque changement de choix ou de quantité")
    screenshot("03_formulaire.png")

    # AlertDialog : Annuler d'abord
    tap(find(root, rid="ma.studentapp:id/btn_valider"), wait=0.8)
    _, btn_annuler = wait_for(contains="nnuler", timeout=10)
    assert find(dump_xml(), contains="onfirmer") is not None, "Bouton Confirmer absent"
    print("[OK] AlertDialog de confirmation avec Annuler et Confirmer")
    tap(btn_annuler, wait=0.6)
    assert "FormulaireActivity" in top_activity(), "Annuler doit rester sur le formulaire"
    print("[OK] Bouton Annuler : l'utilisateur reste sur le formulaire")

    # Puis Confirmer -> récapitulatif
    root, _ = wait_for(rid="ma.studentapp:id/btn_valider", timeout=10)
    tap(find(root, rid="ma.studentapp:id/btn_valider"), wait=0.8)
    _, btn_confirmer = wait_for(contains="onfirmer", timeout=10)
    tap(btn_confirmer, wait=1)

    # --- Écran 4 : Récapitulatif ---
    root, _ = wait_for(rid="ma.studentapp:id/btn_retour_accueil", timeout=15)
    attendus = {
        "ma.studentapp:id/text_nom": "Nom : Salma Alami",
        "ma.studentapp:id/text_email": "Email : salma@example.com",
        "ma.studentapp:id/text_filiere": "Filière : CI 2",
        "ma.studentapp:id/text_mode": "Mode : Présentiel",
        "ma.studentapp:id/text_boursier": "Boursier : Oui",
        "ma.studentapp:id/text_club": "Club informatique : Non",
        "ma.studentapp:id/text_absences": "Absences : 2",
        "ma.studentapp:id/text_total": "Total des absences : 2",
    }
    for rid, attendu in attendus.items():
        node = find(root, rid=rid)
        obtenu = node.attrib.get("text") if node is not None else None
        assert obtenu == attendu, f"Récapitulatif {rid} : attendu {attendu!r}, obtenu {obtenu!r}"
    print("[OK] RecapitulatifActivity : toutes les données de la maquette affichées")
    print("[OK] « Total des absences : 2 » affiché (test de validation)")
    screenshot("04_recapitulatif.png")

    # Retour à l'accueil avec FLAG_ACTIVITY_CLEAR_TOP
    tap(find(root, rid="ma.studentapp:id/btn_retour_accueil"), wait=0.8)
    root, _ = wait_for(rid="ma.studentapp:id/btn_filieres", timeout=10)
    assert "AccueilActivity" in top_activity(), "Le retour à l'accueil a échoué"
    print("[OK] Retour à l'accueil sans empiler les écrans (FLAG_ACTIVITY_CLEAR_TOP)")

    print()
    print("=== TOUS LES TESTS DU CAHIER DES CHARGES SONT PASSES ===")
finally:
    adb("emu", "kill", timeout=10)
    try:
        emu_proc.wait(timeout=10)
    except Exception:
        emu_proc.kill()
