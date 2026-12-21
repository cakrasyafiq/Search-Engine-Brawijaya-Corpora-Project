## 2.3 Keyword-Based Search

Menurut Hussan (2020), *Keyword-based search* atau pencarian berbasis kata kunci merupakan pendekatan IR konvensional yang bekerja dengan pencocokan sintaksis antar kata dalam kueri pengguna dengan teks dokumen yang tersimpan dalam repositori. Pendekatan ini mengandalkan struktur *inverted index* dan representasi renggang atau *sparse representation* untuk memetakan frekuensi kemunculan setiap istilah di dalam korpus. Ketika pengguna memasukkan kueri, mesin pencari melakukan pencocokan istilah dalam kueri dan mengembalikan dokumen-dokumen yang memuat kata-kata tersebut.

Keunggulan utama dari *keyword-based search* terletak pada kesederhanaan implementasi serta efisiensi komputasinya yang sangat tinggi dalam memproses pencarian pada repositori teks berskala besar (Hussan, 2020). Sistem ini memiliki presisi dan efisiensi yang tinggi apabila pengguna mencari data tertentu menggunakan istilah yang sama. Meski demikian, Hussan (2020) menegaskan bahwa kelemahan utama dari *keyword-based search* adalah tidak mampu menangkap makna intrinsik sebuah kata atau keterkaitan konseptual antar kata. Sistem ini rentan terhadap fenomena *vocabulary mismatch*, karena pengguna mungkin menggunakan kueri yang tidak memiliki kecocokan kata secara harfiah dengan kueri pengguna.

### 2.3.1 Algoritma BM25 (Best Matching 25)

Menurut Robertson & Zaragoza (2009), algoritma BM25 (*Best Matching 25*) merupakan algoritma yang berakar pada prinsip pemeringkatan probabilitas. BM25 memanfaatkan model probabilistik *2-Poisson* dan konsep *eliteness* untuk melakukan estimasi probabilitas relevansi sebuah dokumen terhadap kueri pengguna. Estimasi ini dilakukan menggunakan perhitungan frekuensi kemunculan istilah (*term frequency*), kelangkaan istilah di seluruh korpus (*inverse document frequency*), dan normalisasi panjang dokumen.

Secara matematis, fungsi penilaian BM25 untuk menghitung skor relevansi dokumen terhadap kueri dirumuskan sebagai berikut:

$$\text{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{tf(q_i, D) \cdot (k_1 + 1)}{tf(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

Di mana :

- $tf(q_i, D)$ menyatakan frekuensi kemunculan kata kunci $q_i$ di dalam dokumen $D$.
- $|D|$ menyatakan panjang dokumen $D$ (jumlah total kata) sedangkan $\text{avgdl}$ (*average document length*) adalah rata-rata panjang dokumen pada keseluruhan koleksi korpus.
- $\text{IDF}(q_i)$ merupakan bobot *Inverse Document Frequency* yang mengukur tingkat spesifisitas atau daya pembeda dari istilah $q_i$, dirumuskan sebagai:

$$\text{IDF}(q_i) = \ln \left( \frac{N - n(q_i) + 0.5}{n(q_i) + 0.5} + 1 \right)$$

Dengan $N$ menyatakan total jumlah dokumen dalam korpus dan $n(q_i)$ adalah jumlah dokumen yang memuat kata kunci $q_i$. Kata-kata umum yang muncul di banyak dokumen akan memperoleh bobot IDF mendekati nol, sedangkan kata-kata yang langka dan spesifik akan memperoleh bobot diskriminasi yang tinggi.
