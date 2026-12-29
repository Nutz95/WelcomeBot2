# WelcomeBot — index

Index vivant des modules / responsabilités. Mettre à jour à chaque ajout de fichier produit.
Commité avec `Agent.md` et `plans/` pour survivre aux changements de PC.

## Python

| Surface | Version |
|---------|---------|
| Hôte PC / Pi | 3.14 (`.python-version`, `0_setup.ps1`) |
| MaixCam1/2 device | 3.13 |

## Scripts

| Path | Rôle |
|------|------|
| `0_setup.ps1` | Venv **3.14** + deps |
| `0_setup_rpi.ps1` | SSH key → Pi + install Mosquitto (`WELCOMEBOT_RPI_*`) |
| `0_setup_maixcam2.ps1` | SSH key → MaixCAM 2 (`WELCOMEBOT_MAIXCAM2_*`, refuse cam1) |
| `1_start_app.ps1` | Charge `.env` puis un overlay `.env.<profil>`, boot uvicorn |
| `scripts/common/Select-LlmProfile.ps1` | Menu des overlays `.env.*` présents |
| `1_terminal2Rpi.ps1` | SSH Pi / remote cmd / `-Upload` script |
| `2_deploy_to_rpi.ps1` | Deploy + fusion overlay LLM + start Pi **:8080** (`welcomebot` / `-bg` / `-stop`) |
| `run_tests.ps1` | Gate tests |
| `3_package_and_deploy_maixcam.ps1` | Package + install launcher app `/maixapp/apps/welcomebot` |
| `Deploy-MaixCam.ps1` | Zip+scp `cam1_gesture/` (`-InstallApp` = launcher) |
| `Package-MaixCam.ps1` | `maixtool release` / zip sans MaixVision |
| `scripts/common/Import-DotEnv.ps1` | Charge `.env` (process env gagne) |
| `scripts/common/Resolve-WelcomeBotVenv.ps1` | Chemin python venv |
| `scripts/common/Resolve-MaixCam2Ssh.ps1` | Hôtes SSH MaixCAM 2 (Wi-Fi / USB), refuse cam1 |
| `scripts/common/Write-Step.ps1` | Logs d’étape |
| `tools/maixcam2_pulsar2/` | Rebuild Docker Pulsar2 Qwen 1.5B/0.5B 4k + mesure KV |
| `tools/simulate_student_journey.py` | Parcours visiteur simulé jusqu’au finish |

## Hôte `welcomebot/`

| Module | Responsabilité |
|--------|----------------|
| `app_factory` | FastAPI factory + static mount |
| `routes_attract` | Page Idle / attract HTMX |
| `map_pin` | Coords plan normalisées |
| `stand_record` | Stand typé |
| `persona_pair` | Avatar+alias pairé |
| `stands_loader` | YAML → stands |
| `personas_loader` | YAML → personas |
| `flow_loader` / `dialogue_session` / `kiosk_dialogue` | Parcours visiteur, reset, timeouts |
| `openai_chat_client` / `lmstudio_client` / `loaded_model_client` / `health_catalog` / `health_parser` / `llm_health` | Chat OpenAI partagé, charge LM Studio, santé Basalt ou caméra |
| `prompt_profile` / `briefing_clip` / `llm_runtime_env` / `reasoning_effort` | Overlay compact caméra, clip briefing, budgets runtime, efforts |
| `language_guard` | Français réel, accords, mots interdits, une réécriture si besoin |
| `stand_profiler` / `stand_profile_text` | Analyse des stands au démarrage (familles, traits, stratégie) |
| `static/finish_panel.js` / `timeout_meter.js` | Conseil final, carte des stands, compteurs de redémarrage |
| `routes_session` | `GET /api/session`, `POST /api/session/choose` |
| `repo_paths` | Racine repo / config |
| `config_path_templates` | Dossier Jinja |

## Device `maixcam/`

| Path | Rôle |
|------|------|
| `cam1_gesture/main.py` | Entrypoint MaixVision — MJPEG + digit MQTT + 21 landmarks |
| `cam2_depth/` | Réservé MaixCam2 profondeur / YOLO |
| `cam2_llm/` | Serveur HTTP OpenAI du pack Qwen 4k |
| `README.md` | Layout + packaging MaixVision |

## Config

| Path | Rôle |
|------|------|
| `config/stands.yaml` | Seed démo stands + `map_pin` |
| `config/personas.yaml` | Seed avatar+alias |
| `config/flow.yaml` | Textes d'écran, timeouts, choix reset |
| `config/language.yaml` | Mots à éviter et formes françaises à préférer |
| `config/llm/` | Schéma JSON et paramètres attendus du modèle |
| `config/prompts/` | Prompts éditables |
| `config/prompts_maixcam2/` | Prompts compacts pour le prefill 768 de la caméra |

## Tests

| Path | Rôle |
|------|------|
| `tests/quality/test_guardrails.py` | SOLID fail-closed |
| `tests/test_stands_loader.py` | Charge stands démo |
| `tests/test_personas_loader.py` | Charge personas démo |
