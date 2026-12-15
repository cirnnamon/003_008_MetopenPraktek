# Sistem Pembelajaran Adaptif Struktur Data

Amalia Khoerina (241524003) dan Diaz Putri Izzatunnisa (241524008), D4 Teknik Informatika POLBAN.

## Menjalankan (Python 3.10+)
    pip install -r requirements.txt
    python code/generate_data.py   # data sintetis, seed 42
    python code/analysis.py        # hasil di outputs/hasil.json
    python code/main.py            # demo diagnosis
    python -m pytest

## Keterbatasan
- Seluruh data **sintetis**; efek antarkelompok berasal dari asumsi di `generate_data.py`.
  Hasil analisis bukan bukti efektivitas.
- Butir soal pada `data/item_bank.csv` masih placeholder dan harus diganti soal asli yang divalidasi dosen.
