# Pemeriksaan paket

Jalankan dari direktori utama paket:

```bash
python -m pip install jsonschema
python -m pip install -r ontology/requirements-validation.txt
python product/validate_contracts.py
python knowledge/verify_knowledge_spec.py
python ontology/validate_ontology.py
python validation/validate_handoff.py
```

Java diperlukan untuk harness ontology. Requirements ontology merekam lingkungan smoke test, bukan dependency produksi yang wajib dipakai. Jika memakai instalasi Python terisolasi, `ZAKAT_TEST_DEPS` dapat menunjuk direktori paket tersebut. `ZAKAT_HERMIT_JAR` merupakan override eksplisit, bukan syarat untuk penggunaan standar bundled JAR.

`final_self_evaluation.json` membedakan pemeriksaan aktual dari acceptance bisnis yang belum dijalankan. `document_quality_report.json` mencatat pemeriksaan PDF dan workbook. Scope pengujian harus dibaca bersama angkanya. Menjalankan ulang harness memperbarui waktu pada laporan; MANIFEST merupakan hash snapshot saat diserahkan.

RDF/XML dan Turtle dapat memiliki lexical form decimal berbeda (misalnya0 dan0.0). Pemeriksaan padanan hanya menormalisasi nilai xsd:decimal yang setara; tidak mengabaikan perbedaan node, tipe, atau properti.
