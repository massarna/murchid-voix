"""Enregistre la voix du tafsir de Murchid avec Kokoro (voix « ff_siwis », choisie par Issa le 28/12/2026).

Un MP3 par bloc dans tafsir/, nommé par l'empreinte de son texte parlé (calculée par
l'application, src/lib/voixTafsir.ts). Seuls les blocs sans MP3 sont enregistrés : un tafsir
nouveau ou modifié ne coûte que ses propres blocs. Le script écrit aussi manifeste.json,
la liste des empreintes enregistrées, que l'application lit pour trouver les nouvelles voix.

La liste de travail est publiée par l'application : /donnees/voix-tafsir.json
(https://murchid.onrender.com/donnees/voix-tafsir.json en ligne, out/donnees/voix-tafsir.json
après un npm run build local). Le workflow .github/workflows/enregistrer.yml lance ce script
plusieurs fois par jour sur GitHub Actions.

  python outils/enregistrer.py --modele <dossier> [--liste <fichier ou URL>] [--minutes 300]

--modele : dossier contenant kokoro-v1.0.onnx et voices-v1.0.bin
(https://github.com/thewh1teagle/kokoro-onnx/releases, « model-files-v1.0 »).
Il faut aussi les paquets kokoro-onnx et soundfile, et ffmpeg.
--minutes : arrête proprement après ce temps de calcul ; la suite au prochain passage.
--orphelins : liste les MP3 qui ne correspondent plus à aucun bloc (--supprimer pour les retirer).
"""

import argparse
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

DEPOT = Path(__file__).resolve().parent.parent
SORTIE = DEPOT / "tafsir"
MANIFESTE = DEPOT / "manifeste.json"
LISTE_EN_LIGNE = "https://murchid.onrender.com/donnees/voix-tafsir.json"
VOIX = "ff_siwis"
VITESSE = 1.0
PAUSE_PHRASE = 0.35  # secondes entre deux phrases
PAUSE_TITRE = 0.7  # après le titre du bloc


def lire_liste(source: str) -> dict:
    if source.startswith("https://"):
        requete = urllib.request.Request(source, headers={"User-Agent": "murchid-voix"})
        with urllib.request.urlopen(requete, timeout=120) as r:
            return json.loads(r.read().decode("utf-8"))
    return json.loads(Path(source).read_text(encoding="utf-8"))


def ecrire_manifeste(voix: str) -> None:
    empreintes = sorted(f.stem for f in SORTIE.glob("*.mp3"))
    MANIFESTE.write_text(json.dumps({"voix": voix, "empreintes": empreintes}, indent=1) + "\n", encoding="utf-8")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--modele", type=Path, help="dossier de kokoro-v1.0.onnx et voices-v1.0.bin")
    p.add_argument("--liste", default=LISTE_EN_LIGNE, help="liste de travail (fichier ou URL)")
    p.add_argument("--filtre", default="", help="seulement les sources qui commencent ainsi (ex. 001/)")
    p.add_argument("--max", type=int, default=0, help="nombre maximal de blocs à enregistrer (0 : tous)")
    p.add_argument("--minutes", type=float, default=0, help="temps de calcul maximal (0 : sans limite)")
    p.add_argument("--compter", action="store_true", help="afficher seulement le nombre de blocs à enregistrer")
    p.add_argument("--orphelins", action="store_true", help="lister les MP3 qui ne correspondent plus à aucun bloc")
    p.add_argument("--supprimer", action="store_true", help="avec --orphelins : les supprimer")
    a = p.parse_args()

    liste = lire_liste(a.liste)
    blocs = liste["blocs"]
    SORTIE.mkdir(parents=True, exist_ok=True)

    if a.orphelins:
        attendus = {f"{b['empreinte']}.mp3" for b in blocs}
        orphelins = sorted(f for f in SORTIE.glob("*.mp3") if f.name not in attendus)
        for f in orphelins:
            print(f.name)
            if a.supprimer:
                f.unlink()
        print(f"{len(orphelins)} fichier(s) orphelin(s){' supprimé(s)' if a.supprimer else ''}.")
        ecrire_manifeste(liste["voix"])
        return 0

    a_faire = [b for b in blocs if b["source"].startswith(a.filtre) and not (SORTIE / f"{b['empreinte']}.mp3").exists()]
    if a.max:
        a_faire = a_faire[: a.max]
    if a.compter:
        print(len(a_faire))
        return 0
    print(f"Voix {liste['voix']} : {len(a_faire)} bloc(s) à enregistrer.", flush=True)
    if not a_faire:
        ecrire_manifeste(liste["voix"])
        return 0
    if not a.modele:
        print("--modele est requis pour enregistrer.", file=sys.stderr)
        return 1

    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro

    k = Kokoro(str(a.modele / "kokoro-v1.0.onnx"), str(a.modele / "voices-v1.0.bin"))
    debut = time.monotonic()
    total = 0.0
    with tempfile.TemporaryDirectory() as tmp:
        for i, b in enumerate(a_faire, 1):
            if a.minutes and time.monotonic() - debut > a.minutes * 60:
                print(f"Temps écoulé : {len(a_faire) - i + 1} bloc(s) pour le prochain passage.")
                break
            morceaux, sr = [], 24000
            for j, phrase in enumerate(b["morceaux"]):
                son, sr = k.create(phrase, voice=VOIX, speed=VITESSE, lang="fr-fr")
                pause = PAUSE_TITRE if j == 0 and b.get("entete", True) else PAUSE_PHRASE
                morceaux += [son, np.zeros(int(sr * pause), dtype=son.dtype)]
            onde = np.concatenate(morceaux)
            wav = Path(tmp) / "bloc.wav"
            sf.write(wav, onde, sr)
            mp3 = SORTIE / f"{b['empreinte']}.mp3"
            # Mono 32 kb/s : largement suffisant pour une voix parlée (environ 240 Ko par minute).
            subprocess.run(
                ["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-ac", "1", "-b:a", "32k", str(mp3)],
                check=True,
            )
            total += len(onde) / sr
            print(f"[{i}/{len(a_faire)}] {b['source']} · {b['titre'][:60]} ({len(onde) / sr:.0f} s)", flush=True)
            if i % 25 == 0:
                ecrire_manifeste(liste["voix"])  # un enregistrement interrompu garde ce qui est fait
    ecrire_manifeste(liste["voix"])
    print(f"Terminé : {total / 60:.1f} minutes enregistrées.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
