# Nitro Button

A VISE script for GTA VI story mode. In the game, nitro and the horn share one key, so in a car with nitro you cannot honk at full throttle. This mod moves nitro to left `Shift`. The horn key only sounds the horn.

[Türkçe aşağıda](#türkçe)

[![Honking at full throttle with N, then nitro with Shift](resimler/onizleme.webp)](https://cdn.jsdelivr.net/gh/Joune61/Nitro-Button@main/resimler/tanitim.mp4)

**[▶ Watch the video with sound (28 seconds)](https://cdn.jsdelivr.net/gh/Joune61/Nitro-Button@main/resimler/tanitim.mp4)**

## What it does

- Full throttle and left `Shift`: nitro.
- Horn key: only the horn, even at full throttle.
- Both together: only nitro. The horn comes back when you let go of `Shift`.
- It fires the game's own nitro. The car needs nitro installed, and the charge and the power stay the same. The Nitro setting in the game (hold or press) still counts.
- Nothing is shown on the screen.

It works in cars, for the driver, with a keyboard. Motorcycles, cars without nitro and controllers stay as they are. `Shift` does nothing while a menu, the map or the phone is open.

When you honk at full throttle, the mod hides the throttle from the game for 0.12 seconds. That is how the game picks the horn instead of nitro.

## Install

**You need:** GTA VI 1.0.2.1 on a PC port, and [VISE](https://github.com/letilav0/VISE). Played on VODKA with VISE 1.2.0.

1. Download `Nitro_Button-1.0.0.zip` from [Releases](https://github.com/Joune61/Nitro-Button/releases/latest) and extract it.
2. Close the game and open `Nitro_Button-Setup.exe`. It finds your port by itself. If it does not, click **Choose** and pick the port's `.exe` file.
3. If VISE is missing or outdated, the installer asks and gets the latest version from its official GitHub page, after checking the publisher's signature and SHA-256.
4. Click **INSTALL**.

The installer needs no administrator rights. It is not signed, so Windows may show a warning. It speaks eight languages; the translations have not been checked by native speakers yet.

### By hand

Copy the `scripts` folder from the zip into your VISE installation, next to the port's `.exe`. Do not put it in the `mods` folder.

```
scripts/Nitro_Button.luau
```

### First use

The mod has to learn your horn key once. Honk a single time without touching the throttle. If your first honk is at full throttle, you may see a short blue flash that one time.

## Other ports

Only VODKA has been played. The mod reads the game's own horn action, so other ports should work too.

- **Larp More Better:** turn on keyboard driving or pick the Classic PC profile first. Otherwise `Shift` also pulls the handbrake.
- **PengVIn and jf-pc-native-controls:** nitro is already on `Shift` there. You do not need this mod.
- **TrueKeys (Bogdy, Darner, Suspect):** nitro already has its own key. The mod turns itself off when it notices this.

## Settings

The mod creates `scripts/.data/Nitro_Button.json` the first time it runs. Close the game, change a value and start the game again.

| Setting | Default | Values |
|---|---|---|
| `enabled` | `"on"` | `"off"` turns the mod off |
| `key` | `"LShift"` | The nitro key, such as `"B"` or `"F6"` |
| `horn_only` | `"on"` | `"off"`: the horn key fires nitro at full throttle again, as in the game |
| `horn_key` | `"auto"` | Filled in by the mod. Change it back to `"auto"` if you change the horn key |
| `force` | `"off"` | `"on"`: keep working even if another mod already splits nitro |

## Remove

Click **Remove** in the installer, or delete `Nitro_Button.luau` and `.data/Nitro_Button.json` from `scripts`. The mod changes no game file and no save.

## If it does not work

Look for lines that start with `[Nitro_Button]` in `vise.log`, next to the port's `.exe` (they are in Turkish).

The horn stops by itself after about 10 seconds. This also happens when the mod is not involved.

## Build

The installer is built with the C# compiler that comes with Windows:

```powershell
powershell -ExecutionPolicy Bypass -File paketle.ps1                    # cikti\Nitro_Button-1.0.0.zip
powershell -ExecutionPolicy Bypass -File kurulum\derle.ps1 -Deneme      # installer tests
python -m unittest discover -s testler                                  # mod tests, needs: pip install lupa
```

The installer's heading font is [Barlow](https://github.com/jpt/barlow) (SIL Open Font License, `kurulum/yazi/OFL.txt`).

Fan-made. Not affiliated with Rockstar Games.

---

## Türkçe

GTA VI hikâye modu için VISE betiği. Oyunda nitro ve korna aynı tuşta, bu yüzden nitrolu arabada tam gaz giderken korna çalınamıyor. Bu mod nitroyu sol `Shift`'e alır. Korna tuşu yalnızca korna çalar.

**[▶ Videoyu sesli izle (28 saniye)](https://cdn.jsdelivr.net/gh/Joune61/Nitro-Button@main/resimler/tanitim.mp4)**

- Tam gazda sol `Shift`: nitro.
- Korna tuşu: tam gazda bile yalnızca korna.
- İkisi birlikte: yalnızca nitro. `Shift`'i bırakınca korna geri gelir.
- Oyunun kendi nitrosunu kullanır. Arabada nitro takılı olmalı; şarj ve güç aynı kalır. Oyundaki Nitro ayarı (basılı tut / bas) yine geçerlidir.
- Ekranda hiçbir şey göstermez.

Arabalarda, sürücü koltuğunda ve klavyeyle çalışır. Motosiklet, nitrosuz araba ve kontrol kolu eskisi gibi kalır. Menü, harita ya da telefon açıkken `Shift` nitro atmaz.

Tam gazda korna çaldığında mod gazı 0,12 saniye oyundan gizler. Oyun nitro yerine kornayı böyle seçer.

### Kurulum

**Gereken:** PC portunda GTA VI 1.0.2.1 ve [VISE](https://github.com/letilav0/VISE). VODKA'da, VISE 1.2.0 ile oynanarak denendi.

1. `Nitro_Button-1.0.0.zip` dosyasını [Releases](https://github.com/Joune61/Nitro-Button/releases/latest) sayfasından indir ve bir klasöre çıkar.
2. Oyunu kapat ve `Nitro_Button-Setup.exe` dosyasını aç. Portunu kendisi bulur; bulamazsa **Seç** ile portun `.exe` dosyasını göster.
3. VISE yoksa ya da eskiyse program sorar. Onaylarsan son sürümünü resmî GitHub sayfasından indirir, yapımcının imzasını ve SHA-256 özetini denetleyip kurar.
4. **KUR** düğmesine bas.

Program yönetici izni istemez. İmzalı olmadığı için Windows uyarı gösterebilir.

**Elle:** Zip içindeki `scripts` klasörünü, VISE'ın kurulu olduğu klasöre (portun `.exe` dosyasının yanına) kopyala. `mods` klasörüne koyma.

**İlk kullanım:** Mod korna tuşunu bir kez öğrenir. Gaza basmadan bir kez korna çal. İlk kornayı tam gazda çalarsan o seferlik kısa bir mavi parlama görebilirsin.

### Diğer portlar

Yalnızca VODKA'da oynandı. Mod oyunun kendi korna eylemini okuduğu için diğer portlarda da çalışması beklenir.

- **Larp More Better:** Önce klavyeyle sürüşü aç ya da Classic PC profilini seç. Yoksa `Shift` el frenini de çeker.
- **PengVIn ve jf-pc-native-controls:** Nitro orada zaten `Shift`'te, bu moda gerek yok.
- **TrueKeys (Bogdy, Darner, Suspect):** Nitronun zaten ayrı tuşu var. Mod bunu fark edince kendini kapatır.

### Ayarlar

Mod ilk açılışta `scripts/.data/Nitro_Button.json` dosyasını oluşturur. Oyunu kapat, değeri değiştir ve oyunu yeniden aç.

| Ayar | Varsayılan | Değerler |
|---|---|---|
| `enabled` | `"on"` | `"off"` modu kapatır |
| `key` | `"LShift"` | Nitro tuşu, örneğin `"B"` ya da `"F6"` |
| `horn_only` | `"on"` | `"off"`: korna tuşu oyundaki gibi tam gazda nitro da atar |
| `horn_key` | `"auto"` | Mod kendisi doldurur. Korna tuşunu değiştirirsen yeniden `"auto"` yap |
| `force` | `"off"` | `"on"`: nitroyu ayıran başka bir mod olsa bile çalışır |

### Kaldırma

Kurulum programında **Kaldır** düğmesine bas ya da `scripts` içinden `Nitro_Button.luau` ve `.data/Nitro_Button.json` dosyalarını sil. Mod oyun dosyalarını ve kayıtları değiştirmez.

### Çalışmazsa

Portun `.exe` dosyasının yanındaki `vise.log` dosyasında `[Nitro_Button]` ile başlayan satırlara bak.

Korna yaklaşık 10 saniye sonra kendiliğinden susar. Mod karışmadığında da böyledir.

Hayran yapımıdır. Rockstar Games ile bağlantısı yoktur.
