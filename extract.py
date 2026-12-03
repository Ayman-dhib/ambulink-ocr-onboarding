import argparse
import json
import re
from difflib import SequenceMatcher
from pathlib import Path

import cv2
import pytesseract

WINDOWS_TESSERACT = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
if WINDOWS_TESSERACT.exists():
    pytesseract.pytesseract.tesseract_cmd = str(WINDOWS_TESSERACT)

LABELS = {
    "fra": {"name": r"raison\s*sociale|d[ée]nomination", "address": r"adresse"},
    "ara": {"name": r"الاسم\s*التجاري|التسمية", "address": r"العنوان"},
}
OTHER_FIELDS = re.compile(r"forme|date|capital|g[ée]rant|activit|t[ée]l|mail|matricule|"
                          r"الشكل|تاريخ|رأس|المسير|النشاط|الهاتف|المعرف", re.I)

SEP = r"\s*[/|\\]\s*"
TAX_ID = re.compile(rf"(\d{{7}}){SEP}([A-Z]){SEP}([A-Z]){SEP}(\d{{3}})")
TAX_ID_RTL = re.compile(rf"([A-Z]){SEP}([A-Z]){SEP}(\d{{3}}){SEP}(\d{{7}})")


def clean_image(path):
    image = cv2.imread(str(path))
    if image is None:
        raise FileNotFoundError(f"Image introuvable : {path}")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if gray.shape[1] < 1800:
        ratio = 1800 / gray.shape[1]
        gray = cv2.resize(gray, None, fx=ratio, fy=ratio, interpolation=cv2.INTER_CUBIC)
    gray = cv2.medianBlur(gray, 3)
    _, black_white = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return black_white


def read_lines(image, lang):
    text = pytesseract.image_to_string(image, lang=lang, config="--psm 6")
    return [line.strip() for line in text.splitlines() if line.strip()]


def find_tax_id(lines):
    text = " ".join(lines).upper()
    match = TAX_ID.search(text)
    if match:
        return "/".join(match.groups())
    match = TAX_ID_RTL.search(text)
    if match:
        letter1, letter2, code, number = match.groups()
        return f"{number}/{letter1}/{letter2}/{code}"
    return None


def find_field(lines, label, multiline=False):
    for i, line in enumerate(lines):
        if re.search(label, line, re.I) and ":" in line:
            value = line.split(":", 1)[1].strip()
            if multiline:
                for next_line in lines[i + 1:]:
                    if ":" in next_line or OTHER_FIELDS.search(next_line):
                        break
                    value += ", " + next_line
            return value.strip(" ,") or None
    return None


def extract(path, lang):
    image = clean_image(path)
    lines = read_lines(image, lang)
    tax_id = find_tax_id(lines)
    if tax_id is None and lang == "ara":
        tax_id = find_tax_id(read_lines(image, "eng"))
    result = {
        "nom_entreprise": find_field(lines, LABELS[lang]["name"]),
        "matricule_fiscal": tax_id,
        "adresse": find_field(lines, LABELS[lang]["address"], multiline=True),
    }
    return result, lines


def simplify(text):
    return re.sub(r"[\s,.;،]+", " ", (text or "").lower()).strip()


def evaluate(truth_file="ground_truth.json"):
    sheets = json.loads(Path(truth_file).read_text(encoding="utf-8"))
    correct, total, similarities = 0, 0, []
    print(f"{'image':<16}{'champ':<18}{'exact':<7}{'similarité':<11}extrait")
    for sheet in sheets:
        extracted_file = Path(sheet["image"]).with_suffix(".json")
        if not extracted_file.exists():
            print(f"{extracted_file} manquant : lancez d'abord python extract.py {sheet['image']} --lang {sheet['lang']}")
            continue
        result = json.loads(extracted_file.read_text(encoding="utf-8"))
        for field, expected in sheet["expected"].items():
            found = result[field]
            exact = simplify(found) == simplify(expected)
            score = SequenceMatcher(None, simplify(found), simplify(expected)).ratio()
            correct += exact
            total += 1
            similarities.append(score)
            print(f"{sheet['image']:<16}{field:<18}{'oui' if exact else 'non':<7}{score:<11.0%}{found}")
    if total == 0:
        return
    print(f"\nPrécision exacte : {correct}/{total} champs = {correct / total:.0%}")
    print(f"Similarité moyenne : {sum(similarities) / len(similarities):.0%}")


def save_json(result, image_path):
    output = json.dumps(result, ensure_ascii=False, indent=2)
    Path(image_path).with_suffix(".json").write_text(output, encoding="utf-8")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extraction OCR d'une fiche d'entreprise")
    parser.add_argument("image", nargs="?")
    parser.add_argument("--lang", default="fra", choices=["fra", "ara"])
    parser.add_argument("--eval", action="store_true")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    if args.eval:
        evaluate()
    elif args.image:
        result, lines = extract(args.image, args.lang)
        if args.debug:
            print("\n".join(lines), "\n" + "-" * 40)
        print(save_json(result, args.image))
    else:
        parser.print_help()
