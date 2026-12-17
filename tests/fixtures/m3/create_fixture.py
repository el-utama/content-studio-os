"""Reference copy for the eight-scene production smoke test."""
import json
from pathlib import Path

VISUALS = ["label", "search", "instructions", "calendar", "package", "storage", "notes", "check"]

COPY = [
    ("Cek label sebelum memakai", ["Cek label"], "Mulai dari informasi pada kemasan."),
    ("Cari nama produknya", ["nama produknya"], "Pastikan kemasan sesuai dengan produk yang dibutuhkan."),
    ("Baca petunjuk penggunaan", ["petunjuk"], "Ikuti petunjuk yang tercantum pada label."),
    ("Perhatikan tanggal kedaluwarsa", ["kedaluwarsa"], "Periksa tanggal yang tercetak pada kemasan."),
    ("Cek kondisi kemasan", ["kondisi"], "Jika rusak atau bocor, pisahkan untuk diperiksa."),
    ("Simpan sesuai petunjuk", ["sesuai petunjuk"], "Gunakan petunjuk penyimpanan pada label."),
    ("Catat bila ada masalah", ["Catat"], "Laporkan label yang tidak terbaca kepada penanggung jawab."),
    ("Biasakan cek sebelum pakai", ["cek"], "Periksa label setiap kali akan menggunakan produk."),
]


def fixture(format):
    scenes = []
    for i, (headline, accents, body) in enumerate(COPY):
        scenes.append({"id": f"s{i+1}", "role": "hook" if i == 0 else
                       "payoff" if i == 7 else "detail", "headline": headline,
                       "accents": accents, "body": body, "narration": None,
                       "start": i * 9 if format == "video" else None,
                       "end": (i + 1) * 9 if format == "video" else None,
                       "visual": VISUALS[i], "motion": None, "asset_ids": []})
    return {"schema_version": "1.0", "project_id": "m3-demo", "revision": 1,
            "content_id": "label-check", "language": "id", "format": format,
            "duration_seconds": 72 if format == "video" else None, "scenes": scenes,
            "hook": COPY[0][0], "payoff_scene": "s8", "claim_evidence_map": []}


if __name__ == "__main__":
    for kind in ("video", "carousel"):
        Path(__file__).with_name(kind + ".json").write_text(
            json.dumps(fixture(kind), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
