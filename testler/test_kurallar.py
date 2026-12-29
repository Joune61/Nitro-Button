"""Plandaki kabul testlerinin oyunsuz denenebilen kısmı. Çalıştırma: python -m unittest discover -s testler"""
import unittest
from oyun_taklidi import Oyun


class Cekirdek(unittest.TestCase):
    def test_tam_gaz_shift_yalnizca_nitro(self):
        o = Oyun()
        o.surdur(1, "W")
        o.surdur(2, "W", "LSHIFT")
        self.assertGreater(o.nitro_sn, 1.8)
        self.assertEqual(o.korna_sn, 0)
        o.surdur(1, "W")
        self.assertLess(o.nitro_sn, 0.05)
        self.assertEqual((o.korna_sn, o.gazsiz_sn), (0, 0))

    def test_tam_gaz_korna_yalnizca_korna(self):
        for tus in ("N", "G"):  # portun korna tuşu ne olursa olsun
            for kare in (1 / 30, 1 / 60, 1 / 144):
                with self.subTest(tus=tus, kare=kare):
                    o = Oyun(korna_tusu=tus, kare=kare)
                    o.surdur(1, "W")
                    o.surdur(3, "W", tus)
                    self.assertEqual((o.nitro_sn, o.korna_kopmasi), (0, 0))
                    self.assertGreater(o.korna_sn, 2.85)
                    self.assertLess(o.gazsiz_sn, 0.17)

    def test_gazsiz_shift_ve_korna(self):
        o = Oyun()
        o.surdur(1, "LSHIFT")
        self.assertEqual((o.nitro_sn, o.korna_sn), (0, 0))
        o.surdur(1, "N")
        self.assertGreater(o.korna_sn, 0.95)
        o.surdur(2, "N", "W")  # korna çalarken gaza basılırsa korna sürer, gaz kesilmez
        self.assertEqual((o.nitro_sn, o.korna_kopmasi, o.gazsiz_sn), (0, 0, 0))
        self.assertFalse(o.dokundu())

    def test_ikisi_birlikte_yalnizca_nitro(self):
        o = Oyun()
        o.surdur(1, "W")
        o.surdur(1, "W", "N")
        o.surdur(1, "W", "N", "LSHIFT")
        self.assertGreater(o.nitro_sn, 0.8)
        self.assertLess(o.korna_sn, 0.05)
        o.surdur(1, "W", "N")  # Shift bırakılınca korna geri gelir
        self.assertLess(o.nitro_sn, 0.05)
        self.assertGreater(o.korna_sn, 0.7)

    def test_nitro_surerken_kornaya_basmak_kesmez(self):
        o = Oyun()
        o.surdur(1, "W")
        o.surdur(1, "W", "LSHIFT")
        o.surdur(1, "W", "LSHIFT", "N")
        self.assertGreater(o.nitro_sn, 0.98)

    def test_bas_ayari(self):
        o = Oyun(nitro_ayari="bas")
        o.surdur(1, "W")
        o.surdur(0.3, "W", "LSHIFT")
        o.surdur(2, "W")
        self.assertGreater(o.nitro_sn, 1.95)  # bırakınca sürer
        o.surdur(0.3, "W", "LSHIFT")
        o.surdur(1, "W")
        self.assertEqual(o.nitro_sn, 0)

    def test_sarj_bitince(self):
        o = Oyun()
        o.sarj = 0
        o.surdur(1, "W")
        o.surdur(1, "W", "LSHIFT")
        self.assertEqual((o.nitro_sn, o.korna_sn), (0, 0))


class OyundaBulunanlar(unittest.TestCase):
    """29 Aralık 2026, 0.1.0 oyunda denenince çıkan iki sorun."""

    def test_tus_bilinince_nitro_hic_parlamaz(self):
        for ogrenme in (("N",), ("W", "N")):  # önce gazsız ya da gazlı bir korna
            with self.subTest(ogrenme):
                o = Oyun(nitro_gecikme=0)
                o.surdur(1, *ogrenme[:-1])
                o.surdur(0.5, *ogrenme)
                self.assertLess(o.nitro_sn, 0.06)
                for _ in range(5):
                    o.surdur(0.5, "W")
                    o.surdur(1, "W", "N")
                    self.assertEqual(o.nitro_sn, 0)
                    self.assertGreater(o.korna_sn, 0.85)

    def test_uzun_korna_oyundaki_gibi_susar_ve_gaz_bir_kez_kesilir(self):
        for sinir in ("ses", "eylem"):
            with self.subTest(sinir):
                o = Oyun(nitro_gecikme=0, korna_siniri=sinir, horn_key="N")
                o.surdur(1, "W")
                o.surdur(35, "W", "N")
                self.assertAlmostEqual(o.korna_sn, 10, delta=0.2)
                self.assertEqual(o.nitro_sn, 0)
                self.assertLess(o.gazsiz_sn, 0.17)

    def test_ogrenilen_tus_saklanir(self):
        o = Oyun()
        self.assertEqual(o.ayarlar["horn_key"], "auto")
        o.surdur(1, "W")
        o.surdur(0.3, "W", "A", "N")
        o.surdur(0.3)
        self.assertEqual(o.ayarlar["horn_key"], "N")
        yeni = Oyun(nitro_gecikme=0, **o.ayarlar)
        yeni.surdur(1, "W")
        yeni.surdur(1, "W", "N")
        self.assertEqual(yeni.nitro_sn, 0)

    def test_ikinci_korna_tusu_eklenir(self):
        o = Oyun(horn_key="G")
        o.surdur(1, "N")
        self.assertEqual(o.ayarlar["horn_key"], "G N")

    def test_belirsizse_ogrenilmez(self):
        o = Oyun()
        o.surdur(1, "N", "Q")
        self.assertEqual(o.ayarlar["horn_key"], "auto")

    def test_yanlis_tus_gazi_kesip_durmaz(self):
        o = Oyun(horn_key="Q")
        o.surdur(1, "W")
        o.surdur(5, "W", "Q")
        self.assertLess(o.gazsiz_sn, 0.17)


class Kapsam(unittest.TestCase):
    def test_kapsam_disinda_dokunulmaz(self):
        for degisen in ({"arabada": False}, {"surucu": False}, {"model": "0xMOTOR"}, {"nitrolu": False},
                        {"model": "0xDOZER", "sinif": 10}, {"model": "0xDOZER", "sinif": 11}):
            with self.subTest(degisen):
                o = Oyun()
                o.durum.update(degisen)
                o.surdur(1, "W")
                o.surdur(1, "W", "LSHIFT")
                o.surdur(1, "W", "N")
                self.assertFalse(o.dokundu())

    def test_basarken_inmek(self):
        o = Oyun()
        o.surdur(1, "W")
        o.surdur(1, "W", "LSHIFT")
        o.durum["arabada"] = False
        o.surdur(0.1, "LSHIFT")
        o.cagrilar.clear()
        o.surdur(1, "LSHIFT")
        self.assertFalse(o.dokundu())

    def test_ekran_acikken_nitro_yok(self):
        for ekran in ("duraklatildi", "telefon", "cark"):
            with self.subTest(ekran):
                o = Oyun()
                o.durum[ekran] = True
                o.surdur(1, "W")
                o.surdur(1, "W", "LSHIFT")
                o.surdur(1, "W", "N")
                self.assertFalse(o.dokundu())

    def test_nitro_surerken_menu_acilirsa_birakilir(self):
        o = Oyun()
        o.surdur(1, "W")
        o.surdur(1, "W", "LSHIFT")
        o.durum["duraklatildi"] = True
        o.surdur(1, "W", "LSHIFT")
        self.assertLess(o.nitro_sn, 0.05)
        self.assertEqual(o.korna_sn, 0)

    def test_gercek_kol_degismez(self):
        o = Oyun()
        o.surdur(1, "RT")
        o.surdur(1, "RT", "L3")
        self.assertGreater(o.nitro_sn, 0.85)
        self.assertFalse(o.dokundu())

    def test_sanal_kol_kullanan_portta_korna_yine_ayrilir(self):
        o = Oyun()
        o.surdur(1, "W", "RT")
        o.surdur(1, "W", "RT", "N")
        self.assertEqual(o.nitro_sn, 0)
        self.assertGreater(o.korna_sn, 0.8)


class BaskaSistem(unittest.TestCase):
    def dene(self, **ayarlar):
        o = Oyun(baska_sistem="B", **ayarlar)
        o.surdur(1, "W")
        for _ in range(3):
            o.surdur(1, "W", "B")
            o.surdur(1, "W")
        o.cagrilar.clear()
        o.surdur(1, "W", "LSHIFT")
        return o

    def test_algilaninca_kapanir_ve_yazar(self):
        o = self.dene()
        self.assertFalse(o.dokundu())
        self.assertEqual(len(o.satir("başka bir sistem algılandı")), 1)

    def test_force_acikken_calisir(self):
        o = self.dene(force="on")
        self.assertTrue(o.dokundu())
        self.assertEqual(o.satir("algılandı"), [])

    def test_kendi_nitromuz_baska_sistem_sayilmaz(self):
        for ayar in ("basılı tut", "bas"):
            o = Oyun(nitro_ayari=ayar)
            for _ in range(6):
                o.surdur(0.4, "W")
                o.surdur(0.3, "W", "LSHIFT")
                o.surdur(0.4, "W", "N")
            o.surdur(1, "RT")
            for _ in range(4):
                o.surdur(1, "RT", "L3")
                o.surdur(1, "RT")
            self.assertEqual(o.satir("algılandı"), [])


class Ayarlar(unittest.TestCase):
    def test_kapali(self):
        o = Oyun(enabled="off")
        self.assertIsNone(o.tick)
        self.assertEqual(len(o.satir("ayardan kapalı")), 1)

    def test_horn_only_kapaliyken_korna_eskisi_gibi_nitro_atar(self):
        o = Oyun(horn_only="off")
        o.surdur(1, "W")
        o.surdur(1, "W", "N")
        self.assertGreater(o.nitro_sn, 0.85)
        self.assertEqual(o.gazsiz_sn, 0)
        o.surdur(1, "W")
        o.surdur(1, "W", "LSHIFT")
        self.assertGreater(o.nitro_sn, 0.85)


if __name__ == "__main__":
    unittest.main()
