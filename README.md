SME Manager — Linear Algebra Edition

ระบบบริหารธุรกิจ SME ที่ใช้ Newton-Raphson หาจุดคุ้มทุน และ Linear Regression (AX=B) พยากรณ์ยอดขาย

> โปรเจค: Algebra and System of Linear Equation  
> by ธนกฤต มะโน & พีรพัฒน์ บุญแสน

ฟีเจอร์

-Dashboard รายรับ-รายจ่าย, กราฟรายเดือน
-บันทึกรายการ เพิ่ม/ลบ/กรอง, Export CSV 
-พยากรณ์ยอดขาย  Linear Regression (Least Squares, AX=B) 
-จุดคุ้มทุน  Newton-Raphson root finding + iteration table
-ตั้งค่า ตั้งชื่อร้าน, ค่าคงที่, Import/Export JSON


วิธี Deploy บน GitHub + Streamlit Cloud

ขั้นตอนที่ 1 — Upload ขึ้น GitHub

```bash
# 1. สร้าง repo ใหม่บน github.com ก่อน แล้วรัน:
git init
git add .
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/sme-manager.git
git push -u origin main
```

ขั้นตอนที่ 2 — Deploy บน Streamlit Cloud (ฟรี)

1. ไปที่ **https://share.streamlit.io**
2. Sign in ด้วย GitHub
3. กด **"New app"**
4. เลือก Repository: `sme-manager`
5. Branch: `main`
6. Main file path: `app.py`
7. กด **"Deploy!"**

แอพจะรันที่ `https://YOUR_USERNAME-sme-manager-app-XXXX.streamlit.app`

---

รันบนเครื่องตัวเอง

```bash
pip install -r requirements.txt
streamlit run app.py
```

เปิดที่ http://localhost:8501

---

คณิตศาสตร์ที่ใช้

Linear Regression (AX = B)
```
β = (AᵀA)⁻¹ Aᵀy
ŷ = a·x + b
```

Newton-Raphson Method
```
f(x)  = P·ln(x+1) − C·x − F
f'(x) = P/(x+1) − C
x(n+1) = x(n) − f(x(n)) / f'(x(n))
```
วนซ้ำจนกว่า `|error| < threshold`
