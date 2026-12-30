# cam2_llm — serveur LLM MaixCAM 2

Processus Python sur la caméra : charge le pack Qwen 4k et expose un chat OpenAI.

Le lanceur Maix doit rester arrêté : le NPU ne se partage pas. `stop_launcher.sh`
appelle `systemctl stop launcher.service`, puis tue `launcher` et `launcher_daemon`
s’ils restent. Le service a `Restart=no` : le lanceur ne revient qu’au reboot.
Ne pas `systemctl disable` : le menu Maix doit revenir après un redémarrage.

```bash
# depuis le PC, après copie vers /root/welcomebot-cam2-llm
ssh root@<maixcam2> 'bash /root/welcomebot-cam2-llm/start_server.sh'
```

Santé : `GET http://<maixcam2>:8001/health`  
Chat : `POST http://<maixcam2>:8001/v1/chat/completions`

L’écran 640×480 affiche RAM, CMM, CPU, NPU, la phase, et le texte en cours de génération.

Le pack courant plafonne le **prefill** à 768 tokens. Les prompts WelcomeBot complets ne tiennent pas : l’overlay `.env.maixcam2` pointe vers `config/prompts_maixcam2/`.

Banc 0.5B / 1.5B 4k (charge, CMM, tok/s, extraits) : [`docs/maixcam2_qwen_bench.md`](../../docs/maixcam2_qwen_bench.md). Le 0.5B n’est pas utilisable pour le salon.
