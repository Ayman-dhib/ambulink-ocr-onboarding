<div align="center">

# 🪪 AmbuLink OCR Onboarding

**Extraction automatique des informations d'une fiche d'entreprise (français et arabe) en JSON**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Tesseract](https://img.shields.io/badge/Tesseract_OCR-4285F4?style=for-the-badge)
![JSON](https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white)

</div>

## Overview

Test pratique PFE 2026-2027 pour **AmbuLink (projet ING-02 – Onboarding intelligent par OCR)**. Le script lit une fiche d'entreprise en image et extrait le **nom de l'entreprise**, le **matricule fiscal** et l'**adresse**, en français comme en arabe. Toutes les données sont fictives.

## Démarche

1. Création de deux fiches d'entreprise fictives, en français et en arabe
2. Prétraitement de l'image avec OpenCV : niveaux de gris, agrandissement, réduction du bruit, noir et blanc
3. Lecture du texte avec Tesseract (modèle `fra` ou `ara`)
4. Extraction des champs : nom et adresse à partir de leur libellé, matricule à partir de son format (`1234567/A/M/000`)
5. Évaluation par comparaison avec les vraies valeurs (`ground_truth.json`)

```
image ──► OpenCV (nettoyage) ──► Tesseract (OCR) ──► extraction des champs ──► JSON ──► évaluation
```

## Résultats

| Fiche | Nom | Matricule | Adresse |
|---|---|---|---|
| Français | ✅ | ✅ | ✅ |
| Arabe | ✅ | ✅ | ✅ |

**Précision : 6/6 champs (100 %)** sur des images nettes. Une vraie photo donnerait probablement un score plus faible.

Exemple de sortie (`fiche_ar.json`) :

```json
{
  "nom_entreprise": "شركة النور للتجارة والتوزيع",
  "matricule_fiscal": "7654321/B/A/000",
  "adresse": "22 نهج الحرية. 1002 تونس, الجمهورية التونسية"
}
```

## Difficultés

- **Lecture de droite à gauche** : sur la fiche arabe, le matricule est lu dans un autre ordre (`B/A/000/7654321`). Une deuxième expression régulière reconnaît ce format et remet les éléments dans le bon ordre.
- **Lettres latines dans un texte arabe** : le modèle arabe lit « B/A » comme « 8/8 ». Si le matricule n'est pas trouvé, un second passage OCR avec le modèle anglais est fait pour ce champ.
- **Ponctuation arabe** : les virgules « ، » sont lues comme des points ; la ponctuation est ignorée lors de la comparaison.

## Getting started

Installer [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) avec les langues **French** et **Arabic**, puis :

```bash
pip install opencv-python pytesseract

python extract.py fiche_fr.png --lang fra
python extract.py fiche_ar.png --lang ara
python extract.py --eval
```

Ajouter `--debug` pour afficher le texte brut lu par l'OCR.

## Project structure

```
extract.py           prétraitement, OCR, extraction et évaluation
ground_truth.json    valeurs attendues pour l'évaluation
fiche_fr.png         fiche de test en français
fiche_ar.png         fiche de test en arabe
fiche_*.json         résultats extraits
```

---

Built by [Ayman Dhib](https://www.linkedin.com/in/ayman-dhib/)
