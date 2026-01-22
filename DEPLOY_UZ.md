# 🚀 Telegram Mafia Bot - DEPLOY QO'LLANMASI (Render.com)

Men loyihani Render platformasiga joylash uchun to‘liq tayyorladim. Bot 24/7 ishlashi uchun maxsus veb-server (dummy server) ham qo‘shdim.

Quyidagi qadamlarni birma-bir bajaring:

## 1-Qadam: GitHub-ga joylash
Sizda GitHub akkaunt bo'lishi kerak.
1. `github.com` saytiga kiring.
2. Yangi **Repository** yarating (masalan: `mafia-bot-uz`).
   - "Public" yoki "Private" tanlang (farqi yo‘q).
3. Ushbu papkani GitHub-ga yuklang (terminalda):
   ```bash
   git init
   git add .
   git commit -m "Mafia bot tayyor"
   git branch -M main
   # Pastdagi linkni o'zingizning repo linkiga almashtiring!
   git remote add origin https://github.com/SIZNING_NICKNAME/mafia-bot-uz.git
   git push -u origin main
   ```

## 2-Qadam: Render.com sozlamalari
1. [Render.com](https://render.com) ga kiring va ro'yxatdan o'ting (GitHub orqali osonroq).
2. "New +" tugmasini bosib **"Web Service"** ni tanlang.
3. Ro'yxatdan GitHub repozitoriyingizni (`mafia-bot-uz`) topib, **Connect** ni bosing.

## 3-Qadam: Muhitni Sozlash (Juda Muhim!)
Render sizdan quyidagi ma'lumotlarni so'raydi:

- **Name**: `mafia-bot-uz` (xohlagan nom)
- **Region**: `Frankfurt` (yoki eng yaqini)
- **Branch**: `main`
- **Runtime**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python main.py`
- **Free Tier**: Bepul variantni tanlang.

## 4-Qadam: Maxfiiy Tokenni Kiritish
Pastga tushing va **"Environment Variables"** bo'limini toping.
"Add Environment Variable" tugmasini bosing:

| Key (Nomi) | Value (Qiymati) |
| :--- | :--- |
| `BOT_TOKEN` | `7441150257:AAGTCACx4nejA6cFcTZrzBvF9Qae0dFO6K8` |
| `PYTHON_VERSION` | `3.10.0` |

> ⚠️ Tokeningizni to'g'ri kiriting! Aks holda bot ishlamaydi.

## 5-Qadam: Deploy qilish
Pastdagi **"Create Web Service"** tugmasini bosing.

Render loyihani o'rnatishni boshlaydi. Loglarda quyidagilarni ko'rsangiz, demak ishladi:
- `Running setup...`
- `Successfully installed...`
- `🤖 Mafia Bot Started!`
- `Your service is live 🎉`

## 6-Qadam: Tekshirish
Telegramga kiring va botingizga yozing. U endi kompyuteringiz o‘chiq bo‘lsa ham ishlayveradi!

---
**Eslatma:** Render Free versiyasi 15 daqiqa harakatsizlikdan keyin "uxlab qolishi" mumkin. Buni oldini olish uchun [UptimeRobot](https://uptimerobot.com) kabi xizmatlardan foydalanib, Render bergan sayt manziliga (masalan: `https://mafia-bot-uz.onrender.com`) har 5 daqiqada "ping" yuborib turish kerak.
