# WelcomeBot

Bot d’accueil pour un forum des métiers : écran hôte (FastAPI + HTMX) + vision MaixCam2 + LLM distant.

## Scripts (index)

| Script | Rôle |
|--------|------|
| `0_setup.ps1` | Crée `.venv` et installe `requirements.txt` |
| `0_setup_rpi.ps1` | SSH key sur le Pi (`WELCOMEBOT_RPI_*`) + Mosquitto |
| `0_setup_maixcam2.ps1` | SSH key sur la MaixCAM 2 (`WELCOMEBOT_MAIXCAM2_*`) |
| `1_start_app.ps1` | Charge `.env`, utilise le venv, démarre l’app hôte |
| `1_terminal2Rpi.ps1` | SSH interactif / commande / upload+exec script |
| `2_deploy_to_rpi.ps1` | Deploy + overlay LLM + start on Pi **:8080** |
| `4_run_rpi_sh.ps1` | Upload un `.sh` sur le Pi et l’exécute |
| `run_tests.ps1` | Gate pytest + guardrails SOLID |
| `Deploy-MaixCam.ps1` | Deploy cam SSH (zip) ; `-InstallApp` → launcher |
| `Package-MaixCam.ps1` | Package app sans MaixVision (`maixtool release`) |

Helpers partagés : `scripts/common/`. Rebuild LLM MaixCAM2 : `tools/maixcam2_pulsar2/`.

## Python

- **PC hôte** : CPython **3.14** (`0_setup.ps1` / `.python-version`)
- **MaixCam2** : **3.13** (runtime device / MaixPy)

## Démarrage rapide

```powershell
copy .env.example .env
.\0_setup.ps1
.\1_start_app.ps1
# ou: .\1_start_app.ps1 -LlmProfile basalt
# ou: .\1_start_app.ps1 -LlmProfile maixcam2
# Pi: .\2_deploy_to_rpi.ps1 -LlmProfile basalt
.\run_tests.ps1
```

Ouvre `http://127.0.0.1:8000` pour l’appli web (backup). Sur le PC, `.\1_start_kiosk.ps1` ouvre la fenêtre native pygame.

## LLM

| Usage | Moteur | GPU |
|-------|--------|-----|
| Salon | LM Studio (`-LlmProfile lmstudio`) | RTX 4070 Ti Super |
| Essais locaux sur le PC de dev | Basalt (`-LlmProfile basalt`) | RTX 5060 Ti |
| MaixCAM2 Qwen 0.5B / 1.5B | banc NPU seulement | AX630C |

Basalt cible Blackwell 50xx : il ne tourne pas sur la 4070. Le 0.5B MaixCAM2 est trop faible pour le dialogue salon. Mesures : [`docs/maixcam2_qwen_bench.md`](docs/maixcam2_qwen_bench.md).

`WELCOMEBOT_DISPLAY_ORIENTATION` : `landscape`, `portrait_cw` (90° horaire), `portrait_ccw` (90° antihoraire). `portrait` = `portrait_cw`. Si le texte est à l’envers, change de sens.

Sur le **Raspberry Pi 3B**, les icônes **WelcomeBot Portrait**, **WelcomeBot Portrait inverse** et **WelcomeBot Paysage** lancent la fenêtre native (sans Chromium). En portrait, HDMI reste en landscape natif et le kiosk tourne l’image sur le GPU ; `welcomebot-stop` remet HDMI à plat. L’icône **WelcomeBot** reste le backup web. Les métriques hôte sont sur MQTT : `mosquitto_sub -h <pi> -t welcomebot/host/metrics -v`. `htop` ne montre pas le GPU ; le payload contient `gpu_mem_mb`, `core_mhz`, `arm_mhz`, `temp_c`.

Le profil web `WELCOMEBOT_UI_PROFILE=kiosk` allège encore la page Chromium (pas de zoom / barre démo).

## Layout

| Path | Rôle |
|------|------|
| `welcomebot/` | App PC (IHM, session, filtre, LLM) |
| `maixcam/cam1_gesture/` | App MaixCam1 (`main.py` MaixVision) |
| `maixcam/cam2_depth/` | Réservé MaixCam2 profondeur |
| `maixcam/cam2_llm/` | Serveur HTTP OpenAI du LLM Qwen 4k |
| `config/` | Stands démo + un dossier par guide |
| `tests/` | Unitaires + qualité |

## Config démo

`config/stands.yaml` et les dossiers `config/guides/<id>/persona.yaml` sont des **graines de simulation**. Chaque guide porte son alias, sa voix et les paramètres de mouvement du badge natif. Sur le kiosk, ajouter un guide, c’est ajouter un dossier. L’UI web de secours a encore besoin de l’avatar et d’une classe dans `avatar_motion.css`. Les `map_pin` (0..1) servent à l’overlay plan.
