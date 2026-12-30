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
| `1_start_kiosk.ps1` | Charge `.env` et ouvre la fenêtre native pygame |
| `scripts/common/Select-LlmProfile.ps1` | Menu des overlays `.env.*` présents |
| `1_terminal2Rpi.ps1` | SSH Pi / remote cmd / `-Upload` script |
| `2_deploy_to_rpi.ps1` | Deploy + overlay LLM + start Pi **:8080** (`welcomebot` / `-kiosk` / `-stop`) |
| `4_run_rpi_sh.ps1` | Upload un `.sh` local, convertit en LF, exécute sur le Pi |
| `scripts/rpi/check_pi_power.sh` | Throttle / clocks / undervoltage du Pi |
| `scripts/rpi/install_launchers.sh` | Launchers Pi + icônes portrait CW / CCW / paysage |
| `run_tests.ps1` | Gate tests |
| `3_package_and_deploy_maixcam.ps1` | Package + install launcher app `/maixapp/apps/welcomebot` |
| `Deploy-MaixCam.ps1` | Zip+scp `cam1_gesture/` (`-InstallApp` = launcher) |
| `Package-MaixCam.ps1` | `maixtool release` / zip sans MaixVision |
| `scripts/common/Import-DotEnv.ps1` | Charge `.env` (process env gagne) |
| `scripts/common/Resolve-WelcomeBotVenv.ps1` | Chemin python venv |
| `scripts/common/Resolve-MaixCam2Ssh.ps1` | Hôtes SSH MaixCAM 2 (Wi-Fi / USB), refuse cam1 |
| `scripts/common/Write-Step.ps1` | Logs d’étape |
| `tools/maixcam2_pulsar2/` | Rebuild Docker Pulsar2 Qwen 1.5B/0.5B 4k + mesure KV |
| `docs/maixcam2_qwen_bench.md` | Référence bench 0.5B / 1.5B sur MaixCAM2 |
| `tools/simulate_student_journey.py` | Parcours visiteur simulé jusqu’au finish |

## Hôte `welcomebot/`

| Module | Responsabilité |
|--------|----------------|
| `app_factory` | FastAPI factory + static mount + métriques MQTT mode web |
| `kiosk_main` / `kiosk_async_loop` / `kiosk_session_pump` / `kiosk_loop` / `kiosk_painter` / `kiosk_paint_input` | Fenêtre native pygame ; MQTT, boot LLM et ticker au composition root, pump = snapshots |
| `open_output_layout` / `wlr_output_layout` / `subprocess_wlr_randr` | Remet HDMI en landscape natif ; le kiosk tourne le cadre en GPU |
| `open_frame_presenter` / `fallback_frame_presenter` / `sdl_frame_presenter` / `software_frame_presenter` / `pygame_display_size` | Présentation à la résolution active, rotation portrait GPU ou repli logiciel si l'ouverture GPU échoue |
| `preview_mode` / `open_preview_source` / `mjpeg_preview_client` / `urllib_mjpeg_opener` / `preview_painter` / `wire_skeleton_painter` / `silhouette_painter` / `pose_bones` / `pose_point_mapper` / `chip_painter` / `timeout_painter` / `finish_painter` / `guide_badge_painter` / `wait_painter` / `wait_buddy_painter` | Flux MJPEG kiosk, squelette filaire ou silhouette, pastilles, timeout, plan de fin, badge guide, buddy d'attente |
| `gesture_store` / `system_clock` / `mqtt_gesture_bridge` / `paho_mqtt_pose_client` | Dernière pose MQTT ; expire après 1,5 s sans nouveau sample |
| `cam_stream_url` / `welcome_app_state` | URL MJPEG exigée seulement par le web et le kiosk caméra ; état FastAPI typé |
| `host_metrics_*` | Probe CPU/RAM/GPU et publication `welcomebot/host/metrics` |
| `routes_attract` | Page Idle / attract HTMX |
| `map_pin` | Coords plan normalisées |
| `stand_record` | Stand typé |
| `persona_pair` | Avatar+alias pairé |
| `stands_loader` | YAML → stands |
| `guides_loader` / `loaded_guides` / `motion_params` / `motion_params_loader` / `guide_motion_factory` / `wave_motion` / `spin_motion` / `guide_motion_catalog` | Dossiers `config/guides/<id>/persona.yaml` → personas et mouvements |
| `yaml_fields` | Lecture YAML validée : scalaires, listes et mappings imbriqués |
| `rgb_color` / `pygame_ink` / `layout_spacing` | Couleurs typées, dessin pygame à la frontière, tokens de mise en page |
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
| `cam1_gesture/main.py` | Entrypoint MaixVision — MJPEG + pose MQTT + 17 landmarks |
| `cam1_gesture/mqtt_broker_settings.py` | Broker MQTT : env, `mqtt.env`, défaut USB |
| `cam2_depth/` | Réservé MaixCam2 profondeur / YOLO |
| `cam2_llm/` | Serveur HTTP OpenAI du pack Qwen 4k |
| `README.md` | Layout + packaging MaixVision |

## Config

| Path | Rôle |
|------|------|
| `config/stands.yaml` | Seed démo stands + `map_pin` |
| `config/guides/<id>/persona.yaml` | Seed avatar+alias+mouvement |
| `config/flow.yaml` | Textes d'écran, timeouts, choix reset |
| `config/language.yaml` | Mots à éviter et formes françaises à préférer |
| `config/llm/` | Schéma JSON et paramètres attendus du modèle |
| `config/prompts/` | Prompts éditables |
| `config/prompts_maixcam2/` | Prompts compacts pour le prefill 768 de la caméra |

## Tests

| Path | Rôle |
|------|------|
| `tests/quality/test_guardrails.py` | SOLID fail-closed |
| `tests/test_stands_loader.py` / `test_yaml_fields.py` | Charge stands démo et rejette les nœuds YAML invalides |
| `tests/test_guides_loader.py` / `test_guide_badge_motion.py` | Charge les dossiers guides démo et le catalogue CSS |
| `tests/test_host_metrics.py` | Payload MQTT des métriques hôte |
| `tests/test_display_layout.py` | Frames landscape / portrait_cw / portrait_ccw |
| `tests/test_choice_hold.py` / `test_choice_geometry.py` | Hold et secteurs de la jauge native |
| `tests/test_kiosk_loop.py` / `test_kiosk_painter.py` / `test_wait_overlay.py` / `test_finish_chrome.py` | Boucle native, chrome, voile d'attente, écran de fin |
| `tests/test_preview_painter.py` / `test_mjpeg_preview_client.py` / `test_open_preview_source.py` | JPEG caméra, squelette filaire, reconnexion MJPEG |
| `tests/test_hdmi_output_layout.py` / `test_fallback_frame_presenter.py` | HDMI landscape et repli présentateur |
| `tests/test_paint_stamp.py` / `test_pose_mqtt_parser.py` / `test_gesture_store.py` / `test_mqtt_gesture_bridge.py` / `test_cam_stream_url.py` / `test_app_settings.py` / `test_kiosk_session_pump.py` / `test_welcome_state.py` | Stamp de paint, pose MQTT, expiration du store, pont MQTT, URL caméra, settings sans caméra, pump, état FastAPI |
