import csv, json, os
from datetime import datetime
from typing import List, Dict

class PracticeReportExporter:
    def __init__(self, export_dir: str = "exports"):
        self.export_dir = export_dir
        os.makedirs(self.export_dir, exist_ok=True)

    def export_sessions_csv(self, username: str, sessions: List[Dict[str, object]]) -> str:
        filepath = os.path.join(self.export_dir, f"eco_report_{username}.csv")
        with open(filepath, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "score", "eco_rating"], delimiter=";")
            writer.writeheader()
            for row in sessions:
                writer.writerow({"id": row.get("id", ""), "score": row.get("score", 0), "eco_rating": row.get("eco_rating", 0.0)})
        return filepath

    def export_analytics_json(self, summary_data: Dict[str, object]) -> str:
        filepath = os.path.join(self.export_dir, "campus_esg_summary.json")
        with open(filepath, mode="w", encoding="utf-8") as f:
            json.dump({"organization": "МУИВ", "system": "Эко-Прорыв", "metrics": summary_data}, f, ensure_ascii=False, indent=2)
        return filepath

    def generate_student_certificate_txt(self, full_name: str, total_score: int, eco_index: float) -> str:
        filepath = os.path.join(self.export_dir, "student_certificate.txt")
        lines = [
            "МОСКОВСКИЙ УНИВЕРСИТЕТ ИМЕНИ С.Ю. ВИТТЕ (МУИВ)",
            "СЕРТИФИКАТ ПРОХОЖДЕНИЯ ИС «ЭКО-ПРОРЫВ»",
            f"Обучающийся: {full_name}",
            f"Суммарный счёт: {total_score} баллов | Индекс: {eco_index:.1f}/100.0",
            f"Дата: {datetime.now().strftime('%d.%m.%Y')}"
        ]
        with open(filepath, mode="w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return filepath
