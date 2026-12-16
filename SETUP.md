# Panduan Pasang Profil GitHub (Rizki Slamet Aryanto)

1. **Buat repositori spesial profil GitHub**:
   - Buka GitHub → **New repository** → isi nama repositori persis sama dengan username kamu:
     `Rizkislametaryanto2402070`
   - Pastikan visibilitas **Public**, lalu klik **Create repository**.

2. **Upload semua isi ZIP ini** ke repositori `Rizkislametaryanto2402070`:
   - Ekstrak file ZIP ini, lalu upload seluruh folder & file (`README.md`, `config.json`, `assets/`, `scripts/`, `.github/`) ke branch `main`.
   - Begitu ter-push, tampilan profil kamu di `https://github.com/Rizkislametaryanto2402070` langsung berubah otomatis!

3. **Aktifkan Auto-Update Data Asli Harian**:
   - Masuk ke tab **Actions** di repositori kamu → pilih workflow **Update GitHub Squares Profile** → klik **Run workflow** sekali untuk langsung menarik data asli (commits, PRs, streak, bahasa, dan *pinned repos*) dari akun GitHub kamu.
   - *(Opsional)* Jika ingin statistik menyertakan kontribusi repo private, buat Personal Access Token (classic) dengan scope `read:user` & `repo`, lalu simpan di **Settings → Secrets and variables → Actions** dengan nama `PROFILE_TOKEN`.

4. **Cara Edit Link Sosmed / Bio / Tech Stack**:
   - Edit `config.json` untuk mengubah nama, tagline, poin `git log`, atau daftar tech stack.
   - Untuk mengganti link LinkedIn & Instagram yang masih placeholder, ubah URL-nya di `README.md` (bagian `SOCIAL LINKS`) dan `config.json`.
   - Setiap kali kamu edit `config.json` dan commit, GitHub Actions otomatis me-render ulang semua SVG-nya!
