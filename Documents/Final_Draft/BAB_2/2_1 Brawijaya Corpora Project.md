## 2.1 Brawijaya Corpora Project

Brawijaya Corpora Project merupakan sebuah projek Korpus digital yang menampung data literatur budaya Jawa Timur secara multimodal. Projek ini digarap oleh Fakultas Ilmu Budaya Universitas Brawijaya dengan dibantu tim rekayasa perangkat lunak dari Fakultas Ilmu Komputer Universitas Brawijaya (Yusron & Priyambadha, 2026). Proyek ini dibuat untuk membantu melestarikan kebudayaan lokal Jawa Timur dengan melakukan dokumentasi terstruktur terhadap aset aset literatur budaya.

*(Gambar 2.1 Halaman Utama BCP.)*

Brawijaya Corpora mengadopsi pendekatan korpus multimodal dengan mengumpulkan data tekstual leksikon dan juga artefak digital non-tekstual, seperti foto, rekaman audio, rekaman video, hingga rekonstruksi model 3D. Selain itu, korpus ini juga menyimpan atribut koordinat geografis (*latitude* dan *longitude*) untuk mendukung pemetaan distribusi kebudayaan di wilayah Jawa Timur.

### 2.1.1 Struktur Data Leksikon

Pada penelitian ini, data yang digunakan dari Brawijaya Corpora adalah data leksikon tekstual. Hal ini dikarenakan penelitian ini berfokus pada sistem pencarian informasi berbasis teks. Secara konseptual, struktur data leksikon budaya direpresentasikan sebagai berikut:

```mermaid
flowchart LR
    A[Lexicon] --> B[Term]
    A --> C[Definition]
    A --> D[Example]
    A --> E[Cultural Context]
    A --> F[Domain]
    A --> G[Region]
    A --> H[Media]
```

*Gambar 2.2 Struktur data leksikon.*

Setiap elemen dalam struktur hierarkis data leksikon tersebut memiliki fungsi dan spesifikasi informasi sebagai berikut:

1. **Term (Istilah Leksikon)**: Ungkapan budaya atau istilah leksikon.
2. **Definition (Definisi Leksikon)**: Makna dari leksikon.
3. **Example (Contoh Penggunaan)**: Contoh penggunaan leksikon dalam sebuah kalimat.
4. **Cultural Context (Konteks Budaya dan Etimologi)**: Penjelasan mengenai asal-usul (*etymology*), latar belakang, serta nilai filosofis yang terkandung di dalam leksikon.
5. **Domain (Domain Kodifikasi Budaya)**: Menunjukkan kategori ranah budaya berdasarkan taksonomi *Codification Domain System* yang dibuat pada Brawijaya Corpora Project.
6. **Region (Data Geografis)**: Asal daerah/subkultur dari leksikon.
7. **Media (Aset Multimodal)**: Aset multimodal leksikon seperti foto, video, audio, atau objek 3D.

Dalam basis data yang digunakan Brawijaya Corpora Project, struktur ini direalisasikan ke dalam skema *Third Normal Form* (3NF) berbasis PostgreSQL. Entitas utama *LEXICON* berelasi langsung dengan tabel *CODIFICATION DOMAIN*, *SUBCULTURE*, dan *CULTURE*, serta terhubung dengan tabel *ASSET* (multimedia), *REFERENCE*, dan *CONTRIBUTOR* melalui tabel-tabel perantara (*junction tables*).

### 2.1.2 Sistem Pencarian Brawijaya Corpora Project

Sistem backend Brawijaya Corpora saat ini mengimplementasikan mekanisme pencarian berbasis kata kunci melalui fitur *full-text search* pada basis data PostgreSQL. Pencarian ini diimplementasikan dengan fitur *advanced filtering* berdasarkan beberapa parameter, seperti domain kodifikasi, subkultur, dan status publikasi dokumen. Saat ini, sistem pencarian berbasis kata kunci mampu bekerja dengan cepat untuk pencarian kata yang sederhana.

*(Gambar 2.3 Tampilan halaman pencarian leksikon di website BCP)*

Meskipun demikian, pengguna repositori Brawijaya Corpora memiliki latar belakang yang sangat beragam, sehingga memungkinkan beberapa jenis karakteristik kueri yang berbeda. Sebagai contoh, kueri yang dimasukan oleh orang yang memiliki literasi budaya tinggi pada budaya Jawa Timur akan berbeda dengan kueri yang dimasukan oleh orang yang lebih awam. Pengguna yang memiliki literasi budaya tinggi akan memasukkan kueri eksak berupa leksikon atau istilah budaya Jawa Timur. Untuk pengguna yang lebih awam, mereka mungkin akan memasukkan kueri yang lebih deskriptif yang mungkin memiliki kata-kata yang berbeda dari data yang dimiliki sistem. Hal ini dapat menyebabkan munculnya *vocabulary mismatch* yang dapat mengganggu pengalaman pengguna dalam menggunakan sistem pencarian.
