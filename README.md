# LymoPhone Proto-1

![LymoPhone Proto-1 Winter Launch](assets/LymoPhone_Proto1_Winter_Photo.jpg)

**LymoPhone Proto-1** — компактный DIY-смартфон на базе классической платы **ESP32-2432S028R (CYD 2.8")** в 3D-печатном корпусе без поддержек, с аккумулятором **LiPo 1000 mAh**, встроенным **мини-динамиком**, шахтой для **стилуса 80 мм** и прошивкой **OrbitalOS 2.0 (ревизия LymoPhone Proto-1)**.

- 🎬 **3D-презентация:** [youtu.be/Yipg41EGq9k](https://youtu.be/Yipg41EGq9k)
- 📦 **Скачать всё (STL + AutoFlasher + .bin):** [Release v1.0](https://github.com/justLymodev/LymoPhone-Proto1/releases/tag/v1.0)

---

## ⚠️ Совместимость платы (Обязательно проверь!)

- ✅ **Поддерживается ТОЛЬКО:** классическая плата **ESP32-2432S028R** (`2.8"`, `240×320`, `ESP32-WROOM-32`, `4 MB Flash`, драйвер `ILI9341` — 1× micro-USB или `ST7789` — USB-C + micro-USB, **резистивный тач `XPT2046`**).
- ❌ **НЕ подходит:** ёмкостная версия `ESP32-2432S028C` (`CST820/GT911`), другие диагонали (`2.4"` / `3.2"` / `3.5"` / `4.3"+`), а также платы на `ESP32-S3`, `C3`, `S2`.

---

## Чем ревизия `LymoPhone Proto-1` отличается от `CYD-Lite`?

В этом репозитории и релизе лежит **именно ревизия прошивки для LymoPhone Proto-1** (собранная без флага `ORBITAL_CYD_LITE`):
- 🔋 **Полноценное приложение `Battery`:** мониторинг заряда LiPo `1000 mAh` через **ADC (`GPIO 34` / `GPIO 35`, делитель 1:1)** либо программная оценка (`BAT_MODE_EST`), если делитель не запаян.
- 🔊 **Аудио через динамик (`DAC2`):** встроенный драйвер звука на **`GPIO 26` (`SPEAKER_DAC_PIN`)** + управление встроенным усилителем `SC8002B/FM8002E` на **`GPIO 4` (`SPEAKER_EN_PIN`, `LOW = ON`, `HIGH = SHUTDOWN`)**.
- 🪐 **Все возможности OrbitalOS 2.0:** Telegram-клиент, Gemini AI, LymoxPaint, LymoxIdea, задачи, календарь, погода, галерея, файлы (`SD + LittleFS`), Wikipedia, Reddit, 7 офлайн-игр и обновления по Wi-Fi (`OTA`).

---

## ⚡ Быстрая прошивка за 15 секунд (Windows AutoFlasher)

1. Скачай **`LymoPhone_Proto1_AutoFlasher.zip`** из раздела **Releases → `v1.0`**.
2. Распакуй архив в любую папку.
3. Запусти **`LymoAutoFlasher.bat`** (скрипт сам подтянет `pyserial` и `esptool`, если их нет).
4. Подключи плату **ESP32-2432S028R** по USB — она определится и прошьётся **автоматически** за ~15 секунд!
5. Если цвета экрана инвертированы — **зажми кнопку `BOOT` на 2 секунды** (переключение 5 встроенных профилей экрана).

**Ручная прошивка (`esptool`, любой ОС):**
```bash
python -m esptool --chip esp32 --port COMx --baud 921600 \
  --before default-reset --after hard-reset \
  write-flash -z --flash-mode dio --flash-freq 40m --flash-size 4MB \
  0x0 OrbitalOS_Proto1_FULL.bin
```

---

## 🖨️ 3D-модели корпуса (печать БЕЗ поддержек)

Готовые `.stl` архивы лежат в **Releases → `v1.0`**, а генераторы (`.py` / `.scad`) и инструкция по печати — в [`3d-models/`](3d-models/README_PRINT.md):

| Версия | Архив в Releases | Содержимое | Особенности |
|---|---|---|---|
| **Stylus Edition *(Рекомендуемая)*** | `LymoPhone_Proto1_STL_Stylus.zip` | `Front_Shell_Stylus.stl`, `Back_Shell_Easy_Stylus.stl`, `Stylus.stl` | `62.2 × 91.6 × 18.4 мм`, шахта под стилус `80 мм` (в стиле Galaxy Note), гладкое крыло LYMO заподлицо на `Z = 0` |
| **Classic & Carbon Edition** | `LymoPhone_Proto1_STL_Classic_Carbon.zip` | `Front_Shell.stl`, `Back_Shell_Easy.stl`, `Back_Shell.stl` | Классика без стилуса + версия с физическим рельефом карбона `2×2 Twill` |

| Превью со стилусом | Превью Carbon 2×2 Twill |
|---|---|
| ![Stylus Preview](3d-models/previews/LymoPhone_Stylus_Preview.png) | ![Carbon Preview](3d-models/previews/LymoPhone_3D_Preview.png) |

---

## 🛠️ Сборка с динамиком и батареей

Полный список комплектующих (BOM), **схема подключения динамика и аккумулятора 1000 mAh** (включая опциональный делитель напряжения на `GPIO 34` / `GPIO 35`), порядок сборки и советы по печати находятся в **[`BUILD_GUIDE.md`](BUILD_GUIDE.md)**.

---

## 🔗 Ссылки LYMO

- 📢 Telegram: [@LymoLLC](https://t.me/LymoLLC)
- 🌐 Сайт: [lymo.pages.dev](https://lymo.pages.dev)
- 🤖 Бот: [@LymoPrototypeBot](https://t.me/LymoPrototypeBot)
- 📺 YouTube: [@LymoLLC](https://www.youtube.com/@LymoLLC)
- 🎬 TikTok: [@lymollc](https://www.tiktok.com/@lymollc)
- 📦 Версия OrbitalOS 2.0 для голой платы CYD: [OrbitalOS-CYD](https://github.com/justLymodev/OrbitalOS-CYD)
