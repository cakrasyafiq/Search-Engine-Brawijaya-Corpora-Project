## 4.2 Perhitungan Manual

Subbab ini menyajikan contoh perhitungan manual tahap demi tahap (*worked example*) yang saling terhubung dari hulu ke hilir menggunakan sampel nyata dari korpus `Dataset/Lexicon/Lexicon.csv` dan kueri uji dari `Dataset/Evaluation/eval_v2/test_set.csv`. Kueri sampel yang digunakan pada seluruh rangkaian perhitungan adalah kueri **`Q-059`** bertipe ***Mixed*** dengan teks kueri **`"sacred smoke burner in tengger ritual"`**.

Untuk menjaga keterbacaan verifikasi matematis tanpa mengurangi kesesuaian terhadap implementasi sistem, manualisasi dilakukan pada suatu **korpus mini berjumlah $N = 6$ dokumen sampel nyata** dari domain budaya Tengger pada `Lexicon.csv`, yaitu:
- **$D_1$ (`Prapèn`)**: *Material Culture*, *Definition*: *"An incense burner used in Javanese customary rituals serving as a medium for prayer, offerings, and spiritual communication. Made of clay or metal, it is placed near the sanggar during ceremonies such as weddings, entas-entas, or village cleansing rites. Its smoke is believed to convey sacred messages to ancestors or the supernatural realm."*
- **$D_2$ (`Poten`)**: *Ritual*, *Definition*: *"A sacred ceremonial space in the middle of the sand field at Mount Bromo, serving as the main altar during the Kasada ceremony in the Tengger community..."*
- **$D_3$ (`Tugur`)**: *Ritual*, *Definition*: *"A symbolic title conferred upon the highest leader of the council of shamans in Tengger. The title is used during the cangkriman session of the Karo ritual to guide the sacred riddle dialogue, deliver judgments, and direct spiritual communication."*
- **$D_4$ (`Unan-unan`)**: *Ritual*, *Definition*: *"A scared quinquennial ritual performed in Tengger during a leap month based on the synchronization of the lunar and solar calendars..."*
- **$D_5$ (`Ontokusumo`)**: *Material Culture*, *Definition*: *"A sacred ritual garment worn by Tengger ritual leaders during religious ceremonies..."*
- **$D_6$ (`Entas-entas`)**: *Ritual*, *Variants*: `mentas`, `mentas saka kolam`, `mentas adus`, `nyewu`; *Definition*: *"The Entas-entas ritual purifies ancestors..."*

Berdasarkan *ground truth* pada `test_set.csv` untuk kueri `Q-059`, terdapat 4 dokumen relevan pada korpus, yaitu **`Prapèn`** ($\text{rel} = 2$), **`Poten`** ($\text{rel} = 1$), **`Entas-entas`** ($\text{rel} = 1$), dan **`Jimat klontongan`** ($\text{rel} = 1$), sedangkan dokumen lainnya bernilai $\text{rel} = 0$.

### 4.2.1 Normalisasi Teks

Sebelum pembentukan *inverted index* BM25 maupun pencocokan kueri, seluruh teks dokumen dan teks kueri diproses melalui modul normalisasi dan tokenisasi (`app/search/tokenizer.py`) dengan empat aturan berurutan:

1. **Dekomposisi Unicode NFKD & Penghapusan Diakritik (`strip_accents`)**: Teks didekomposisi menggunakan standar Unicode `NFKD` (*Normalization Form Compatibility Decomposition*) dan seluruh karakter penggabung (*combining diacritical marks*) dihapus, sehingga karakter beraksen seperti `Prapèn` dan `Borèh` diubah menjadi bentuk dasar ASCII `Prapen` dan `Boreh`.
2. ***Case Folding* & Pembersihan Spasi (`normalize_text`)**: Seluruh huruf dikonversi ke huruf kecil (*lowercase*) dan spasi berlebih di awal serta akhir string dipangkas (`strip()`).
3. **Tokenisasi Ekspresi Reguler (`WORD_REGEX`)**: Teks ternormalisasi diekstrak menjadi token kata menggunakan pola `[\w]+(?:-[\w]+)*`, yang mempertahankan kata berpenghubung tunggal/ganda sembari mengabaikan tanda baca seperti koma, titik, dan simbol `&`.
4. **Ekspansi Kata Majemuk Berpenghubung (`expand_compounds = True`)**: Setiap token yang mengandung tanda hubung `-` dipertahankan bentuk utuhnya sekaligus dipecah menjadi sub-token pembentuknya. Sebagai contoh, `among-among` menghasilkan token `["among-among", "among", "among"]`, sedangkan `entas-entas` menghasilkan `["entas-entas", "entas", "entas"]`.

Tabel 4.1 menyajikan contoh penerapan aturan normalisasi teks dan tokenisasi pada beberapa sampel nyata dari korpus leksikon serta kueri uji `Q-059`.

Tabel 4.1 Contoh Hasil Normalisasi Teks dan Tokenisasi

| Sumber Teks | Teks Asli (*Input*) | Setelah `strip_accents` & `normalize_text` | Daftar Token Akhir (`tokenize`) |
| :--- | :--- | :--- | :--- |
| Istilah $D_1$ | `Prapèn` | `prapen` | `["prapen"]` |
| Istilah Sampel | `Borèh` | `boreh` | `["boreh"]` |
| Istilah $D_6$ | `Entas-entas` | `entas-entas` | `["entas-entas", "entas", "entas"]` |
| Istilah Sampel | `Among-among` | `among-among` | `["among-among", "among", "among"]` |
| Kueri `Q-059` | `sacred smoke burner in tengger ritual` | `sacred smoke burner in tengger ritual` | `["sacred", "smoke", "burner", "in", "tengger", "ritual"]` |
| Contoh Kalimat $D_1$ | `Smoke from the prapèn rose high, accompanying the prayers recited during the entas-entas ceremony.` | `smoke from the prapen rose high, accompanying the prayers recited during the entas-entas ceremony.` | `["smoke", "from", "the", "prapen", "rose", "high", "accompanying", "the", "prayers", "recited", "during", "the", "entas-entas", "entas", "entas", "ceremony"]` |

Melalui aturan pada Tabel 4.1, penulisan diakritik daerah tidak menghalangi pencocokan leksikal, sementara kata reduplikasi maupun kata majemuk tetap dapat ditemukan baik melalui frasa utuhnya maupun kata dasarnya.

### 4.2.2 Indeks BM25

Pembangunan indeks BM25 menerapkan pembobotan *multi-field* terhadap **8 atribut tekstual** dengan bobot masing-masing: `term` ($w = 3{,}0$), `variants` ($w = 2{,}2$), `semantic_domain` ($w = 1{,}5$), `culture` ($w = 1{,}3$), `usage_context` ($w = 1{,}3$), `categories` ($w = 1{,}2$), `definition` ($w = 1{,}0$), dan `examples` ($w = 1{,}0$), dengan mengecualikan atribut `etymology`. *Hyperparameter* BM25 ditetapkan sebesar $k_1 = 1{,}5$ dan $b = 0{,}75$ (Robertson & Zaragoza, 2009).

#### 1. Frekuensi Term Terbobot dan Panjang Efektif Dokumen

Untuk setiap token $t$ pada dokumen $D_j$, frekuensi term terbobot dihitung sebagai penjumlahan jumlah kemunculan token pada tiap atribut dikalikan bobot atributnya:

$$tf(t, D_j) = \sum_{f} w_f \cdot \text{count}(t, D_{j,f})$$

Sebagai contoh pada **$D_1$ (`Prapèn`)**, jumlah token hasil tokenisasi pada masing-masing atribut adalah: `term` = 1 token (`prapen`), `variants` = 0 token, `semantic_domain` = 2 token (`material`, `culture`), `culture` = 1 token (`tengger`), `usage_context` = 1 token (`ceremony`), `categories` = 4 token (`ritual`, `belief`, `clothing`, `artefacts`), `definition` = 55 token, dan `examples` = 16 token. Oleh karena itu, panjang efektif dokumen $|D_1|$ adalah:

$$|D_1| = 1(3{,}0) + 0(2{,}2) + 2(1{,}5) + 1(1{,}3) + 1(1{,}3) + 4(1{,}2) + 55(1{,}0) + 16(1{,}0) = 84{,}4$$

Dengan cara yang sama pada lima dokumen sampel lainnya, diperoleh panjang efektif seluruh dokumen pada korpus mini sebagai berikut:
- $|D_1|$ (`Prapèn`) = **$84{,}4$**
- $|D_2|$ (`Poten`) = $1(3{,}0) + 1(1{,}5) + 1(1{,}3) + 1(1{,}3) + 2(1{,}2) + 79(1{,}0) + 20(1{,}0) =$ **$108{,}5$**
- $|D_3|$ (`Tugur`) = $1(3{,}0) + 1(1{,}5) + 1(1{,}3) + 1(1{,}3) + 2(1{,}2) + 39(1{,}0) + 21(1{,}0) =$ **$69{,}5$**
- $|D_4|$ (`Unan-unan`) = $3(3{,}0) + 1(1{,}5) + 1(1{,}3) + 1(1{,}3) + 2(1{,}2) + 73(1{,}0) + 24(1{,}0) =$ **$112{,}5$**
- $|D_5|$ (`Ontokusumo`) = $1(3{,}0) + 2(1{,}5) + 1(1{,}3) + 1(1{,}3) + 2(1{,}2) + 64(1{,}0) + 19(1{,}0) =$ **$94{,}0$**
- $|D_6|$ (`Entas-entas`) = $3(3{,}0) + 7(2{,}2) + 1(1{,}5) + 1(1{,}3) + 1(1{,}3) + 2(1{,}2) + 72(1{,}0) + 27(1{,}0) =$ **$129{,}9$**

Rata-rata panjang dokumen ($\text{avgdl}$) pada korpus mini ($N = 6$) adalah:

$$\text{avgdl} = \frac{1}{N} \sum_{j=1}^{N} |D_j| = \frac{84{,}4 + 108{,}5 + 69{,}5 + 112{,}5 + 94{,}0 + 129{,}9}{6} = \frac{598{,}8}{6} = 99{,}8$$

*(Sebagai pembanding pada eksperimen korpus penuh `Lexicon.csv` berjumlah $N = 169$ entri, indeks yang terbentuk memuat $2.461$ token kosakata unik dengan $\text{avgdl} = 72{,}4266$.)*

#### 2. *Inverted Index* dan Perhitungan IDF Token Kueri

Token kueri `Q-059` terdiri atas himpunan kata `{"sacred", "smoke", "burner", "in", "tengger", "ritual"}`. Sebagai ilustrasi perhitungan frekuensi term terbobot untuk token `ritual` pada $D_2$ (`Poten`), token tersebut muncul 1 kali pada `semantic_domain` ($1 \times 1{,}5$), 1 kali pada `definition` ($1 \times 1{,}0$), dan 1 kali pada `categories` ($1 \times 1{,}2$), sehingga $tf(\text{ritual}, D_2) = 1{,}5 + 1{,}0 + 1{,}2 = 3{,}7$. Sementara itu, token `smoke` pada $D_1$ (`Prapèn`) muncul 1 kali di `definition` ($1{,}0$) dan 1 kali di `examples` ($1{,}0$), sehingga $tf(\text{smoke}, D_1) = 2{,}0$.

Selanjutnya, bobot *Inverse Document Frequency* (IDF) untuk setiap token kueri $q_i$ pada korpus mini ($N = 6$) dihitung menggunakan formulasi Robertson–Spärck Jones dengan *Okapi smoothing* (Robertson & Zaragoza, 2009):

$$\text{IDF}(q_i) = \ln\left(1 + \frac{N - df(q_i) + 0{,}5}{df(q_i) + 0{,}5}\right)$$

Untuk token `smoke` yang hanya muncul pada 1 dokumen ($df = 1$):

$$\text{IDF}(\text{smoke}) = \ln\left(1 + \frac{6 - 1 + 0{,}5}{1 + 0{,}5}\right) = \ln\left(1 + \frac{5{,}5}{1{,}5}\right) = \ln(4{,}6667) = 1{,}5404$$

Sedangkan untuk token umum dalam sampel ini seperti `ritual` yang muncul di seluruh 6 dokumen ($df = 6$):

$$\text{IDF}(\text{ritual}) = \ln\left(1 + \frac{6 - 6 + 0{,}5}{6 + 0{,}5}\right) = \ln\left(1 + \frac{0{,}5}{6{,}5}\right) = \ln(1{,}0769) = 0{,}0741$$

Potongan *inverted index* lengkap beserta nilai $df(q_i)$ dan $\text{IDF}(q_i)$ untuk keenam token kueri `Q-059` disajikan pada Tabel 4.2.

Tabel 4.2 Potongan *Inverted Index*, Frekuensi Dokumen, dan Nilai IDF Token Kueri `Q-059` ($N = 6$)

| Token Kueri ($q_i$) | $df(q_i)$ | $\text{IDF}(q_i)$ | *Postings List* (`Dokumen: weighted_tf`) |
| :--- | :---: | :---: | :--- |
| `sacred` | 6 | 0,0741 | $\{D_1: 1{,}0;\; D_2: 2{,}0;\; D_3: 2{,}0;\; D_4: 1{,}0;\; D_5: 3{,}0;\; D_6: 2{,}0\}$ |
| `smoke` | 1 | **1,5404** | $\{D_1: 2{,}0\}$ |
| `burner` | 1 | **1,5404** | $\{D_1: 1{,}0\}$ |
| `in` | 6 | 0,0741 | $\{D_1: 1{,}0;\; D_2: 3{,}0;\; D_3: 2{,}0;\; D_4: 1{,}0;\; D_5: 2{,}0;\; D_6: 2{,}0\}$ |
| `tengger` | 6 | 0,0741 | $\{D_1: 1{,}3;\; D_2: 4{,}3;\; D_3: 2{,}3;\; D_4: 2{,}3;\; D_5: 2{,}3;\; D_6: 1{,}3\}$ |
| `ritual` | 6 | 0,0741 | $\{D_1: 1{,}2;\; D_2: 3{,}7;\; D_3: 4{,}7;\; D_4: 4{,}7;\; D_5: 3{,}0;\; D_6: 3{,}7\}$ |

Tabel 4.2 memperlihatkan bahwa token yang spesifik (`smoke` dan `burner`) langsung memperoleh bobot diskriminatif tinggi ($\text{IDF} = 1{,}5404$), sedangkan token yang tersebar di banyak dokumen memperoleh bobot rendah ($0{,}0741$).

### 4.2.3 Indeks HNSW

Pada jalur *dense semantic retrieval*, setiap entri leksikon diformat melalui `prepare_lexicon_text` (menggabungkan `Term`, `Culture`, `Semantic Domain`, `Word Class`, `Definition`, `Variants`, dan `Examples`), lalu dipetakan oleh model `BAAI/bge-m3` menjadi vektor berdimensi $1024$ yang telah dinormalisasi L2 ($\|v\|_2 = 1$). Karena vektor telah memiliki panjang satuan ($\|q\|_2 = \|d\|_2 = 1$), perhitungan *cosine similarity* pada indeks HNSW (`vector_cosine_ops` di `pgvector`) disederhanakan menjadi operasi *dot product*, sedangkan jarak kosinus (`<=>`) merupakan komplemennya terhadap 1:

$$\text{similarity}(q, d) = \cos(q, d) = \sum_{m=1}^{M} q_m \cdot d_m, \qquad \text{distance}(q, d) = 1 - \cos(q, d)$$

Untuk mengilustrasikan perhitungan matematisnya secara manual, misalkan representasi vektor padat 1024 dimensi diproyeksikan ke ruang contoh **4 dimensi** yang tetap mempertahankan sifat normalisasi L2 ($\|v\|_2 = 1{,}0000$). Misalkan vektor kueri $q$ (`"sacred smoke burner in tengger ritual"`) adalah:

$$v_q = [0{,}5000,\; 0{,}5000,\; 0{,}5000,\; 0{,}5000], \quad \|v_q\|_2 = \sqrt{4 \times 0{,}5000^2} = 1{,}0000$$

Sementara itu, vektor ternormalisasi L2 untuk keenam dokumen sampel ditunjukkan pada Tabel 4.3. Sebagai contoh perhitungan manual untuk **$D_1$ (`Prapèn`)** dengan $v_{D_1} = [0{,}6939,\; 0{,}6939,\; 0{,}1361,\; 0{,}1361]$:

$$\cos(q, D_1) = (0{,}5000)(0{,}6939) + (0{,}5000)(0{,}6939) + (0{,}5000)(0{,}1361) + (0{,}5000)(0{,}1361) = 0{,}8300$$

$$\text{distance}(q, D_1) = 1 - 0{,}8300 = 0{,}1700$$

Hasil perhitungan *cosine similarity* dan *cosine distance* untuk seluruh enam dokumen sampel dirangkum pada Tabel 4.3.

Tabel 4.3 Ilustrasi Vektor 4 Dimensi Ternormalisasi L2, *Cosine Similarity*, dan *Cosine Distance*

| Dokumen | Istilah (*Term*) | Vektor Proyeksi 4-d ($v_{D_j}$) | Norm ($\|v_{D_j}\|_2$) | $\cos(q, D_j)$ | $\text{distance}(q, D_j)$ |
| :---: | :--- | :--- | :---: | :---: | :---: |
| $D_1$ | `Prapèn` | `[0,6939; 0,6939; 0,1361; 0,1361]` | 1,0000 | 0,8300 | 0,1700 |
| $D_2$ | `Poten` | `[0,6851; 0,1749; 0,6851; 0,1749]` | 1,0000 | **0,8600** | **0,1400** |
| $D_3$ | `Tugur` | `[0,7050; 0,7050; 0,0550; 0,0550]` | 1,0000 | 0,7600 | 0,2400 |
| $D_4$ | `Unan-unan` | `[0,7070; 0,0130; 0,0130; 0,7070]` | 1,0000 | 0,7200 | 0,2800 |
| $D_5$ | `Ontokusumo` | `[0,7066; -0,0266; 0,7066; -0,0266]` | 1,0000 | 0,6800 | 0,3200 |
| $D_6$ | `Entas-entas` | `[0,7012; -0,0912; -0,0912; 0,7012]` | 1,0000 | 0,6100 | 0,3900 |

Pada indeks graf berlapis HNSW (Malkov & Yashunin, 2020), keenam simpul dokumen tersebut didistribusikan ke lapisan hierarkis secara probabilistik dan ditelusuri melalui mekanisme *hierarchical greedy search*:
1. **Lapisan Teratas (Level 2):** Misalkan hanya memuat simpul $D_6$ (`Entas-entas`) sebagai *entry point* awal dengan tautan jarak jauh menuju $D_4$ (`Unan-unan`). Dari $D_6$ ($\text{dist} = 0{,}3900$), algoritma memeriksa tetangganya $D_4$ ($\text{dist} = 0{,}2800 < 0{,}3900$), sehingga berpindah ke $D_4$ sebagai minimum lokal Level 2 lalu turun ke Level 1.
2. **Lapisan Menengah (Level 1):** Memuat simpul $\{D_1, D_4, D_5, D_6\}$, dengan $D_4$ terhubung ke $D_5$ ($\text{dist} = 0{,}3200$) dan $D_1$ ($\text{dist} = 0{,}1700$). Penelusuran rakus berpindah dari $D_4$ ke $D_1$ karena jaraknya paling kecil ($0{,}1700$), lalu mencapai minimum lokal Level 1 dan turun ke Level 0.
3. **Lapisan Dasar (Level 0):** Memuat seluruh simpul $\{D_1, D_2, D_3, D_4, D_5, D_6\}$ dengan koneksi tetangga terdekat yang rapat. Berawal dari $D_1$ ($\text{dist} = 0{,}1700$), algoritma mengevaluasi tetangga lokalnya—antara lain $D_2$ ($\text{dist} = 0{,}1400$) dan $D_3$ ($\text{dist} = 0{,}2400$)—lalu berpindah ke $D_2$ yang merupakan minimum global terdekat. Daftar kandidat Top-5 yang dikembalikan oleh jalur HNSW berdasarkan $\text{similarity}$ tertinggi adalah **`Poten` ($0{,}8600$)**, **`Prapèn` ($0{,}8300$)**, **`Tugur` ($0{,}7600$)**, **`Unan-unan` ($0{,}7200$)**, dan **`Ontokusumo` ($0{,}6800$)**, sementara `Entas-entas` ($0{,}6100$) berada pada peringkat ke-6 di luar batas kandidat Top-5.

### 4.2.4 BM25 Retrieval

Untuk menghitung skor mentah BM25 setiap dokumen $D$ terhadap kueri $Q$, digunakan persamaan Okapi BM25 dengan himpunan token unik kueri $q_i \in Q$, *hyperparameter* $k_1 = 1{,}5$, $b = 0{,}75$, dan $\text{avgdl} = 99{,}8$ (Robertson & Zaragoza, 2009):

$$\text{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{tf(q_i, D) \cdot (k_1 + 1)}{tf(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

Sebagai rincian perhitungan untuk **$D_1$ (`Prapèn`)** yang memiliki $|D_1| = 84{,}4$, faktor normalisasi panjang dokumennya adalah:

$$L(D_1) = 1 - 0{,}75 + 0{,}75 \cdot \left(\frac{84{,}4}{99{,}8}\right) = 0{,}25 + 0{,}75(0{,}845691) = 0{,}8843$$

Kontribusi skor per token kueri pada $D_1$ dihitung sebagai berikut:
- `sacred` ($tf = 1{,}0$, $\text{IDF} = 0{,}074108$): $0{,}074108 \cdot \frac{1{,}0 \cdot 2{,}5}{1{,}0 + 1{,}5(0{,}8843)} = 0{,}074108 \cdot \frac{2{,}5}{2{,}3264} = 0{,}0796$
- `smoke` ($tf = 2{,}0$, $\text{IDF} = 1{,}540445$): $1{,}540445 \cdot \frac{2{,}0 \cdot 2{,}5}{2{,}0 + 1{,}5(0{,}8843)} = 1{,}540445 \cdot \frac{5{,}0}{3{,}3264} = 2{,}3155$
- `burner` ($tf = 1{,}0$, $\text{IDF} = 1{,}540445$): $1{,}540445 \cdot \frac{1{,}0 \cdot 2{,}5}{1{,}0 + 1{,}5(0{,}8843)} = 1{,}540445 \cdot \frac{2{,}5}{2{,}3264} = 1{,}6554$
- `in` ($tf = 1{,}0$, $\text{IDF} = 0{,}074108$): $0{,}0796$
- `tengger` ($tf = 1{,}3$, $\text{IDF} = 0{,}074108$): $0{,}074108 \cdot \frac{1{,}3 \cdot 2{,}5}{1{,}3 + 1{,}5(0{,}8843)} = 0{,}074108 \cdot \frac{3{,}25}{2{,}6264} = 0{,}0917$
- `ritual` ($tf = 1{,}2$, $\text{IDF} = 0{,}074108$): $0{,}074108 \cdot \frac{1{,}2 \cdot 2{,}5}{1{,}2 + 1{,}5(0{,}8843)} = 0{,}074108 \cdot \frac{3{,}0}{2{,}5264} = 0{,}0880$

Penjumlahan seluruh komponen tersebut menghasilkan skor dasar $\text{BM25}(D_1, Q) = 0{,}0796 + 2{,}3155 + 1{,}6554 + 0{,}0796 + 0{,}0917 + 0{,}0880 = \mathbf{4{,}3099}$.

Selanjutnya, implementasi (`app/search/bm25_index.py`) memeriksa aturan pengali ***exact match boost***:
- Pengali **$\times 1{,}40$** apabila `normalize_text(D.term) == normalize_text(Q)`.
- Pengali **$\times 1{,}15$** apabila `normalize_text(Q)` merupakan *substring* dari `normalize_text(D.term)`.

Karena `Q-059` (`"sacred smoke burner in tengger ritual"`) bertipe *Mixed* dan bukan nama istilah langsung, tidak ada dokumen sampel yang memenuhi kondisi kesamaan penuh maupun *substring* terhadap `D.term`, sehingga faktor pengali pada kueri ini bernilai **$1{,}00$**. *(Sebagai ilustrasi mekanisme bonus, apabila pengguna memasukkan kueri Exact term `Q' = "prapen"`, maka karena `normalize_text("Prapèn") == normalize_text("prapen")`, skor dasar $D_1$ sebesar $1{,}9331$ akan dikalikan $1{,}40$ menjadi $2{,}7063$.)*

Rekapitulasi skor dan pemeringkatan BM25 untuk keenam dokumen sampel terhadap `Q-059` disajikan pada Tabel 4.4.

Tabel 4.4 Hasil Perhitungan Skor dan Peringkat BM25 untuk Kueri `Q-059`

| Peringkat BM25 | Dokumen | Istilah (*Term*) | $\|D_j\|$ | Faktor $L(D_j)$ | Skor Dasar BM25 | Pengali *Boost* | Skor Akhir ($S_{\text{sparse}}$) |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | $D_1$ | `Prapèn` | 84,4 | 0,8843 | 4,3099 | $\times 1{,}00$ | **4,3099** |
| **2** | $D_3$ | `Tugur` | 69,5 | 0,7723 | 0,5065 | $\times 1{,}00$ | **0,5065** |
| **3** | $D_2$ | `Poten` | 108,5 | 1,0654 | 0,4883 | $\times 1{,}00$ | **0,4883** |
| **4** | $D_5$ | `Ontokusumo` | 94,0 | 0,9564 | 0,4727 | $\times 1{,}00$ | **0,4727** |
| **5** | $D_6$ | `Entas-entas` | 129,9 | 1,2262 | 0,3935 | $\times 1{,}00$ | **0,3935** |
| 6 | $D_4$ | `Unan-unan` | 112,5 | 1,0954 | 0,3855 | $\times 1{,}00$ | 0,3855 |

Perhatikan bahwa $D_3$ (`Tugur`, $0{,}5065$) mengungguli $D_2$ (`Poten`, $0{,}4883$) pada BM25 karena panjang efektif dokumen `Tugur` lebih ringkas ($69{,}5 < 108{,}5$) dengan bobot token `ritual` yang lebih tinggi ($4{,}7 > 3{,}7$). Mengikuti batas *candidate pool* Top-5 pada contoh mini ini, lima kandidat teratas yang diteruskan dari jalur BM25 ke tahap fusi adalah $\{D_1, D_3, D_2, D_5, D_6\}$, sedangkan $D_4$ berada di luar daftar kandidat BM25.

### 4.2.5 Minmax Normalization

Dalam `app/services/hybrid_service.py`, sistem mengambil *candidate pool* berukuran `max(top_k * 3, 50) = 50` pada korpus penuh dari masing-masing jalur sebelum menormalkan skor. Mengikuti pola tersebut pada contoh korpus mini dengan batas pool 5 kandidat teratas per jalur, diperoleh dua himpunan skor mentah:
- **Kandidat BM25 ($S_{\text{sparse}}$):** $\{D_1: 4{,}3099;\; D_3: 0{,}5065;\; D_2: 0{,}4883;\; D_5: 0{,}4727;\; D_6: 0{,}3935\}$, dengan $S_{\min,\text{sparse}} = 0{,}3935$ dan $S_{\max,\text{sparse}} = 4{,}3099$ (rentang $= 3{,}9164$).
- **Kandidat BGE-M3/HNSW ($S_{\text{dense}}$):** $\{D_2: 0{,}8600;\; D_1: 0{,}8300;\; D_3: 0{,}7600;\; D_4: 0{,}7200;\; D_5: 0{,}6800\}$, dengan $S_{\min,\text{dense}} = 0{,}6800$ dan $S_{\max,\text{dense}} = 0{,}8600$ (rentang $= 0{,}1800$).

Masing-masing himpunan kandidat dinormalisasi ke interval $[0, 1]$ menggunakan rumus Normalisasi Min-Max (Posokhov et al., 2026):

$$S' = \frac{S - S_{\min}}{S_{\max} - S_{\min}}$$

Aturan penanganan kasus khusus (*edge case*) pada fungsi `min_max_normalize`:
1. Apabila seluruh kandidat pada satu jalur memiliki skor identik ($S_{\max} = S_{\min}$), maka skor ternormalisasi ditetapkan sebesar $1{,}0$ jika $S_{\max} > 0$ atau $0{,}0$ jika $S_{\max} \le 0$.
2. Apabila suatu dokumen dalam gabungan kandidat (*candidate union*) tidak muncul pada daftar kandidat salah satu jalur, maka skor ternormalisasi dokumen tersebut pada jalur yang tidak menemukannya diberi nilai **$0{,}0000$** (seperti $D_4$ pada jalur BM25 dan $D_6$ pada jalur HNSW).

Contoh perhitungan manual untuk **$D_1$ (`Prapèn`)** dan **$D_2$ (`Poten`)**:

$$S'_{\text{sparse}}(D_1) = \frac{4{,}3099 - 0{,}3935}{4{,}3099 - 0{,}3935} = \frac{3{,}9164}{3{,}9164} = 1{,}0000, \qquad S'_{\text{dense}}(D_1) = \frac{0{,}8300 - 0{,}6800}{0{,}8600 - 0{,}6800} = \frac{0{,}1500}{0{,}1800} = 0{,}8333$$

$$S'_{\text{sparse}}(D_2) = \frac{0{,}4883 - 0{,}3935}{3{,}9164} = \frac{0{,}0948}{3{,}9164} = 0{,}0242, \qquad S'_{\text{dense}}(D_2) = \frac{0{,}8600 - 0{,}6800}{0{,}1800} = \frac{0{,}1800}{0{,}1800} = 1{,}0000$$

Hasil lengkap normalisasi Min-Max untuk keenam dokumen dalam *candidate union* disajikan pada Tabel 4.5.

Tabel 4.5 Perbandingan Skor Sebelum dan Sesudah Normalisasi Min-Max (`Q-059`)

| Dokumen | Istilah (*Term*) | $S_{\text{sparse}}$ (Mentah) | $S'_{\text{sparse}}$ (Min-Max) | $S_{\text{dense}}$ (Mentah) | $S'_{\text{dense}}$ (Min-Max) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| $D_1$ | `Prapèn` | 4,3099 | **1,0000** | 0,8300 | 0,8333 |
| $D_2$ | `Poten` | 0,4883 | 0,0242 | 0,8600 | **1,0000** |
| $D_3$ | `Tugur` | 0,5065 | 0,0289 | 0,7600 | 0,4444 |
| $D_4$ | `Unan-unan` | *— (tidak masuk)* | 0,0000 | 0,7200 | 0,2222 |
| $D_5$ | `Ontokusumo` | 0,4727 | 0,0202 | 0,6800 | 0,0000 |
| $D_6$ | `Entas-entas` | 0,3935 | 0,0000 | *— (tidak masuk)* | 0,0000 |

### 4.2.6 Weighted Score Fusion

Skor ternormalisasi dari kedua jalur digabungkan menggunakan *weighted score fusion* (Bruch et al., 2023):

$$S_{\text{hybrid}}(d, q) = \alpha \cdot S'_{\text{dense}}(d, q) + (1 - \alpha) \cdot S'_{\text{sparse}}(d, q)$$

Sesuai kesepakatan konfigurasi representatif *Hybrid Retrieval* penelitian ini, digunakan parameter bobot **$\alpha = 0{,}60$** ($w_{\text{dense}} = 0{,}60$ untuk BGE-M3 dan $w_{\text{sparse}} = 0{,}40$ untuk BM25). Nilai ekstrem $\alpha = 1{,}00$ tidak digunakan sebagai hasil *Hybrid Retrieval* karena menihilkan kontribusi BM25 sehingga menghasilkan peringkat yang identik dengan *dense retrieval* tunggal (`BGE-M3`).

Perhitungan skor fusi terbobot untuk setiap dokumen dalam *candidate union* adalah sebagai berikut:
- **$D_1$ (`Prapèn`)**: $S_{\text{hybrid}} = 0{,}60(0{,}8333) + 0{,}40(1{,}0000) = 0{,}5000 + 0{,}4000 = \mathbf{0{,}9000}$
- **$D_2$ (`Poten`)**: $S_{\text{hybrid}} = 0{,}60(1{,}0000) + 0{,}40(0{,}0242) = 0{,}6000 + 0{,}0097 = \mathbf{0{,}6097}$
- **$D_3$ (`Tugur`)**: $S_{\text{hybrid}} = 0{,}60(0{,}4444) + 0{,}40(0{,}0289) = 0{,}2667 + 0{,}0115 = \mathbf{0{,}2782}$
- **$D_4$ (`Unan-unan`)**: $S_{\text{hybrid}} = 0{,}60(0{,}2222) + 0{,}40(0{,}0000) = 0{,}1333 + 0{,}0000 = \mathbf{0{,}1333}$
- **$D_5$ (`Ontokusumo`)**: $S_{\text{hybrid}} = 0{,}60(0{,}0000) + 0{,}40(0{,}0202) = 0{,}0000 + 0{,}0081 = \mathbf{0{,}0081}$
- **$D_6$ (`Entas-entas`)**: $S_{\text{hybrid}} = 0{,}60(0{,}0000) + 0{,}40(0{,}0000) = \mathbf{0{,}0000}$

Pengurutan menurun (*descending*) dengan batas potong $k = 5$ menghasilkan daftar peringkat akhir Top-5 pada Tabel 4.6.

Tabel 4.6 Daftar Peringkat Akhir Top-5 Hasil *Weighted Score Fusion* ($\alpha = 0{,}60$)

| Peringkat Akhir ($i$) | Dokumen | Istilah (*Term*) | Kontribusi Semantik ($0{,}60 \cdot S'_{\text{dense}}$) | Kontribusi Leksikal ($0{,}40 \cdot S'_{\text{sparse}}$) | Skor Hybrid ($S_{\text{hybrid}}$) | Label Relevansi (*Ground Truth*) |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| **1** | $D_1$ | `Prapèn` | 0,5000 | 0,4000 | **0,9000** | 2 |
| **2** | $D_2$ | `Poten` | 0,6000 | 0,0097 | **0,6097** | 1 |
| **3** | $D_3$ | `Tugur` | 0,2667 | 0,0115 | **0,2782** | 0 |
| **4** | $D_4$ | `Unan-unan` | 0,1333 | 0,0000 | **0,1333** | 0 |
| **5** | $D_5$ | `Ontokusumo` | 0,0000 | 0,0081 | **0,0081** | 0 |

Daftar peringkat Top-5 pada Tabel 4.6—yaitu `[Prapèn, Poten, Tugur, Unan-unan, Ontokusumo]`—memperlihatkan sinergi fusi skor secara nyata: keunggulan leksikal BM25 mempertahankan target utama `Prapèn` ($\text{rel} = 2$) di peringkat ke-1, sementara sinyal semantik BGE-M3 mengangkat `Poten` ($\text{rel} = 1$) ke peringkat ke-2.

### 4.2.7 Normalized Discounted Cumulative Gain

Evaluasi kualitas pemeringkatan berjenjang pada $k = 5$ dihitung menggunakan metrik **NDCG@5** (`evaluation/metrics.py`) terhadap daftar Top-5 pada Tabel 4.6 dengan *ground truth* kueri `Q-059` (`Prapèn`: 2, `Poten`: 1, `Entas-entas`: 1, `Jimat klontongan`: 1).

#### 1. Perhitungan *Discounted Cumulative Gain* (DCG@5)

Menggunakan fungsi *exponential gain* $(2^{\text{rel}_i} - 1)$ dan faktor diskon $\log_2(i + 1)$:

$$\text{DCG}@5 = \sum_{i=1}^{5} \frac{2^{\text{rel}_i} - 1}{\log_2(i + 1)}$$

Rincian kontribusi pada tiap posisi peringkat $i = 1 \dots 5$:
- $i = 1$ (`Prapèn`, $\text{rel}_1 = 2$): $\frac{2^2 - 1}{\log_2(2)} = \frac{3}{1{,}0000} = 3{,}0000$
- $i = 2$ (`Poten`, $\text{rel}_2 = 1$): $\frac{2^1 - 1}{\log_2(3)} = \frac{1}{1{,}5850} = 0{,}6309$
- $i = 3$ (`Tugur`, $\text{rel}_3 = 0$): $\frac{2^0 - 1}{\log_2(4)} = \frac{0}{2{,}0000} = 0{,}0000$
- $i = 4$ (`Unan-unan`, $\text{rel}_4 = 0$): $\frac{2^0 - 1}{\log_2(5)} = \frac{0}{2{,}3219} = 0{,}0000$
- $i = 5$ (`Ontokusumo`, $\text{rel}_5 = 0$): $\frac{2^0 - 1}{\log_2(6)} = \frac{0}{2{,}5850} = 0{,}0000$

$$\text{DCG}@5 = 3{,}0000 + 0{,}6309 + 0 + 0 + 0 = 3{,}6309$$

#### 2. Perhitungan *Ideal Discounted Cumulative Gain* (IDCG@5)

Seluruh nilai relevansi pada *ground truth* diurutkan menurun pada posisi $i = 1 \dots \min(5, |\text{GT}|) = 4$, yaitu `[2, 1, 1, 1]`:

$$\text{IDCG}@5 = \frac{2^2 - 1}{\log_2(2)} + \frac{2^1 - 1}{\log_2(3)} + \frac{2^1 - 1}{\log_2(4)} + \frac{2^1 - 1}{\log_2(5)} = 3{,}0000 + 0{,}6309 + 0{,}5000 + 0{,}4307 = 4{,}5616$$

#### 3. Perhitungan NDCG@5

$$\text{NDCG}@5 = \frac{\text{DCG}@5}{\text{IDCG}@5} = \frac{3{,}6309}{4{,}5616} = \mathbf{0{,}7960}$$

Nilai $\text{NDCG}@5 = 0{,}7960$ ini tepat sama dengan catatan per kueri *Hybrid Retrieval* ($\alpha = 0{,}60$) untuk `Q-059` pada eksperimen aktual (`per_query_results.csv`), dan lebih tinggi daripada skor tunggal BM25 ($0{,}6577$) maupun BGE-M3 ($0{,}6342$) pada kueri yang sama.

### 4.2.8 Mean Reciprocal Rank

Metrik *Reciprocal Rank* ($RR$) menilai seberapa cepat sistem memunculkan dokumen relevan pertama ($\text{rel} \ge 1$) pada daftar Top-5:

$$RR_j = \begin{cases} \dfrac{1}{rank_j}, & \text{jika ditemukan dokumen relevan pada Top-5} \\ 0, & \text{jika tidak ada dokumen relevan pada Top-5} \end{cases}$$

Pada daftar Top-5 hasil *Hybrid Retrieval* ($\alpha = 0{,}60$) untuk kueri **`Q-059`** (`[Prapèn, Poten, Tugur, Unan-unan, Ontokusumo]`), dokumen relevan pertama adalah `Prapèn` ($\text{rel} = 2$) yang sudah menempati peringkat ke-1 ($rank_1 = 1$), sehingga:

$$RR_{\text{Q-059}} = \frac{1}{1} = \mathbf{1{,}0000}$$

Untuk mengilustrasikan agregasi **Mean Reciprocal Rank (MRR)** pada beberapa kueri uji, misalkan dievaluasi 3 kueri sampel dari `test_set.csv` pada luaran *Hybrid Retrieval* ($\alpha = 0{,}60$):
1. **`Q-059`** (*Mixed*): dokumen relevan pertama (`Prapèn`) di peringkat ke-1 $\implies RR_1 = \frac{1}{1} = 1{,}0000$.
2. **`Q-054`** (*Mixed*, `"riddle in karo ritual"`, luaran `[Karo, Tugur, Cangkriman, Kertijaya, Sodoran]`): dokumen relevan pertama (`Tugur`, $\text{rel} = 1$) di peringkat ke-2 $\implies RR_2 = \frac{1}{2} = 0{,}5000$.
3. **`Q-007`** (*Conceptual*, `"requesting a favor"`, luaran `[Slametan, Walagara, Nyambat, Sam, Sayut]`): dokumen relevan pertama (`Nyambat`, $\text{rel} = 2$) di peringkat ke-3 $\implies RR_3 = \frac{1}{3} = 0{,}3333$.

Maka nilai MRR agregat untuk ketiga kueri tersebut adalah:

$$\text{MRR} = \frac{1}{|Q|} \sum_{j=1}^{|Q|} RR_j = \frac{1{,}0000 + 0{,}5000 + 0{,}3333}{3} = \mathbf{0{,}6111}$$

### 4.2.9 Precision

Metrik **Precision@5** mengukur proporsi dokumen relevan ($\text{rel} \ge 1$) di antara 5 dokumen teratas yang dikembalikan oleh sistem:

$$\text{Precision}@5 = \frac{|\text{Retrieved}@5 \cap \text{Relevant}|}{5}$$

Dari daftar Top-5 hasil *Hybrid Retrieval* ($\alpha = 0{,}60$) untuk kueri `Q-059` (`[Prapèn, Poten, Tugur, Unan-unan, Ontokusumo]`), terdapat **2 dokumen relevan** (`Prapèn` dan `Poten`), sedangkan 3 dokumen lainnya (`Tugur`, `Unan-unan`, `Ontokusumo`) tidak termasuk dalam *ground truth*. Dengan demikian:

$$\text{Precision}@5 = \frac{2}{5} = \mathbf{0{,}4000}$$

Nilai $0{,}4000$ menunjukkan bahwa $40\%$ dari lima dokumen yang ditampilkan pada peringkat teratas merupakan entri leksikon yang relevan terhadap kueri pengguna.

### 4.2.10 Recall

Metrik **Recall@5** mengukur proporsi dokumen relevan yang berhasil ditemukan dalam Top-5 terhadap keseluruhan dokumen relevan yang tercatat di *ground truth* untuk kueri tersebut:

$$\text{Recall}@5 = \frac{|\text{Retrieved}@5 \cap \text{Relevant}|}{|\text{Total Relevant}|}$$

Untuk kueri `Q-059`, himpunan *ground truth* memiliki total **$|\text{Total Relevant}| = 4$** dokumen relevan (`Prapèn`, `Poten`, `Entas-entas`, dan `Jimat klontongan`), sedangkan pada daftar Top-5 sistem berhasil menemukan **2 dokumen relevan** (`Prapèn` dan `Poten`). Oleh karena itu:

$$\text{Recall}@5 = \frac{2}{4} = \mathbf{0{,}5000}$$

Nilai $0{,}5000$ mengindikasikan bahwa separuh ($50\%$) dari seluruh entri leksikon relevan yang tersedia untuk kueri `Q-059` berhasil tercakup dalam lima peringkat teratas, sementara dua entri terkait lainnya (`Entas-entas` dan `Jimat klontongan`) tidak masuk ke dalam Top-5.
