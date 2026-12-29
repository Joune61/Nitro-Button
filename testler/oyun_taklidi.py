"""Nitro_Button.luau dosyasını değiştirmeden, oyunsuz çalıştıran sahte oyun.

Nitro ve korna kuralları 29 Aralık 2026'da oyunda ölçülenlerdir: korna eylemi geldiği anda gaz varsa nitro, yoksa korna
başlar ve eylem bırakılana kadar öyle sürer. Nitro bazen hemen, bazen 0,08 sn sonra yanıyor (nitro_gecikme).
Korna 10 sn sonra susuyor; nedeni bilinmediği için iki olasılık da taklit ediliyor (korna_siniri).
Gereken: pip install lupa
"""
import pathlib
from lupa import luajit21 as lua

BETIK = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "Nitro_Button.luau"
KOPRU = """
table.find = table.find or function(t, v) for i, x in ipairs(t) do if x == v then return i end end end
vise = {
    log = PY.log, joaat = PY.joaat,
    native = { call = PY.call, available = function() return true end, handle_valid = function(h) return h ~= nil end },
    input = { is_down = PY.basili, pad_axis = PY.eksen },
    storage = { get = PY.ayar_oku, set = PY.ayar_yaz },
    perf = { now_ms = PY.simdi },
    gameui = { phone = { is_open = function() return false end } },
    ui = { on_menu = function(f) MENU = f end },
    on_tick = function(f) TICK = f end,
}
"""


def joaat(metin):
    h = 0
    for c in metin.lower().encode():
        h = (h + c) & 0xFFFFFFFF
        h = (h + (h << 10)) & 0xFFFFFFFF
        h ^= h >> 6
    h = (h + (h << 3)) & 0xFFFFFFFF
    h ^= h >> 11
    return (h + (h << 15)) & 0xFFFFFFFF


KORNA, GAZ, CARK = joaat("INPUT_VEH_HORN"), joaat("INPUT_VEH_ACCELERATE"), joaat("INPUT_OPEN_WHEEL_MENU")


class Oyun:
    def __init__(self, nitro_ayari="basılı tut", kare=1 / 60, korna_tusu="N", baska_sistem=None,
                 nitro_gecikme=0.07, korna_siniri="ses", **ayarlar):
        self.nitro_ayari, self.kare, self.korna_tusu, self.baska_sistem = nitro_ayari, kare, korna_tusu, baska_sistem
        self.nitro_gecikme, self.korna_siniri, self.eylem_suresi = nitro_gecikme, korna_siniri, 0.0
        self.durum = {"arabada": True, "surucu": True, "model": "0xARABA", "sinif": 6, "nitrolu": True,
                      "duraklatildi": False, "telefon": False, "cark": False}
        self.ayarlar, self.gunluk, self.cagrilar = dict(ayarlar), [], []
        self.saat, self.tuslar, self.tetik, self.sarj = 0.0, set(), 0.0, 1e9
        self.gizli, self.gonderilen, self.secim, self.secim_suresi = set(), set(), None, 0.0
        self.acik, self.korna, self.gaz = False, False, False
        L = lua.LuaRuntime(unpack_returned_tuples=True)
        L.globals().PY = L.table_from({
            "log": self.log, "joaat": joaat, "call": self.call, "basili": lambda t: t in self.tuslar,
            "eksen": lambda ad: self.tetik if ad == "RT" else 0.0, "simdi": lambda: self.saat * 1000,
            "ayar_oku": self.ayarlar.get, "ayar_yaz": self.ayarlar.__setitem__,
        })
        L.execute(KOPRU)
        L.execute(BETIK.read_text(encoding="utf-8"))
        self.tick, self.menu = L.globals().TICK, L.globals().MENU

    def log(self, metin):
        assert len(metin.encode()) <= 256, metin
        self.gunluk.append(metin)

    def call(self, ad, _imza, *a):
        ad, d = ad.split("::")[1], self.durum
        self.cagrilar.append(ad)
        if ad == "PLAYER_PED_ID": return "ben"
        if ad == "IS_PED_IN_ANY_VEHICLE": return d["arabada"]
        if ad == "GET_VEHICLE_PED_IS_USING": return "arac"
        if ad == "GET_DRIVER_OF_VEHICLE": return "ben" if d["surucu"] else "baskasi"
        if ad == "GET_ENTITY_MODEL": return d["model"]
        if ad == "IS_THIS_MODEL_A_CAR": return a[0] in ("0xARABA", "0xDOZER")
        if ad == "IS_THIS_MODEL_A_QUADBIKE": return False
        if ad == "GET_VEHICLE_CLASS": return d["sinif"]
        if ad == "_HAS_NITROUS": return d["nitrolu"]
        if ad == "IS_NITROUS_ACTIVE": return self.acik
        if ad == "_GET_PAUSE_STATE_FLAGS": return d["duraklatildi"]
        if ad == "_IS_PED_MOBILE_PHONE_ACTIVE": return d["telefon"]
        if ad == "GET_CONTROL_NORMAL":
            if a[1] == KORNA: return float(self.korna)
            if a[1] == GAZ: return float(self.gaz)
            return float(a[1] == CARK and d["cark"])
        if ad == "DISABLE_CONTROL_ACTION":
            assert a[1] in (KORNA, GAZ, joaat("INPUT_VEH_CAR_ACCELERATE"))
            self.gizli.add(a[1])
            return None
        if ad == "SET_CONTROL_VALUE_NEXT_FRAME":
            assert a[1] == KORNA and a[2] == 1.0
            self.gonderilen.add(a[1])
            return True
        raise RuntimeError("bilinmeyen işlev: " + ad)

    def surdur(self, saniye, *tuslar):
        """Tuşlar basılıyken oyunu işletir. "RT" ve "L3" gerçek kolun düğmeleridir."""
        self.tuslar, self.tetik = set(tuslar), float("RT" in tuslar)
        self.nitro_sn = self.korna_sn = self.gazsiz_sn = 0.0
        self.korna_kopmasi, calmisti = 0, False
        for _ in range(round(saniye / self.kare)):
            self.gizli, self.gonderilen = set(), set()
            self.tick(self.kare)
            self.saat += self.kare
            gaz_istegi = bool({"W", "RT"} & self.tuslar)
            self.gaz = gaz_istegi and GAZ not in self.gizli
            self.korna = bool({self.korna_tusu, "L3"} & self.tuslar and KORNA not in self.gizli) or KORNA in self.gonderilen
            self.eylem_suresi = self.eylem_suresi + self.kare if self.korna else 0.0
            if self.korna_siniri == "eylem" and self.eylem_suresi > 10: self.korna = False
            if not self.korna: self.secim = None
            elif self.secim is None: self.secim, self.secim_suresi = "nitro" if self.gaz else "korna", 0.0
            else: self.secim_suresi += self.kare
            basladi = self.secim == "nitro" and self.gaz and self.secim_suresi >= self.nitro_gecikme and self.sarj > 0
            if self.nitro_ayari == "basılı tut": self.acik = basladi
            elif basladi and self.secim_suresi - self.kare < self.nitro_gecikme: self.acik = not self.acik
            if self.baska_sistem in self.tuslar and self.gaz: self.acik = True
            calan = self.secim == "korna" and self.secim_suresi < 10
            self.korna_kopmasi += calmisti and not calan
            calmisti = calan
            self.nitro_sn += self.acik * self.kare
            self.korna_sn += calan * self.kare
            self.gazsiz_sn += (gaz_istegi and not self.gaz) * self.kare

    def dokundu(self): return bool({"DISABLE_CONTROL_ACTION", "SET_CONTROL_VALUE_NEXT_FRAME"} & set(self.cagrilar))
    def satir(self, parca): return [s for s in self.gunluk if parca in s]
