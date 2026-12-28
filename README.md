# Murchid · voix du tafsir

Fichiers audio de l'application [Murchid](https://murchid.onrender.com) : le tafsir lu à voix haute, un MP3 par bloc.

Chaque fichier est nommé par l'empreinte du texte qu'il dit (voir `src/lib/voixTafsir.ts` dans le dépôt de l'application). Quand un bloc du tafsir change, son ancien fichier n'est plus utilisé, et l'application lit le nouveau texte avec la voix de l'appareil jusqu'au prochain enregistrement.

Ces fichiers sont produits par `scripts/voix-tafsir.py` dans le dépôt de l'application. Ne pas les modifier à la main.

## Crédits et licences

- Synthèse vocale : [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), licence Apache 2.0.
- Voix « ff_siwis », entraînée sur la [SIWIS French Speech Synthesis Database](https://infoscience.epfl.ch/record/225946) (Idiap), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
