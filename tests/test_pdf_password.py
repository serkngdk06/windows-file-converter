# -*- coding: utf-8 -*-
"""PDF'e şifre koyma / şifre kaldırma testleri.

  python -m unittest discover -s tests -v
"""
import sys
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "uygulama"))

import pymupdf as fitz  # noqa: E402
import donustur  # noqa: E402


class PdfSifreTest(unittest.TestCase):
    def setUp(self):
        donustur.DIL = "tr"  # hata mesajları dil ayarından bağımsız sabit kalsın
        self._gecici = tempfile.TemporaryDirectory()
        self.klasor = Path(self._gecici.name)

    def tearDown(self):
        self._gecici.cleanup()

    def _pdf(self, ad="ornek.pdf", metin="Merhaba PDF"):
        yol = self.klasor / ad
        with fitz.open() as pdf:
            pdf.new_page().insert_text((72, 72), metin)
            pdf.save(str(yol))
        return yol

    def _metin(self, yol, sifre=None):
        with fitz.open(str(yol)) as pdf:
            if sifre is not None:
                self.assertTrue(pdf.authenticate(sifre))
            return pdf[0].get_text().strip()

    def test_islem_kayitli(self):
        for anahtar in ("pdfsifrele", "pdfsifrekaldir"):
            self.assertIn(anahtar, donustur.ISLEM)
            self.assertIn(anahtar, donustur.YAPICILAR)
            self.assertTrue(donustur.PDF <= donustur.ISLEM[anahtar].uzantilar)
        anahtarlar = [i.anahtar for i in donustur.uygun_islemler(["a.pdf"])]
        self.assertIn("pdfsifrele", anahtarlar)
        self.assertIn("pdfsifrekaldir", anahtarlar)

    def test_sifrele_ve_kaldir(self):
        kaynak = self._pdf()
        korumali = donustur.yap_pdfsifrele(kaynak, {"pdf_sifre": "gizli"})
        self.assertEqual(korumali.name, "ornek_sifreli.pdf")
        with fitz.open(str(korumali)) as pdf:
            self.assertTrue(pdf.needs_pass)
            self.assertEqual(pdf.authenticate("yanlis"), 0)
        self.assertEqual(self._metin(korumali, "gizli"), "Merhaba PDF")

        acik = donustur.yap_pdfsifrekaldir(korumali, {"pdf_sifre": "gizli"})
        self.assertEqual(acik.name, "ornek_sifreli_sifresiz.pdf")
        with fitz.open(str(acik)) as pdf:
            self.assertFalse(pdf.needs_pass)
        self.assertEqual(self._metin(acik), "Merhaba PDF")

    def test_unicode_sifre(self):
        kaynak = self._pdf()
        korumali = donustur.yap_pdfsifrele(kaynak, {"pdf_sifre": "şifre123"})
        self.assertEqual(self._metin(korumali, "şifre123"), "Merhaba PDF")
        acik = donustur.yap_pdfsifrekaldir(korumali, {"pdf_sifre": "şifre123"})
        self.assertEqual(self._metin(acik), "Merhaba PDF")

    def test_sifre_gerekli(self):
        kaynak = self._pdf()
        with self.assertRaises(RuntimeError) as hata:
            donustur.yap_pdfsifrele(kaynak, {})
        self.assertEqual(str(hata.exception), donustur._("pdf_sifre_gerekli"))

    def test_yanlis_sifre(self):
        kaynak = self._pdf()
        korumali = donustur.yap_pdfsifrele(kaynak, {"pdf_sifre": "gizli"})
        with self.assertRaises(RuntimeError) as hata:
            donustur.yap_pdfsifrekaldir(korumali, {"pdf_sifre": "yanlis"})
        self.assertEqual(str(hata.exception), donustur._("pdf_sifre_yanlis"))

    def test_sifresiz_pdf(self):
        kaynak = self._pdf()
        with self.assertRaises(RuntimeError) as hata:
            donustur.yap_pdfsifrekaldir(kaynak, {"pdf_sifre": "gizli"})
        self.assertEqual(str(hata.exception), donustur._("pdf_sifresiz"))

    def test_isle_akisi(self):
        kaynak = self._pdf()
        tamam, hatalar = donustur.isle("pdfsifrele", [kaynak], ayar_ek={"pdf_sifre": "gizli"})
        self.assertEqual(hatalar, [])
        self.assertEqual(len(tamam), 1)
        tamam, hatalar = donustur.isle("pdfsifrekaldir", tamam, ayar_ek={"pdf_sifre": "gizli"})
        self.assertEqual(hatalar, [])
        with fitz.open(str(tamam[0])) as pdf:
            self.assertFalse(pdf.needs_pass)


if __name__ == "__main__":
    unittest.main()
