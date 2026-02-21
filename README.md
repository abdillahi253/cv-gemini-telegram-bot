# Générateur de CV Automatisé avec IA et Telegram

## Description

Ce projet permet de générer automatiquement un CV personnalisé en PDF à partir d’une offre d’emploi, d’un CV actuel et de projets, grâce à l’IA Gemini. Un bot Telegram permet d’envoyer une offre d’emploi et de recevoir le CV PDF directement.

## Fonctionnalités

- Génération de CV Word et PDF à partir de fichiers texte.
- Adaptation du CV à l’offre d’emploi via Gemini (Google Generative AI).
- Conversion automatique en PDF.
- Bot Telegram pour interaction et génération à distance.

## Installation

1. Clone le projet :
   ```sh
   git clone <url_du_repo>
   cd perso-cv
   ```

2. Installe les dépendances :
   ```sh
   pip install -r requirements.txt
   ```

3. Configure le fichier `.env` :
   ```
   GEM_API_KEY=ta_cle_api_gemini
   ```

4. Prépare les fichiers :
   - `cv_actuel.txt` : CV actuel (texte).
   - `projets_actuels.txt` : Projets (texte).
   - `template_cv.doocx`: la template du CV en word.

## Utilisation

### Génération locale

```sh
python main.py offre_emploi.txt
```
Le PDF généré sera affiché à la fin.

### Bot Telegram

1. Configure le token dans `bot.py`.
2. Lance le bot :
   ```sh
   nohup python bot.py &
   ```
3. Envoie une offre d’emploi (texte ou fichier) au bot sur Telegram, il te renverra le CV PDF.

## Dépendances

- python-dotenv
- docxtpl
- docx2pdf
- google-generativeai

## Notes

- Pour la conversion PDF sur macOS, Word doit être installé et autorisé, ou utiliser LibreOffice.
- Le bot fonctionne en écoute continue et peut être lancé en background.
