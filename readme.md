# 🦅 Talon Order Suite for EDMC

  [Version](https://www.google.com/search?q=https://github.com/Kumdanadam/TalonOrderSuite) 

> ⚠️ **GİZLİLİK VE ERİŞİM UYARISI** Bu EDMC (Elite Dangerous Market Connector) eklentisi, yalnızca **Talon Order** filosu (squadron) üyelerinin kullanımı için kapalı devre bir sistem olarak tasarlanmıştır. Merkezi veritabanı (**SecureVault v2**) ve **Talon Order Squadron Ops Portal** dışarıdan erişime kapalıdır. Filo yönetimi tarafından tanımlanmış Kullanıcı Adı ve Şifre olmadan KOS veritabanına veya filo sistemlerine erişemezsiniz.

**Talon Order Suite**, Elite Dangerous evrenindeki düşman komutanları (KOS) ve rakip filoları gerçek zamanlı olarak takip etmenizi, filo pilotlarının uçuş/BGS/PvP kayıtlarını merkezi olarak arşivlemenizi, PvP operasyonlarınızı raporlamanızı ve tuş atamalarınızı (Binds) bulutta güvenle saklamanızı sağlayan kapsamlı bir istihbarat ve operasyon aracıdır.

## 🚀 Temel Özellikler

### 🌐 Canlı Squadron Log Senkronizasyonu & Ops Portal (Cloudflare D1)

* **Kesintisiz Canlı Kayıt:** Giriş yapmış tüm filo pilotlarının sistem geçişleri (`FSDJump`, `Location`), istasyon inişleri (`Docked`), görevler (`MissionCompleted` / `MissionFailed`), Bounty, Combat Bond, Ticaret (`MarketSell`), Karaborsa (`BlackMarket`), Keşif (Cartographics), Search & Rescue, Suç (`CommitCrime`), Powerplay Merits, `PVPKill` ve `Died` kayıtları arka planda otomatik olarak **Cloudflare Workers + D1** veritabanına aktarılır.
* **Otomatik Geçmiş Log Tarama (Offline Backfill):** Pilotlar birkaç gün EDMC kapalı oynasa bile EDMC'yi tekrar açtıklarında son 7–14 gündeki eksik `Journal*.log` kayıtları çift kayıt oluşturmadan (tekil hash kimliği ile) toplu olarak tamamlanır. İstenirse **Ayarlar / Giriş** içindeki **🔄 Geçmiş Logları Tara (7 Gün)** butonuyla manuel tarama da tetiklenebilir.
* **Helm Web Portalı (Yalnızca ADMIN & MASTER):** GitHub Pages üzerinden yayınlanan Inara.cz tarzı **Talon Order Squadron Ops Portal** arayüzünde yalnızca yetkili Helm üyeleri (`ADMIN` ve `MASTER`) kullanıcı adı/şifresiyle oturum açarak pilot, sistem, istasyon, gemi, Powerplay ve olay türüne göre anlık arama/filtreleme yapabilir.
* **Sistem Bazlı BGS & Influence Raporlama (BGS-Tally Uyumlu):** `https://tick.edcd.io/api/tick` üzerinden güncel BGS tick saatini takip eder; her yeni tick sonrası aktif raporu sıfırlar, yalnızca veri içeren önceki günleri otomatik arşivler ve her sistem için **Toplam Influence**, **Fraksiyon Kırılımı**, **CMDR Katkı Dağılımı (%)** ve tek tıkla **Discord BGS Raporu** sunar.

### ⚔️ Otomatik Tehdit Algılama ve Discord Entegrasyonu

* Sisteminizde veya radarınızda bir **KOS** veya **Enemy** (Düşman CMDR / Düşman Filo üyesi) belirdiğinde eklenti anında sesli alarm verir.
* Hedefin gemisi, tehdit seviyesi ve sistem bilgisi isteğe bağlı olarak filonun Discord Radar kanalına webhook üzerinden iletilir (**Otomatik** ve **Manuel** mod seçenekleri + bekleme süresi ayarı).
* Etkileşim geçmişi uygulama içindeki **Logbook** penceresinde saklanır ve seçilen kayıt tek tıkla Discord'a gönderilebilir.

### 📊 PvP Raporlama Sistemi (Kill Tracker)

* Belirlediğiniz süre zarfındaki (**Son 12 Saat**, **Tüm Zamanlar** veya **Son Leş**) operasyon kayıtlarınızı tarayarak detaylı PvP raporları oluşturur.
* Hedeflerin rütbeleri, gemileri, bağlı oldukları Powerplay liderleri ve filolarıyla birlikte HTML sayfası (Web) veya doğrudan Discord Embed mesajı olarak rapor sunar.

### ☁️ SecureVault v2 & Hibrit Bulut Mimarisi

* **Firebase Realtime Database (`SecureVault v2`):** Rol ve yetki yönetimi (`Master`, `Admin`, `User`), KOS/Düşman listeleri, ortak ayarların dağıtımı ve bulut Binds yedeklemesi için kullanılır.
* **Cloudflare Workers + D1 (SQLite):** Yüksek hacimli pilot uçuş logları ve günlük BGS arşivleri için bant genişliği kotası olmadan hızlı SQL sorgulama sağlar.
* **Otomatik Güncelleme:** GitHub üzerinden yeni sürüm yayınlandığında EDMC ana ekranında tek tıkla güncelleme butonu çıkar.

### 💾 Bulut ve Lokal Yedekleme (Binds & Logs)

* **Lokal Yedekleme:** Elite Dangerous Log geçmişinizi ve Tuş atamalarınızı (Binds) tek tıkla ZIP dosyası olarak bilgisayarınıza yedekler ve geri yükler.
* **Bulut Binds Yedeklemesi:** Tuş atamalarınızı formata veya veri kaybına karşı bulut kasanıza kaydeder; son yedek tarihini arayüzden görüntüleyip tek tıkla geri yükleyebilir veya silebilirsiniz.

## 🛠️ Kurulum

1. Bu repodaki en güncel sürümü (`load.py`, `kosstrack.png` vb.) indirin.
2. **EDMC** uygulamasını açın ve **File → Settings → Plugins** (*Dosya → Ayarlar → Eklentiler*) sekmesine gidin.
3. **Open** butonuna tıklayarak eklenti klasörünü açın.
4. `TalonOrderSuite` klasörünü bu dizine yerleştirin.
5. EDMC'yi tamamen kapatıp yeniden başlatın.

## 🔐 İlk Giriş ve Ayarlar

1. EDMC ana ekranında **Talon Order Suite v1.4.1** başlığını göreceksiniz.
2. **Ayarlar / Giriş** butonuna tıklayın ve filo yönetiminden aldığınız **Kullanıcı Adı** ile **Şifre** bilgilerinizi girerek **Sisteme Giriş Yap** butonuna basın.
3. Giriş başarılı olduğunda KOS/Düşman listeleri ve filo bağlantı ayarları otomatik olarak senkronize edilir, canlı log gönderimi arka planda devreye girer.
4. *(Opsiyonel)* Kişisel sesli alarm, bekleme süresi, dil (**TR / EN**) veya Discord gönderim modunu ayarlayıp **Lokal Ayarları Kaydet** butonuna basın.

## 👨‍💻 Helm Yönetimi (MASTER & ADMIN)

**MASTER** veya **ADMIN** yetkisine sahip Helm üyelerinde ek yönetim araçları otomatik olarak açılır:

* **🌐 Squadron Log Portalını Aç:** EDMC ana ekranından tek tıkla web portalına erişim sağlar (`USER` rolündeki üyelerde görünmez).
* **Merkezi Bağlantı Dağıtımı:** **Ayarlar / Giriş** sekmesinden girilen **Squadron Log API Kodu**, **Cloudflare D1 API URL** ve **Web Log Portalı URL** bilgileri kaydedildiğinde tüm filo pilotlarına otomatik olarak dağıtılır.
* **Kullanıcı Yönetimi:** Yeni filo üyeleri için hesap oluşturabilir veya yetkisi alınan hesapları tek tıkla silebilirsiniz.
* **Toplu Ekleme (Bulk Add):** Onlarca KOS/Enemy CMDR veya düşman filo kodunu tek seferde veritabanına işleyebilirsiniz.

---

*Developed by Cmdr Yu-gen for the Talon Order Squadron.*