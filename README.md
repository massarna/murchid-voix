# Murchid · voix du tafsir

Fichiers audio de l'application [Murchid](https://murchid.onrender.com) : le tafsir lu à voix haute, un MP3 par bloc.

Chaque fichier est nommé par l'empreinte du texte qu'il dit (voir `src/lib/voixTafsir.ts` dans le dépôt de l'application). Quand un bloc du tafsir change, son ancien fichier n'est plus utilisé, et l'application lit le nouveau texte avec la voix de l'appareil jusqu'au prochain enregistrement.

Ces fichiers sont produits par `outils/enregistrer.py`. Ne pas les modifier à la main.

## Enregistrement automatique

Le workflow « Enregistrer la voix des nouveaux tafsirs » (`.github/workflows/enregistrer.yml`) passe toutes les 4 heures sur GitHub Actions, gratuit pour un dépôt public. Il lit la liste de travail publiée par le site (https://murchid.onrender.com/donnees/voix-tafsir.json), enregistre avec Kokoro les blocs qui n'ont pas encore leur MP3, puis commite les fichiers et `manifeste.json`. L'application lit `manifeste.json` et joue les nouvelles voix sans être reconstruite. Un gros ajout (plus de 5 heures de calcul) est fini aux passages suivants.

Pour le lancer à la main : onglet Actions, « Enregistrer la voix des nouveaux tafsirs », « Run workflow ».

## Crédits et licences

- Synthèse vocale : [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), licence Apache 2.0.
- Voix « ff_siwis », entraînée sur la [SIWIS French Speech Synthesis Database](https://infoscience.epfl.ch/record/225946) (Idiap), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
