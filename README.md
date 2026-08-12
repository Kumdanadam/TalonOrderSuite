# 🦅 Talon Order Suite for EDMC

[![Elite Dangerous](https://img.shields.io/badge/Game-Elite%20Dangerous-orange.svg)](https://www.elitedangerous.com/)
[![EDMC Plugin](https://img.shields.io/badge/EDMC-Plugin-blue.svg)](https://github.1s/EDCD/EDMarketConnector)
[![Python](https://img.shields.io/badge/Python-3.13%2B-green.svg)](https://www.python.org/)

---

Talon Order Suite
⚠️ GİZLİLİK VE ERİŞİM UYARISI ⚠️
Bu EDMC (Elite Dangerous Market Connector) eklentisi, sadece Talon Order filosu (squadron) üyelerinin kullanımı için kapalı devre bir sistem olarak tasarlanmıştır. Eklentinin merkezi veritabanı (SecureVault v2) dışarıdan erişime tamamen kapalıdır. Filo yönetimi tarafından size tanımlanmış bir Kullanıcı Adı ve Şifre olmadan KOS (Kill on Sight) veritabanına erişemez, veri çekemez veya sistemi kullanamazsınız.

Talon Order Suite, Elite Dangerous evrenindeki düşman komutanları (KOS) ve rakip filoları gerçek zamanlı olarak takip etmenizi, PvP operasyonlarınızı detaylı raporlamanızı ve tuş atamalarınızı (Binds) bulutta güvenle saklamanızı sağlayan kapsamlı bir istihbarat ve operasyon aracıdır.

🚀 Temel Özellikler
📡 Canlı Radar (Live Overlay)
Hedeflediğiniz gemileri, anlık Hull (Gövde), Shield (Kalkan) ve Subsystem (Alt Sistem) can değerleriyle birlikte masaüstünüzde her zaman üstte duran şeffaf bir arayüzde (Overlay) gösterir.

Farenizle ekranın dilediğiniz yerine sürükleyip bırakabilirsiniz.

⚔️ Otomatik Tehdit Algılama ve Discord Entegrasyonu
Sisteminizde veya radarınızda bir "KOS" veya "Enemy" (Düşman Filo üyesi) belirdiğinde eklenti anında sesli alarm verir.

Hedefin gemisi, tehdit seviyesi ve sistem bilgisi (İsteğe bağlı olarak) anında filonun Discord Radar kanalına webhook üzerinden iletilir (Otomatik ve Manuel mod seçenekleri mevcuttur).

📊 PvP Raporlama Sistemi (Kill Tracker)
Belirlediğiniz süre zarfındaki (Son 12 saat veya Tüm Zamanlar) operasyon kayıtlarınızı tarayarak detaylı PvP raporları oluşturur.

Hedeflerin rütbeleri, gemileri, bağlı oldukları Powerplay liderleri ve filolarıyla birlikte şık bir HTML sayfası (Web) veya doğrudan Discord Embed mesajı olarak rapor sunar.

☁️ SecureVault v2 ile Kapalı Devre Senkronizasyon
Firebase tabanlı gelişmiş Rol ve Yetki yönetimi (Master, Admin, User).

Karmaşık veritabanı URL'leri veya gizli güvenlik anahtarları (Secret Keys) ile uğraşmanıza gerek kalmaz. Yalnızca filo yöneticinizden aldığınız Kullanıcı Adı ve Şifre ile giriş yaparsınız.

💾 Bulut ve Lokal Yedekleme (Binds & Logs)
Lokal Yedekleme: Elite Dangerous Log geçmişinizi ve Tuş atamalarınızı (Binds) bilgisayarınızda tek tıkla ZIP dosyası olarak yedekler.

Bulut Binds Yedeklemesi: Tuş atamalarınızı (Binds) formata veya veri kaybına karşı saniyeler içinde şifreli bulut kasanıza kaydeder.

Arayüz üzerinden buluttaki son yedeğinizin Tarihini ve Saatini görebilir, eski yedeği dilediğiniz an tek tıkla silebilirsiniz.

🛠️ Kurulum
Eklentinin en güncel sürümünü (load.py, vb.) ZIP olarak indirin.

EDMC uygulamasını açın. Menüden File -> Settings -> Plugins (Dosya -> Ayarlar -> Eklentiler) sekmesine gidin.

Eklenti klasörünü açın (Open klasör konumu...).

İndirdiğiniz ZIP dosyasının içindeki Talon Order Suite klasörünü bu dizine çıkartın.

EDMC'yi tamamen kapatıp yeniden başlatın.

🔐 İlk Giriş ve Ayarlar
Eklenti yüklendikten sonra EDMC arayüzünde "Talon Order Suite v1.2.0" başlığını göreceksiniz. Sistemi aktif hale getirmek için:

Ayarlar / Giriş butonuna tıklayın.

Açılan pencerede yöneticinizden aldığınız Kullanıcı Adı ve Şifre bilgilerini girerek "Sisteme Giriş Yap" butonuna tıklayın.

Giriş başarılı olduğunda veritabanı otomatik olarak çekilir ve Rolünüz (Örn: USER, ADMIN) ekranda yeşil yazıyla belirir.

(Opsiyonel) Filoya ait Discord Radar Webhook URL'nizi ilgili alana yapıştırıp "Lokal Ayarları Kaydet" diyerek bildirim sistemini aktif edebilirsiniz.

👨‍💻 Rol ve Kullanıcı Yönetimi (Adminler İçin)
Eğer MASTER veya ADMIN yetkisine sahipseniz, "Kullanıcı Yönetimi" sekmesi arayüzünüzde aktif olur:

Yeni filo üyeleri için Kullanıcı Adı ve Şifre oluşturabilirsiniz.

Filonuzdan ayrılan veya yetkisi alınan kullanıcıların hesaplarını sistemden tek tıkla silebilirsiniz.

Toplu Ekleme (Bulk Add) özelliği ile onlarca KOS veya Enemy komutanını tek seferde veritabanına işleyebilirsiniz.

Developed by Cmdr Yu-gen for the Talon Order Squadron.
