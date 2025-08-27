# Django Order & Payment System

Bu loyiha **WebSocket** va **REST API** asosida ishlaydigan buyurtmalarni boshqarish va to‘lov tizimini o‘z ichiga oladi.  

---

## 🔧 O‘rnatish

### 1. Repository-ni klonlash
```bash
git clone https://github.com/s-urunov-dev/django_mvp
cd django_mvp
```

### 2. Virtual environment yaratish va aktivatsiya qilish
```bash
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows
```

### 3. Talab qilinadigan kutubxonalarni o‘rnatish
```bash
pip install -r requirements.txt
```
### 4. Migratsiya qilish

```bash
python3 manage.py migrate # Linux / MacOS

python manage.py migrate # Windows

```

### 5. Loyihani ishga tushirish
```bash
uvicorn project.asgi:application --reload
```

Server default bo‘yicha `http://127.0.0.1:8000` da ishga tushadi.

---

## 🔌 WebSocket

### Ulanish
WebSocket endpoint:  
```
ws://127.0.0.1:8000/ws/notifications/?token=TOKEN
```

- Agar **Worker token** yuborilsa → `workers` guruhiga qo‘shiladi.
- Agar **User token** yuborilsa → faqat o‘zining shaxsiy xabarlari keladigan `private` kanalga ulanadi.

---

## 📦 Order jarayoni

1. Oddiy **User** yangi order yaratadi (`/api/orders/` endpoint orqali).  
2. Barcha **Worker** lar `workers` guruhida WebSocket orqali **order ID** bilan xabar olishadi.  
   ```json
   {
     "order_id": 12
   }
   ```
3. Worker shu orderni o‘ziga biriktirish uchun quyidagi API-ga so‘rov yuboradi:  
   **POST** `http://localhost:8000/api/orders/assign/`
   ```json
   {
     "order_id": 12
   }
   ```
4. Order endi shu Workergа biriktiriladi. Userga worker haqida va order biriktirilganligi haqida habar yuboriladi. 

---

## 💳 Payment jarayoni

### 1. Order uchun payment yaratish
**POST** `http://localhost:8000/api/create/{order_id}/`  

Response:
```json
{
  "payment_id": 1,
  "payment_url": "http://localhost:8000/api/fake-gateway/1/"
}
```

### 2. Payment gateway sahifasi
User `payment_url` ga kirganda quyidagi javob qaytadi:
```json
{
  "message": "Fake payment gateway",
  "pay_url": "http://localhost:8000/api/callback/1/?status=paid",
  "cancel_url": "http://localhost:8000/api/callback/1/?status=canceled"
}
```

### 3. To‘lov jarayoni
- Agar user **pay_url** ga kirsa → `order.status = paid`  
- Agar user **cancel_url** ga kirsa → `order.status = canceled`

---

## 🚀 Umumiy ishlash jarayoni

1. User → Order yaratadi.  
2. Workerlar → WebSocket orqali yangi order haqida bildirishnoma olishadi.  
3. Worker → Orderni o‘ziga assign qiladi.  
4. User → Payment yaratadi va to‘lovni amalga oshiradi.  
5. System → Order statusini `paid` yoki `canceled` ga o‘zgartiradi.

---
