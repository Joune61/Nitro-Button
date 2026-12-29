-- Nitro Button 1.0.0 - GTA VI 1.0.2.1 için ayrı nitro tuşu (VISE betiği)
--
-- Nitrolu arabada tam gazda sol Shift: nitro. Korna tuşu yalnızca korna çalar.
-- Mod nitro vermez, gaza basmaz, gücü değiştirmez; oyunun kendi nitrosunu başlatır.
--
-- Ayarlar: scripts/.data/Nitro_Button.json (ilk açılışta oluşur, değişiklik oyun yeniden açılınca geçerli olur)
-- Kaldırmak için bu dosyayı ve ayar dosyasını sil.

-- ───────────────────────── Yardımcılar ─────────────────────────

local function kaydet(metin)
    vise.log("[Nitro_Button] " .. string.sub(metin, 1, 220)) -- VISE satırı 256 baytta keser
end

-- Bir işlevi güvenle çağırır. Aynı hata günlüğe yalnızca bir kez yazılır.
local bozuk = {}
local function guvenle(ad, islev, ...)
    local tamam, sonuc = pcall(islev, ...)
    if tamam then return sonuc end
    if not bozuk[ad] then
        bozuk[ad] = true
        kaydet("çağrı başarısız: " .. ad .. " - " .. tostring(sonuc))
    end
    return nil
end
local function oyun(islev, imza, ...) return guvenle(islev, vise.native.call, islev, imza, ...) end

-- ───────────────────────── Ayarlar ─────────────────────────

local TUSLAR = {}
for ad in string.gmatch("A B C D E F G H I J K L M N O P Q R S T U V W X Y Z 0 1 2 3 4 5 6 7 8 9 "
    .. "F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 SPACE LSHIFT RSHIFT LCTRL RCTRL LALT RALT ENTER TAB BACKSPACE CAPSLOCK "
    .. "UP DOWN LEFT RIGHT HOME END PAGEUP PAGEDOWN INSERT DELETE MOUSE3 MOUSE4 MOUSE5 "
    .. "NUMPAD0 NUMPAD1 NUMPAD2 NUMPAD3 NUMPAD4 NUMPAD5 NUMPAD6 NUMPAD7 NUMPAD8 NUMPAD9 MULTIPLY ADD SUBTRACT DECIMAL DIVIDE "
    .. "SEMICOLON EQUALS COMMA MINUS PERIOD SLASH GRAVE LBRACKET BACKSLASH RBRACKET APOSTROPHE", "%S+") do TUSLAR[ad] = true end

local function buyuk(v) return string.upper(tostring(v)) end
local function acikMi(v)
    if v == true or buyuk(v) == "ON" then return true end
    if v == false or buyuk(v) == "OFF" then return false end
    return nil
end

-- Ayarı okur. Dosyada yoksa varsayılanı yazar, tanınmıyorsa varsayılanı kullanır.
local function ayar(ad, varsayilan, cevir)
    local deger = guvenle("ayar okuma", vise.storage.get, ad)
    if deger == nil then
        guvenle("ayar yazma", vise.storage.set, ad, varsayilan)
        return cevir(varsayilan)
    end
    local sonuc = cevir(deger)
    if sonuc ~= nil then return sonuc end
    kaydet("ayar tanınmadı: " .. ad .. " = " .. tostring(deger) .. "; " .. tostring(varsayilan) .. " kullanılıyor")
    return cevir(varsayilan)
end

local AYAR = {
    acik = ayar("enabled", "on", acikMi),
    tus = ayar("key", "LShift", function(v) return TUSLAR[buyuk(v)] and buyuk(v) or nil end),
    yalnizKorna = ayar("horn_only", "on", acikMi), -- off: korna tuşu eskisi gibi tam gazda nitro da atar
    -- Oyunun korna tuşu. auto: ilk kornada öğrenilir ve buraya yazılır; birden fazlaysa arada boşluk olur ("N LCTRL").
    kornaTuslari = ayar("horn_key", "auto", function(v)
        local tuslar = {}
        if buyuk(v) == "AUTO" then return tuslar end
        for ad in string.gmatch(buyuk(v), "%S+") do
            if not TUSLAR[ad] then return nil end
            tuslar[#tuslar + 1] = ad
        end
        return #tuslar > 0 and tuslar or nil
    end),
    zorla = ayar("force", "off", acikMi), -- on: nitroyu ayıran başka bir sistem algılansa bile çalışır
}
if not AYAR.acik then
    kaydet("ayardan kapalı")
    return
end

-- ───────────────────────── Eylemler ─────────────────────────

-- Oyunda ayrı bir nitro eylemi yok: korna eylemi geldiği anda gaz varsa nitro, yoksa korna başlar ve eylem
-- bırakılana kadar öyle sürer. INPUT_VEH_CAR_BOOST tek başına işe yaramıyor (29 Aralık 2026, oyunda denendi).
local KOLLAR = { 0, 1, 2 }
local KORNA = vise.joaat("INPUT_VEH_HORN")
local GAZ = { vise.joaat("INPUT_VEH_ACCELERATE"), vise.joaat("INPUT_VEH_CAR_ACCELERATE") }
local CARK = vise.joaat("INPUT_OPEN_WHEEL_MENU")

local function oku(eylem)
    local deger = oyun("PAD::GET_CONTROL_NORMAL", "i32,u32->f32", 0, eylem)
    return type(deger) == "number" and deger or 0
end
-- Eylemi yalnızca bu kare için oyundan gizler; sonraki karede okunursa 0 gelir.
local function gizle(eylem)
    for _, kol in ipairs(KOLLAR) do oyun("PAD::DISABLE_CONTROL_ACTION", "i32,u32,b->", kol, eylem, false) end
end
local function kornaGonder()
    for _, kol in ipairs(KOLLAR) do oyun("PAD::SET_CONTROL_VALUE_NEXT_FRAME", "i32,u32,f32->b", kol, KORNA, 1.0) end
end

-- ───────────────────────── Araç ve ekran ─────────────────────────

local IS_MAKINESI = { [10] = true, [11] = true } -- VC_INDUSTRIAL, VC_UTILITY: Shift orada kolu oynatır
local modeller = {}
local function uygunMu(arac)
    local model = oyun("ENTITY::GET_ENTITY_MODEL", "h->u64", arac)
    if not model then return false end
    if modeller[model] == nil then
        modeller[model] = oyun("VEHICLE::IS_THIS_MODEL_A_CAR", "u64->b", model) == true
            and oyun("VEHICLE::IS_THIS_MODEL_A_QUADBIKE", "u64->b", model) ~= true
            and not IS_MAKINESI[oyun("VEHICLE::GET_VEHICLE_CLASS", "h->u32", arac) or -1]
    end
    return modeller[model]
end

-- Oyuncunun sürdüğü nitrolu araba; yoksa nil.
local function nitroluAraba(ben)
    if oyun("PED::IS_PED_IN_ANY_VEHICLE", "h,b,b,b->b", ben, false, false, false) ~= true then return nil end
    local arac = oyun("PED::GET_VEHICLE_PED_IS_USING", "h,b->h", ben, false)
    if not arac or not vise.native.handle_valid(arac) then return nil end
    if oyun("VEHICLE::GET_DRIVER_OF_VEHICLE", "h->h", arac) ~= ben or not uygunMu(arac) then return nil end
    return oyun("VEHICLE::_HAS_NITROUS", "h->b", arac) == true and arac or nil
end

local viseMenusu = -1000 -- VISE menüsünün son çizildiği an (ms)
vise.ui.on_menu(function() viseMenusu = vise.perf.now_ms() end)

local function ekranAcik(ben)
    return oyun("MISC::_GET_PAUSE_STATE_FLAGS", "->b") == true
        or vise.perf.now_ms() - viseMenusu < 250
        or oyun("MOBILE::_IS_PED_MOBILE_PHONE_ACTIVE", "h->b", ben) == true
        or guvenle("vise.gameui.phone.is_open", vise.gameui.phone.is_open) == true
        or oku(CARK) > 0.5
end

-- ───────────────────────── Korna tuşu ─────────────────────────

-- Korna eylemini görüp sonra gizlemek bir kare geç kalıyor ve nitro bir an parlıyor (0.1.0, oyunda görüldü).
-- Bu yüzden gaz varken eylem baştan gizli tutulur; o sırada okunamadığı için tuşun kendisini bilmek gerekir.
local ADAYLAR = {}
for ad in pairs(TUSLAR) do ADAYLAR[ad] = true end
for ad in string.gmatch("W A S D UP DOWN LEFT RIGHT SPACE " .. AYAR.tus, "%S+") do ADAYLAR[ad] = nil end

local basili, basildi = {}, {} -- basildi: tuşa son basılma anı
local function tuslariIzle(saat)
    for ad in pairs(ADAYLAR) do
        local simdi = vise.input.is_down(ad)
        if simdi and not basili[ad] then basildi[ad] = saat end
        basili[ad] = simdi
    end
end

-- Korna eylemi yeni geldi: hemen öncesinde tek bir tuşa basıldıysa korna tuşu odur.
local function tusuOgren(saat)
    local aday = nil
    for ad, an in pairs(basildi) do
        if basili[ad] and saat - an < 0.15 then
            if aday then return end
            aday = ad
        end
    end
    if not aday or table.find(AYAR.kornaTuslari, aday) then return end
    table.insert(AYAR.kornaTuslari, aday)
    guvenle("ayar yazma", vise.storage.set, "horn_key", table.concat(AYAR.kornaTuslari, " "))
    kaydet("korna tuşu öğrenildi: " .. aday)
end

local function kornaTusuBasili()
    for _, ad in ipairs(AYAR.kornaTuslari) do
        if vise.input.is_down(ad) then return true end
    end
    return false
end

-- ───────────────────────── Nitro ve korna ─────────────────────────

local GAZ_BEKLEME = 0.1 -- saniye; tam gaza bu kadar basılmadan nitro istenmez, yoksa korna çalabilir
local KORNA_GECIKME, GAZ_KESME = 0.03, 0.12 -- korna başlarken: korna eylemi ve gaz bu kadar gizlenir
-- Korna yaklaşık 10 saniye sonra kendiliğinden susar; mod karışmadığında da böyle olduğu için dokunulmaz.
local GAZ_DONUS = 0.05 -- gizleme bitince okumanın düzelmesi için pay
local ARA = 0.06 -- nitro ile korna arasında geçerken korna eylemi bu kadar gizlenir


local saat, gazSuresi = 0, 0
local oncekiKorna, denendi = false, false -- denendi: bu basışta korna başlatıldı; yanlış tuş gazı kesip durmasın
-- yok: karışılmaz. nitro: korna eylemi gönderilir. gecis: nitrodan sonra eylem temizlenir.
-- korna: korna eylemi oyuncudan geliyor; kesik ise gazla başladı ve nitroya dönmemesi için gaz kısa süre gizlenir.
local kip, kipAn, kesik, kornadan, nitroSuresi = "yok", 0, false, false, 0

local function kipDegistir(yeni, yeniKesik)
    local sure = saat - kipAn
    if kip == "nitro" then kaydet(string.format("nitro: %.2f sn basıldı, %.2f sn çalıştı", sure, nitroSuresi)) end
    if kip == "korna" and kesik then kaydet(string.format("korna: %.2f sn, bu sırada nitro %.2f sn", sure, nitroSuresi)) end
    kornadan = kip == "korna"
    kip, kipAn, kesik, nitroSuresi = yeni, saat, yeniKesik == true, 0
end

-- TrueKeys gibi bir sistem nitroyu ayrı tuştan ateşliyorsa nitro, korna eylemi hiç gelmeden başlar.
-- VISE betiği başka programları göremediği için algılama buna dayanır. Görev betiği gibi tek seferlik bir olay
-- modu kapatmasın diye iki kez görülmesi beklenir.
local baskaSistem, baskasi, oncekiNitro = false, 0, false
local function baskaSistemeBak(nitroAcik, kornaVar)
    local basladi = nitroAcik and not oncekiNitro
    oncekiNitro = nitroAcik
    if AYAR.zorla or not basladi or kornaVar or kip ~= "yok" or saat - kipAn < 0.5 then return end
    baskasi = baskasi + 1
    if baskasi < 2 then return end
    baskaSistem = true
    kaydet("kapandı: nitroyu korna tuşundan ayıran başka bir sistem algılandı; yine de çalışsın istenirse force = on")
end

vise.on_tick(function(dt)
    saat = saat + dt
    if baskaSistem or not vise.native.available() then return end
    local ben = oyun("PLAYER::PLAYER_PED_ID", "->h")
    local arac = ben and vise.native.handle_valid(ben) and nitroluAraba(ben)
    if not arac then
        if kip ~= "yok" then kipDegistir("yok") end
        gazSuresi = 0
        return
    end

    local nitroAcik = oyun("VEHICLE::IS_NITROUS_ACTIVE", "h->b", arac) == true
    if nitroAcik then nitroSuresi = nitroSuresi + dt end

    local gecti = saat - kipAn
    local gizliyoruz = kip == "korna" and kesik and gecti < GAZ_KESME + GAZ_DONUS -- gaz ve korna şu an okunamaz
    local gaz = gizliyoruz and 1 or math.max(oku(GAZ[1]), oku(GAZ[2]))
    gazSuresi = gaz >= 0.9 and gazSuresi + dt or 0
    local kornaVar = oku(KORNA) > 0.5
    baskaSistemeBak(nitroAcik, kornaVar)
    tuslariIzle(saat)
    if kornaVar and not oncekiKorna and kip == "yok" then tusuOgren(saat) end
    oncekiKorna = kornaVar

    local tus, kornaTusu = vise.input.is_down(AYAR.tus), kornaTusuBasili()
    if not kornaTusu then denendi = false end
    -- Gaz gerçek kolun tetiğinden geliyorsa kornaya karışılmaz: kolda L3 eskisi gibi nitro da atar.
    local kolla = vise.input.pad_axis("RT") > 0.05 and not vise.input.is_down("W")
    local ayir = AYAR.yalnizKorna and gaz > 0.05 and not kolla
    local engel = (tus or kornaVar or kornaTusu) and ekranAcik(ben)

    if engel then
        if kip ~= "yok" then kipDegistir("yok") end
    elseif tus and gazSuresi >= GAZ_BEKLEME then
        denendi = false
        if kip ~= "nitro" then kipDegistir("nitro") end
    elseif kip == "nitro" then kipDegistir("gecis")
    elseif gizliyoruz or (kip == "gecis" and gecti < ARA) then -- sürüyor
    elseif kornaVar then
        if kip ~= "korna" then kipDegistir("korna", ayir) end
    elseif ayir and kornaTusu and not denendi then
        denendi = true
        kipDegistir("korna", true)
    elseif kip ~= "yok" then kipDegistir("yok") end

    gecti = saat - kipAn
    if kip == "yok" then
        if ayir and not engel and #AYAR.kornaTuslari > 0 then gizle(KORNA) end
    elseif kip == "nitro" then
        if kornadan and not nitroAcik and gecti < ARA then gizle(KORNA) else kornaGonder() end
    elseif kip == "gecis" then
        if AYAR.yalnizKorna then gizle(KORNA) end
    elseif kip == "korna" and kesik then
        if gecti < KORNA_GECIKME then gizle(KORNA) end
        if gecti < GAZ_KESME then
            for _, eylem in ipairs(GAZ) do gizle(eylem) end
        end
    end
end)

kaydet("yüklendi; tuş " .. AYAR.tus)
