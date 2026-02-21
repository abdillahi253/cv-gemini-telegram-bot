import os
import re
import sys
import time
import json
import unicodedata
from google import genai
from google.genai import types
from docxtpl import DocxTemplate
from docx2pdf import convert
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEM_API_KEY"))

# Fonction pour lire le contenu d'un fichier
def lire_fichier(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()



# Lecture des fichiers texte pour l'offre d'emploi, le CV actuel et les projets actuels
if len(sys.argv) < 2:
    print("Usage: python main.py <offre_emploi.txt>")
    exit(1)
offre_emploi = lire_fichier(sys.argv[1])
cv_actuel = lire_fichier("cv_actuel.txt")
projets_actuels = lire_fichier("projets_actuels.txt")



# Instructions pour l'IA
instructions_gem = """
Tu es un expert RH. Adapte mon CV à l'offre d'emploi fournie, en mettant en avant les compétences et expériences les plus pertinentes.
1. Résume l'offre d'emploi en identifiant les compétences clés et les responsabilités.
2. Analyse mon CV actuel et mes projets pour extraire les éléments les plus pertinents.
3. Génère un nouveau CV en mettant en avant les compétences et expériences alignées avec l'offre d'emploi, tout en conservant une structure professionnelle et claire.
4. Assure-toi que le CV est concis, sans redondances, et qu'il met en valeur mes atouts pour le poste visé.
5. Avec un score ATS de plus de 90%, optimise le CV pour les systèmes de suivi des candidatures, en utilisant des mots-clés pertinents.
6. Fournis une section "À propos de moi" qui résumes uniquement mes motivations avec max 125 caractères.
7. fournie les expériences chez VNBit et La Poste dans des sections séparées, en mettant en avant les réalisations et compétences acquises dans chaque rôle.
8. Pour la partie projets, choisis les 2 projets les plus pertinents et resume-les en max 150 caractères chacun.
9. fais en sorte que ca tient dans une page A4 et que ca soit lisible et agréable à lire.
"""

# On définit la structure exacte que Gemini DOIT respecter
# C'est la magie du "Structured Output"
response_schema = {
    "type": "OBJECT",
    "properties": {
        "titre_poste": {"type": "STRING"},
        "a_propos": {"type": "STRING"},
        "hard_skills": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        },
        "projets_ia": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "titre": {"type": "STRING"},
                    "description": {"type": "STRING"}
                },
                "required": ["titre", "description"]
            }
        },
        "experience_vnbit": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        },
        "experience_laposte": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        }
    },
    "required": ["titre_poste", "a_propos", "hard_skills", "projets_ia", "experience_vnbit", "experience_laposte"]
}

#print("🧠 Le Gem Gemini analyse l'offre...")

# Appel à Gemini avec format JSON forcé
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=[offre_emploi, cv_actuel, projets_actuels],
    config=types.GenerateContentConfig(
        system_instruction=instructions_gem,
        response_mime_type="application/json",
        response_schema=response_schema,
    ),
)

# Conversion de la réponse JSON en dictionnaire Python
context = json.loads(response.text)

# Remplissage du CV Word
#print("📝 Création du fichier Word...")
doc = DocxTemplate("template_cv.docx")
doc.render(context)
print("💾 Sauvegarde du CV...")

titre_poste = context["titre_poste"].replace(" ", "_")
titre_poste = unicodedata.normalize('NFKD', titre_poste).encode('ASCII', 'ignore').decode('ASCII')
titre_poste = re.sub(r'[^a-zA-Z0-9_]', '', titre_poste)  # Supprimer les caractères non alphanumériques et non underscore

nom_fichier = f"CV_Abdillahi_{titre_poste}.docx"
doc.save(nom_fichier)
print("📄 CV word sauvegardé sous:", nom_fichier)

# Conversion en PDF
os.system(f'soffice --headless --convert-to pdf "{nom_fichier}"')
pdf_file = nom_fichier.replace(".docx", ".pdf")
if os.path.exists(pdf_file):
    print(pdf_file)
    os.remove(nom_fichier)
    