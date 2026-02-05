# Django – Zestaw Zadań (Rozwiązania 1–5)

Repozytorium zawiera kompletne rozwiązania zadań **Django (1–5)**:
1) Blog: modele + admin  
2) Widoki + szablony HTML  
3) REST API (Django REST Framework)  
4) Użytkownicy: rejestracja/logowanie + profil + uprawnienia autora  
5) E-commerce API (produkty, koszyk, zamówienia) – DRF + walidacja stock + role

---

## Wymagania
- Python 3.10+ (zalecane 3.11+)

## Szybki start

### 1) Instalacja
```bash
python -m venv .venv
source .venv/bin/activate  # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2) Migracje + konto admin
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 3) Uruchomienie
```bash
python manage.py runserver
```

### 4) Adresy
- Blog web: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/
- Logowanie: http://127.0.0.1:8000/accounts/login/
- Rejestracja: http://127.0.0.1:8000/register/
- Profil: http://127.0.0.1:8000/profile/

API:
- Blog API: http://127.0.0.1:8000/api/blog/
- Shop API: http://127.0.0.1:8000/api/shop/

---

## Notatki
- SQLite domyślnie (`db.sqlite3`).
- Upload avatarów/zdjęć działa w dev dzięki `MEDIA_URL/MEDIA_ROOT`.
