import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import winsound
import requests
import threading
import logging
import time
import urllib.parse
import webbrowser
import shutil
import zipfile
import re
import traceback
import base64
import tempfile
import ssl
import hashlib
try:
    from config import config as edmc_config
except Exception:
    edmc_config = None
from datetime import datetime, timedelta
from collections import Counter
from requests.adapters import HTTPAdapter
from urllib3.poolmanager import PoolManager

# ==========================================
# EKLENTİ BİLGİLERİ VE GITHUB GÜNCELLEYİCİ
# ==========================================
VERSION = "1.4.1"
GITHUB_USER = "Kumdanadam"
GITHUB_REPO = "TalonOrderSuite"

# FIREBASE SABİTLERİ
FIREBASE_URL = "https://kos-tracker-default-rtdb.europe-west1.firebasedatabase.app"
FIREBASE_VAULT = "TalonOrder_SecureVault_v2"
PLUGIN_NAME = "Talon Order Suite"
DB_FILE = ""
PLUGIN_DIR = ""
LOG_PATH = os.path.join(os.path.expanduser("~"), "Saved Games", "Frontier Developments", "Elite Dangerous")
BINDS_PATH = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser("~")), "Frontier Developments", "Elite Dangerous", "Options", "Bindings")

# ==========================================
# GÜVENLİ SSL / TLS ADAPTÖRÜ (INVALID_SESSION_ID ÇÖZÜMÜ)
# ==========================================
class SafeSSLAdapter(HTTPAdapter):
    """TLS 1.3 kaynaklı INVALID_SESSION_ID ve OpenSSL oturum çökmelerini önler."""
    def init_poolmanager(self, connections, maxsize, block=False, **pool_kwargs):
        ctx = ssl.create_default_context()
        if hasattr(ssl, 'OP_NO_TLSv1_3'):
            ctx.options |= ssl.OP_NO_TLSv1_3
        self.poolmanager = PoolManager(
            num_pools=connections,
            maxsize=maxsize,
            block=block,
            ssl_context=ctx,
            **pool_kwargs
        )

http_session = requests.Session()
_adapter = SafeSSLAdapter()
http_session.mount('https://', _adapter)
http_session.mount('http://', _adapter)

# ==========================================
# ÇEVİRİ VE DİL SÖZLÜĞÜ (TRANSLATIONS)
# ==========================================
TRANSLATIONS = {
    "TR": {
        "status_waiting": "Durum: Bekleniyor...",
        "btn_discord": "Discord'a Gönder",
        "btn_update_data": "Data Güncelle",
        "btn_logbook": "Logbook",
        "btn_settings": "Ayarlar / Giriş",
        "btn_pvp_report": "PvP Raporu",
        "lbl_logsync_active": "🟢 Squadron Log Senkronizasyonu: AKTİF (Canlı)",
        "btn_open_portal": "🌐 Squadron Log Portalını Aç",
        "btn_rescan_7d": "🔄 Geçmiş Logları Tara (7 Gün)",
        "lbl_sqd_api_key": "Squadron Log API Kodu:",
        "lbl_d1_api_url": "Cloudflare D1 API URL:",
        "lbl_portal_url": "Web Log Portalı URL (Opsiyonel):",
        "sync_waiting": "Son Senk: Bekleniyor...",
        "sync_last": "Son Senk: ",
        "err_read_pass": "Hata: Kullanıcı adı veya şifre boş bırakılamaz!",
        "err_read_pass_wrong": "Hata: Yetkiniz reddedildi!",
        "status_updated": "Durum: Veriler Güncellendi!",
        "status_db_empty": "Durum: Veritabanı boş.",
        "err_conn": "Hata: Bağlantı sorunu!",
        "msg_sent_discord": "Discord'a Gönderildi!",
        "radar_waiting": "Filo hedefleri bekleniyor...",
        "radar_drag": "(Paneli taşımak için farenin sol tuşuyla sürükleyin)",
        
        "set_kos_cmdr": "KOS Cmdr",
        "set_enemy_cmdr": "Düşman Cmdr",
        "set_enemy_squad": "Düşman Filo",
        "set_settings": "Ayarlar",
        "cmdr_name": "CMDR Adı:",
        "threat": "Tehdit:",
        "btn_add": "Ekle / Güncelle",
        "btn_bulk_add": "Toplu Ekle",
        "lbl_bulk_cmdr": "Her satıra bir CMDR yazın\n(Örn: 'yugen 5' veya sadece 'yugen'):",
        "lbl_bulk_sq": "Her satıra bir FİLO KODU yazın:",
        "lbl_default_threat": "Varsayılan Tehdit:",
        "btn_del_selected": "Seçili Olanı Sil",
        "squad_id": "Düşman Squadron ID:",
        "btn_del_squad": "Seçili Filoyu Sil",
        "discord_webhook": "Discord Radar Webhook URL",
        
        "lbl_username": "Kullanıcı Adı:",
        "lbl_password": "Şifre:",
        "btn_login": "Sisteme Giriş Yap",
        "btn_logout": "Çıkış Yap",
        "tab_users": "Kullanıcı Yönetimi",
        "tab_backup": "Yedekleme",
        "lbl_role": "Yetki (Rol):",
        "msg_auth_success": "Sisteme başarıyla giriş yapıldı! Rolünüz:",
        "msg_auth_fail": "Hata: Kullanıcı adı veya şifre yanlış!",
        "msg_first_master": "Tebrikler! Veritabanındaki ilk kişi olduğunuz için MASTER yetkisi aldınız.",
        
        "discord_mode": "Discord Gönderim Modu:",
        "mode_auto": "Otomatik",
        "mode_manual": "Manuel",
        "sound_alert": "Bilgisayarda Sesli Alarm Çal",
        "cooldown_text": "Uyarı bekleme süresi:",
        "cooldown_min": "dakika",
        "language": "Uygulama Dili / Language:",
        "btn_save_settings": "Lokal Ayarları Kaydet",
        "msg_saved_fetch": "Listeler sunucudan başarıyla çekildi!",
        "msg_saved_local": "Lokal ayarlar kaydedildi.",
        
        "lb_title": "Talon Order Suite - Logbook",
        "lb_date": "Tarih / Saat",
        "lb_interaction": "Etkileşim",
        "lb_target": "Hedef [Filo]",
        "lb_status": "Durum (DB)",
        "lb_threat": "Threat",
        "lb_system": "Sistem",
        "btn_lb_send": "Seçilen Kaydı Discord'a Gönder",
        
        "pvp_title": "Talon Order Suite - PvP Raporu",
        "lbl_url": "PvP Raporu Webhook URL:",
        "lbl_avt": "Avatar URL (Opsiyonel):",
        "lbl_exc": "Hariç Tutulan Filolar (Virgülle Ayır):",
        "btn_all": "Discord (Tümü)",
        "btn_day": "Discord (Son 12s)",
        "btn_last": "Discord (SON LEŞ)",
        "btn_web_all": "Web (Tümü)",
        "btn_web_day": "Web (Son 12s)",
        "status_ready": "Sistem Hazır.",
        "log_start": "Analiz başlatıldı...",
        "log_scan": "Taranıyor:",
        "log_none": "Kriterlere uygun veri bulunamadı.",
        "log_sent": "İşleniyor...",
        "msg_ok": "Başarılı",
        "msg_sent": "İşlem tamamlandı!",
        "d_title_day": "SON 12 SAAT RAPORU",
        "d_title_all": "GENEL PVP RAPORU",
        "d_title_last": "HEDEF YOK EDİLDİ",
        "d_desc": "CMDR {0} operasyon kayıtları.",
        "d_sum": "Özet",
        "d_kill": "Toplam Leş: {0}",
        "d_top_p": "En Çok Öldürülenler",
        "d_top_s": "En Çok Vurulan Filolar",
        "d_last": "Son Leşler",
        "d_list_full": "Tam Leş Listesi",
        "d_no_data": "-",
        "d_sq_kill": "üye",
        "btn_backup_logs": "Log Yedekle (Lokal)",
        "btn_restore_logs": "Log Yükle (Lokal)",
        "btn_backup_binds": "Binds Yedekle (Lokal)",
        "btn_restore_binds": "Binds Yükle (Lokal)",
        "btn_backup_binds_cloud": "Yedekle (Bulut)",
        "btn_restore_binds_cloud": "Yükle (Bulut)",
        "btn_del_binds_cloud": "Yedeği Sil",
        "lbl_cloud_checking": "Bulut Binds Yedeği Aranıyor...",
        "lbl_cloud_none": "Bulutta Binds yedeği bulunamadı.",
        "lbl_cloud_date": "Son Binds Yedeği: {0}",
        "msg_del_cloud_ask": "Buluttaki Binds yedeğinizi kalıcı olarak silmek istediğinize emin misiniz?",
        "msg_del_cloud_done": "Bulut yedeği başarıyla silindi!",
        "msg_backup_done": "Lokal yedek oluşturuldu:\n{0}",
        "msg_restore_done": "Lokal yükleme tamamlandı!",
        "msg_backup_cloud_done": "Bulut yedeklemesi başarıyla tamamlandı!",
        "msg_restore_cloud_done": "Buluttan geri yükleme başarıyla tamamlandı!",
        "err_folder_not_found": "Klasör bulunamadı:\n{0}",
        "update_found": "🚀 v{0} Güncellemesi Hazır! (Tıkla)",
        "update_success": "Başarıyla güncellendi! Lütfen EDMC'yi tamamen kapatıp yeniden açın.",
        "update_error": "Güncelleme başarısız:"
    },
    "EN": {
        "status_waiting": "Status: Waiting...",
        "btn_discord": "Send to Discord",
        "btn_update_data": "Update Data",
        "btn_logbook": "Logbook",
        "btn_settings": "Settings / Login",
        "btn_pvp_report": "PvP Report",
        "lbl_logsync_active": "🟢 Squadron Log Sync: ACTIVE (Live)",
        "btn_open_portal": "🌐 Open Squadron Log Portal",
        "btn_rescan_7d": "🔄 Rescan Past Logs (7 Days)",
        "lbl_sqd_api_key": "Squadron Log API Key:",
        "lbl_d1_api_url": "Cloudflare D1 API URL:",
        "lbl_portal_url": "Web Log Portal URL (Optional):",
        "sync_waiting": "Last Sync: Waiting...",
        "sync_last": "Last Sync: ",
        "err_read_pass": "Error: Username or password cannot be empty!",
        "err_read_pass_wrong": "Error: Authentication revoked!",
        "status_updated": "Status: Data Updated!",
        "status_db_empty": "Status: Database is empty.",
        "err_conn": "Error: Connection issue!",
        "msg_sent_discord": "Sent to Discord!",
        "radar_waiting": "Waiting for squad targets...",
        "radar_drag": "(Drag with left mouse button to move)",
        
        "set_kos_cmdr": "KOS Cmdr",
        "set_enemy_cmdr": "Enemy Cmdr",
        "set_enemy_squad": "Enemy Squad",
        "set_settings": "Settings",
        "cmdr_name": "CMDR Name:",
        "threat": "Threat:",
        "btn_add": "Add / Update",
        "btn_bulk_add": "Bulk Add",
        "lbl_bulk_cmdr": "Enter one CMDR per line\n(e.g., 'yugen 5' or just 'yugen'):",
        "lbl_bulk_sq": "Enter one Squad ID per line:",
        "lbl_default_threat": "Default Threat:",
        "btn_del_selected": "Delete Selected",
        "squad_id": "Enemy Squadron ID:",
        "btn_del_squad": "Delete Selected Squad",
        "discord_webhook": "Discord Radar Webhook URL",
        
        "lbl_username": "Username:",
        "lbl_password": "Password:",
        "btn_login": "Login to System",
        "btn_logout": "Logout",
        "tab_users": "User Management",
        "tab_backup": "Backup",
        "lbl_role": "Role:",
        "msg_auth_success": "Successfully logged in! Role:",
        "msg_auth_fail": "Error: Invalid username or password!",
        "msg_first_master": "Congratulations! You are the first user and have been granted MASTER role.",
        
        "discord_mode": "Discord Posting Mode:",
        "mode_auto": "Auto",
        "mode_manual": "Manual",
        "sound_alert": "Play Sound Alert on PC",
        "cooldown_text": "Alert Cooldown:",
        "cooldown_min": "minutes",
        "language": "Uygulama Dili / Language:",
        "btn_save_settings": "Save Local Settings",
        "msg_saved_fetch": "Lists successfully fetched from server!",
        "msg_saved_local": "Local settings saved.",
        
        "lb_title": "Talon Order Suite - Logbook",
        "lb_date": "Date / Time",
        "lb_interaction": "Interaction",
        "lb_target": "Target [Squad]",
        "lb_status": "Status (DB)",
        "lb_threat": "Threat",
        "lb_system": "System",
        "btn_lb_send": "Send Selected Entry to Discord",
        
        "pvp_title": "Talon Order Suite - PvP Report",
        "lbl_url": "PvP Report Webhook URL:",
        "lbl_avt": "Avatar URL (Optional):",
        "lbl_exc": "Excluded Squadrons (Comma separated):",
        "btn_all": "Discord (All)",
        "btn_day": "Discord (Last 12h)",
        "btn_last": "Discord (LAST KILL)",
        "btn_web_all": "Web (All)",
        "btn_web_day": "Web (Last 12h)",
        "status_ready": "System Ready.",
        "log_start": "Analysis started...",
        "log_scan": "Scanning:",
        "log_none": "No data found matching criteria.",
        "log_sent": "Processing...",
        "msg_ok": "Success",
        "msg_sent": "Operation completed!",
        "d_title_day": "LAST 12 HOURS REPORT",
        "d_title_all": "OVERALL PVP REPORT",
        "d_title_last": "TARGET DESTROYED",
        "d_desc": "CMDR {0} operational logs.",
        "d_sum": "Summary",
        "d_kill": "Total Kills: {0}",
        "d_top_p": "Top Victims",
        "d_top_s": "Top Hit Squadrons",
        "d_last": "Recent Kills",
        "d_list_full": "Full Kill List",
        "d_no_data": "-",
        "d_sq_kill": "members",
        "btn_backup_logs": "Backup Logs (Local)",
        "btn_restore_logs": "Restore Logs (Local)",
        "btn_backup_binds": "Backup Binds (Local)",
        "btn_restore_binds": "Restore Binds (Local)",
        "btn_backup_binds_cloud": "Backup (Cloud)",
        "btn_restore_binds_cloud": "Restore (Cloud)",
        "btn_del_binds_cloud": "Delete Backup",
        "lbl_cloud_checking": "Checking Cloud Binds Backup...",
        "lbl_cloud_none": "No Cloud Backup found.",
        "lbl_cloud_date": "Last Backup: {0}",
        "msg_del_cloud_ask": "Are you sure you want to permanently delete the cloud backup?",
        "msg_del_cloud_done": "Cloud backup deleted successfully!",
        "msg_backup_done": "Local backup created at:\n{0}",
        "msg_restore_done": "Local restore completed!",
        "msg_backup_cloud_done": "Cloud backup completed successfully!",
        "msg_restore_cloud_done": "Cloud restore completed successfully!",
        "err_folder_not_found": "Folder not found:\n{0}",
        "update_found": "🚀 Update Ready: v{0} (Click Here)",
        "update_success": "Successfully updated! Please completely close and restart EDMC.",
        "update_error": "Update failed:"
    }
}

kos_data = {
    "enemy_cmdrs": {},   
    "kos_cmdrs": {},     
    "enemy_squads": [],  
    "webhook_url": "",          
    "pvp_webhook_url": "",      
    "sound_enabled": True,
    "cooldown_minutes": 5,
    "post_mode": "Oto",
    "username": "",
    "password": "",
    "role": "",
    "pvp_avatar": "",
    "pvp_exclude": "",
    "language": "TR",
    "squadron_api_key": "",
    "d1_api_url": "",
    "log_portal_url": "",
    "last_log_sync_ts": ""
}

def t(key):
    lang = kos_data.get("language", "TR")
    return TRANSLATIONS.get(lang, TRANSLATIONS["TR"]).get(key, key)

# ==========================================
# GÜNCEL EDMC & GLOBAL DEĞİŞKENLER
# ==========================================
last_alert_times = {}
last_log_times = {}
interaction_log = []
last_detected_msg = ""

edmc_status_label = None
edmc_post_button = None
edmc_sync_label = None
edmc_app_frame = None
logsync_btn = None
portal_btn = None
b1, b2, b3, b4 = None, None, None, None

logbook_window = None
ui_window = None
pvp_tracker_window = None
logo_image = None
my_cmdr_name = ""
sq_target_cache = {}
power_target_cache = {}
ship_target_cache = {}

# ==========================================
# OTO-GÜNCELLEME SİSTEMİ (AUTO-UPDATE)
# ==========================================
def check_for_updates():
    if not GITHUB_USER or GITHUB_USER == "SeninKullaniciAdinBuraya": return
    
    while True:
        if edmc_app_frame and edmc_app_frame.winfo_exists():
            break
        time.sleep(1)
        
    url = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/main/load.py?t={int(time.time())}"
    
    try:
        headers = {"Connection": "close"}
        resp = http_session.get(url, headers=headers, timeout=5)
        
        if resp.status_code == 404:
            url = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/master/load.py?t={int(time.time())}"
            resp = http_session.get(url, headers=headers, timeout=5)
            
        if resp.status_code == 200:
            remote_code = resp.text
            match = re.search(r'VERSION\s*=\s*"([^"]+)"', remote_code)
            if match:
                remote_version = match.group(1)
                if remote_version != VERSION:
                    show_update_button(remote_version, remote_code)
    except Exception as e:
        logging.error(f"Talon Order Update Check Error: {e}")

def show_update_button(new_ver, code):
    def apply_update():
        try:
            with open(__file__, 'w', encoding='utf-8') as f:
                f.write(code)
            messagebox.showinfo("Talon Order Suite", t("update_success"))
        except Exception as e:
            logging.error(f"Talon Order Apply Update Error: {traceback.format_exc()}")
            messagebox.showerror("Error", f"{t('update_error')} {e}")
            
    if edmc_app_frame and edmc_app_frame.winfo_exists():
        edmc_app_frame.after(0, lambda: _create_update_btn(new_ver, apply_update))

def _create_update_btn(new_ver, cmd):
    if edmc_app_frame and edmc_app_frame.winfo_exists():
        btn = tk.Button(edmc_app_frame, text=t("update_found").format(new_ver), bg="#4CAF50", fg="white", font=("Arial", 9, "bold"), command=cmd, width=34)
        btn.pack(side=tk.TOP, pady=2)

# ==========================================
# YEDEKLEME (BACKUP/RESTORE) SİSTEMİ
# ==========================================
def local_backup(src_folder, name_prefix, parent_ui):
    if not os.path.exists(src_folder):
        messagebox.showerror("Hata", t("err_folder_not_found").format(src_folder), parent=parent_ui)
        return
    save_path = filedialog.asksaveasfilename(parent=parent_ui, defaultextension=".zip", initialfile=f"{name_prefix}_Backup_{datetime.now().strftime('%Y%m%d')}")
    if save_path:
        try:
            shutil.make_archive(save_path.replace('.zip', ''), 'zip', src_folder)
            messagebox.showinfo("OK", t("msg_backup_done").format(save_path), parent=parent_ui)
        except Exception as e:
            messagebox.showerror("Hata", str(e), parent=parent_ui)

def local_restore(dest_folder, parent_ui):
    zip_path = filedialog.askopenfilename(parent=parent_ui, filetypes=[("ZIP Files", "*.zip")])
    if zip_path:
        try:
            if not os.path.exists(dest_folder): os.makedirs(dest_folder)
            with zipfile.ZipFile(zip_path, 'r') as zip_ref: zip_ref.extractall(dest_folder)
            messagebox.showinfo("OK", t("msg_restore_done"), parent=parent_ui)
        except Exception as e:
            messagebox.showerror("Hata", str(e), parent=parent_ui)

def perform_cloud_backup(src_folder, btype, parent_ui, label_to_update=None):
    if not os.path.exists(src_folder):
        messagebox.showerror("Hata", t("err_folder_not_found").format(src_folder), parent=parent_ui)
        return
        
    def _worker():
        try:
            temp_dir = tempfile.gettempdir()
            zip_path = os.path.join(temp_dir, f"Talon_{btype}_backup.zip")
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for root, dirs, files in os.walk(src_folder):
                    for file in files:
                        if file.endswith(".binds"):
                            fpath = os.path.join(root, file)
                            arcname = os.path.relpath(fpath, src_folder)
                            zf.write(fpath, arcname)
            if not os.path.exists(zip_path) or os.path.getsize(zip_path) == 0:
                if parent_ui and parent_ui.winfo_exists():
                    parent_ui.after(0, lambda: messagebox.showwarning("Uyarı", "Yedeklenecek dosya bulunamadı.", parent=parent_ui))
                return
            with open(zip_path, "rb") as f:
                b64_data = base64.b64encode(f.read()).decode('utf-8')
            usr = kos_data.get("username", "")
            backup_date = time.strftime("%d.%m.%Y %H:%M:%S")
            payload = {"data": b64_data, "date": backup_date}
            resp = http_session.put(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{usr}/backups/{btype}.json", json=payload, headers={"Connection":"close"}, timeout=60)
            if resp.status_code == 200:
                if parent_ui and parent_ui.winfo_exists():
                    parent_ui.after(0, lambda: messagebox.showinfo("OK", t("msg_backup_cloud_done"), parent=parent_ui))
                if label_to_update and label_to_update.winfo_exists():
                    label_to_update.after(0, lambda: label_to_update.config(text=t("lbl_cloud_date").format(backup_date), fg="green"))
            else:
                if parent_ui and parent_ui.winfo_exists():
                    parent_ui.after(0, lambda: messagebox.showerror("Hata", f"Sunucu hatası: {resp.status_code}", parent=parent_ui))
        except Exception as e:
            if parent_ui and parent_ui.winfo_exists():
                parent_ui.after(0, lambda: messagebox.showerror("Hata", str(e), parent=parent_ui))
    threading.Thread(target=_worker, daemon=True).start()
    messagebox.showinfo("Bilgi", "Yedekleme arka planda başlatıldı. Saniyeler içinde tamamlanacaktır.", parent=parent_ui)

def perform_cloud_restore(dest_folder, btype, parent_ui):
    def _worker():
        try:
            usr = kos_data.get("username", "")
            resp = http_session.get(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{usr}/backups/{btype}.json", headers={"Connection":"close"}, timeout=60)
            if resp.status_code == 200 and resp.json():
                resp_data = resp.json()
                if isinstance(resp_data, dict) and "data" in resp_data:
                    b64_data = resp_data["data"]
                else:
                    b64_data = resp_data
                    
                zip_data = base64.b64decode(b64_data)
                temp_dir = tempfile.gettempdir()
                zip_path = os.path.join(temp_dir, f"Talon_{btype}_restore.zip")
                with open(zip_path, "wb") as f:
                    f.write(zip_data)
                if not os.path.exists(dest_folder): os.makedirs(dest_folder)
                with zipfile.ZipFile(zip_path, 'r') as zf:
                    zf.extractall(dest_folder)
                if parent_ui and parent_ui.winfo_exists():
                    parent_ui.after(0, lambda: messagebox.showinfo("OK", t("msg_restore_cloud_done"), parent=parent_ui))
            else:
                if parent_ui and parent_ui.winfo_exists():
                    parent_ui.after(0, lambda: messagebox.showerror("Hata", "Bulutta yedek bulunamadı veya sunucu hatası.", parent=parent_ui))
        except Exception as e:
            if parent_ui and parent_ui.winfo_exists():
                parent_ui.after(0, lambda: messagebox.showerror("Hata", str(e), parent=parent_ui))
    threading.Thread(target=_worker, daemon=True).start()
    messagebox.showinfo("Bilgi", "Buluttan geri yükleme arka planda başlatıldı. Lütfen bekleyin...", parent=parent_ui)

def delete_cloud_backup(btype, parent_ui, label_to_update):
    if messagebox.askyesno("Onay", t("msg_del_cloud_ask"), parent=parent_ui):
        def _worker():
            try:
                usr = kos_data.get("username", "")
                resp = http_session.delete(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{usr}/backups/{btype}.json", headers={"Connection":"close"}, timeout=10)
                if resp.status_code == 200:
                    if parent_ui and parent_ui.winfo_exists():
                        parent_ui.after(0, lambda: messagebox.showinfo("OK", t("msg_del_cloud_done"), parent=parent_ui))
                    if label_to_update and label_to_update.winfo_exists():
                        label_to_update.after(0, lambda: label_to_update.config(text=t("lbl_cloud_none"), fg="orange"))
                else:
                    if parent_ui and parent_ui.winfo_exists():
                        parent_ui.after(0, lambda: messagebox.showerror("Hata", f"Sunucu hatası: {resp.status_code}", parent=parent_ui))
            except Exception as e:
                if parent_ui and parent_ui.winfo_exists():
                    parent_ui.after(0, lambda: messagebox.showerror("Hata", str(e), parent=parent_ui))
        threading.Thread(target=_worker, daemon=True).start()

# ==========================================
# EDMC & FIREBASE FONKSİYONLARI
# ==========================================
def plugin_start3(plugin_dir):
    global DB_FILE, kos_data, PLUGIN_DIR
    PLUGIN_DIR = plugin_dir
    DB_FILE = os.path.join(plugin_dir, "kos_database.json")
    
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
            kos_data.update(loaded_data)
            
            if "firebase_url" in kos_data: del kos_data["firebase_url"]
            if "firebase_secret" in kos_data: del kos_data["firebase_secret"]
            if "read_password" in kos_data: del kos_data["read_password"]
            if "admin_password" in kos_data: del kos_data["admin_password"]
    else:
        save_db_local()
        
    threading.Thread(target=sync_from_firebase_loop, daemon=True).start()
    threading.Thread(target=backfill_offline_journals, daemon=True).start()
    threading.Thread(target=check_for_updates, daemon=True).start()
    
    return PLUGIN_NAME

def plugin_stop():
    pass

def save_db_local():
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(kos_data, f, indent=4)

def update_status_label(text, color):
    if edmc_status_label and edmc_status_label.winfo_exists():
        edmc_status_label.after(0, lambda: edmc_status_label.config(text=text, fg=color))

def update_sync_label():
    if edmc_sync_label and edmc_sync_label.winfo_exists():
        current_time_str = time.strftime("%d.%m.%Y %H:%M:%S")
        edmc_sync_label.after(0, lambda: edmc_sync_label.config(text=f"{t('sync_last')}{current_time_str}"))

def refresh_main_ui_texts():
    if edmc_status_label and edmc_status_label.winfo_exists(): edmc_status_label.config(text=t("status_waiting"))
    if edmc_post_button and edmc_post_button.winfo_exists(): edmc_post_button.config(text=t("btn_discord"))
    if edmc_sync_label and edmc_sync_label.winfo_exists(): edmc_sync_label.config(text=t("sync_waiting"))
    if b1 and b1.winfo_exists(): b1.config(text=t("btn_update_data"))
    if b2 and b2.winfo_exists(): b2.config(text=t("btn_logbook"))
    if b3 and b3.winfo_exists(): b3.config(text=t("btn_settings"))
    if b4 and b4.winfo_exists(): b4.config(text=t("btn_pvp_report"))
    if logsync_btn and logsync_btn.winfo_exists():
        logsync_btn.config(text=t("lbl_logsync_active"))
    if portal_btn and portal_btn.winfo_exists():
        portal_btn.config(text=t("btn_open_portal"))
        if kos_data.get("role") in ["master", "admin"]:
            if not portal_btn.winfo_ismapped():
                portal_btn.pack()
        else:
            portal_btn.pack_forget()

def check_auth():
    usr = kos_data.get("username", "")
    pwd = kos_data.get("password", "")
    if not usr or not pwd: return False
    
    try:
        resp = http_session.get(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{usr}.json", headers={"Connection": "close"}, timeout=5)
        if resp.status_code == 200 and resp.json():
            if resp.json().get("password") == pwd:
                kos_data["role"] = resp.json().get("role", "user")
                return True
    except: pass
    return False

def sync_from_firebase_loop():
    while True:
        if kos_data.get("role"):
            if not check_auth():
                kos_data["role"] = ""
                kos_data["enemy_cmdrs"] = {}
                kos_data["kos_cmdrs"] = {}
                kos_data["enemy_squads"] = []
                save_db_local()
                update_status_label("Yetki iptal edildi!", "red")
            else:
                try:
                    headers = {"Connection": "close"}
                    response = http_session.get(f"{FIREBASE_URL}/{FIREBASE_VAULT}/data.json", headers=headers, timeout=10)
                    if response.status_code == 200 and response.json() is not None:
                        cloud_data = response.json()
                        kos_data["enemy_cmdrs"] = cloud_data.get("enemy_cmdrs", {})
                        kos_data["kos_cmdrs"] = cloud_data.get("kos_cmdrs", {})
                        kos_data["enemy_squads"] = cloud_data.get("enemy_squads", [])
                        kos_data["webhook_url"] = cloud_data.get("webhook_url", kos_data.get("webhook_url", ""))
                        if cloud_data.get("squadron_api_key"):
                            kos_data["squadron_api_key"] = cloud_data.get("squadron_api_key")
                        if cloud_data.get("d1_api_url"):
                            kos_data["d1_api_url"] = cloud_data.get("d1_api_url")
                        if cloud_data.get("log_portal_url"):
                            kos_data["log_portal_url"] = cloud_data.get("log_portal_url")
                        save_db_local()
                        update_sync_label()
                except: pass
        time.sleep(600)

def manual_sync_action():
    if not kos_data.get("role"):
        update_status_label(t("err_read_pass"), "red")
        return
    if not check_auth():
        kos_data["role"] = ""
        kos_data["enemy_cmdrs"] = {}
        kos_data["kos_cmdrs"] = {}
        kos_data["enemy_squads"] = []
        save_db_local()
        update_status_label(t("err_read_pass_wrong"), "red")
        return
    try:
        headers = {"Connection": "close"}
        response = http_session.get(f"{FIREBASE_URL}/{FIREBASE_VAULT}/data.json", headers=headers, timeout=10)
        if response.status_code == 200 and response.json() is not None:
            cloud_data = response.json()
            kos_data["enemy_cmdrs"] = cloud_data.get("enemy_cmdrs", {})
            kos_data["kos_cmdrs"] = cloud_data.get("kos_cmdrs", {})
            kos_data["enemy_squads"] = cloud_data.get("enemy_squads", [])
            kos_data["webhook_url"] = cloud_data.get("webhook_url", kos_data.get("webhook_url", ""))
            if cloud_data.get("squadron_api_key"):
                kos_data["squadron_api_key"] = cloud_data.get("squadron_api_key")
            if cloud_data.get("d1_api_url"):
                kos_data["d1_api_url"] = cloud_data.get("d1_api_url")
            if cloud_data.get("log_portal_url"):
                kos_data["log_portal_url"] = cloud_data.get("log_portal_url")
            
            save_db_local()
            update_status_label(t("status_updated"), "green")
            update_sync_label()
        else:
            update_status_label(t("status_db_empty"), "orange")
    except Exception as e:
        logging.error(f"Manual Sync Error: {e}")
        update_status_label(t("err_conn"), "red")

def push_to_firebase_action():
    if kos_data.get("role") not in ["master", "admin"]: 
        return False, "Yetkiniz Yok!"
        
    data_to_push = {
        "enemy_cmdrs": kos_data["enemy_cmdrs"],
        "kos_cmdrs": kos_data["kos_cmdrs"],
        "enemy_squads": kos_data["enemy_squads"],
        "webhook_url": kos_data["webhook_url"],
        "squadron_api_key": kos_data.get("squadron_api_key", ""),
        "d1_api_url": kos_data.get("d1_api_url", ""),
        "log_portal_url": kos_data.get("log_portal_url", "")
    }
    
    try:
        headers = {"Connection": "close"}
        response = http_session.put(f"{FIREBASE_URL}/{FIREBASE_VAULT}/data.json", json=data_to_push, headers=headers, timeout=10)
        if response.status_code != 200:
            return False, f"Error: {response.status_code}"
            
        update_sync_label()
        return True, "OK"
    except Exception as e:
        return False, f"{t('err_conn')} {e}"

def send_webhook_thread(payload):
    webhook = kos_data.get("webhook_url", "")
    if not webhook: return
    
    def _send():
        try: 
            headers = {"Connection": "close"}
            http_session.post(webhook, json=payload, headers=headers, timeout=10)
        except Exception as e: logging.error(f"Webhook Error: {e}")
        
    threading.Thread(target=_send).start()

def manual_post_action():
    global last_detected_msg
    if last_detected_msg:
        send_webhook_thread(last_detected_msg)
        update_status_label(t("msg_sent_discord"), "green")
        if edmc_post_button and edmc_post_button.winfo_exists():
            edmc_post_button.config(state=tk.DISABLED)
        last_detected_msg = ""

# ==========================================
# SQUADRON LOG GÖNDERİMİ (CANLI RADAR YERİNE)
# ==========================================
_backfill_lock = threading.Lock()
_backfill_done_session = False


def _make_log_id(payload):
    """Aynı olayın tekrar yazılmasını önleyen deterministik ID üretir."""
    raw_key = f"{payload.get('cmdr','')}|{payload.get('timestamp','')}|{payload.get('event','')}|{payload.get('target','')}|{payload.get('system','')}"
    digest = hashlib.sha1(raw_key.encode("utf-8", errors="ignore")).hexdigest()[:16]
    return f"evt_{digest}"


def _send_logs_batch_d1(payload_list):
    """Tekli veya 50'lik paket halindeki logları Cloudflare Worker + D1 API'ye gönderir (0 Firebase trafiği)."""
    if not kos_data.get("role") or not payload_list:
        return False
    d1_url = kos_data.get("d1_api_url", "").strip().rstrip("/")
    api_key = kos_data.get("squadron_api_key", "").strip()
    if not d1_url or not api_key:
        return False

    usr = kos_data.get("username", "")
    prepared = []
    max_ts = kos_data.get("last_log_sync_ts", "")
    for item in payload_list:
        p = dict(item)
        p["id"] = _make_log_id(p)
        p["uploadedBy"] = usr
        prepared.append(p)
        ts = p.get("timestamp", "")
        if ts and ts > max_ts:
            max_ts = ts

    url = f"{d1_url}/api/logs"
    headers = {
        "Content-Type": "application/json",
        "X-Squadron-API-Key": api_key,
        "Connection": "close"
    }
    try:
        resp = http_session.post(url, json={"logs": prepared}, headers=headers, timeout=15)
        if resp.status_code == 200:
            if max_ts:
                kos_data["last_log_sync_ts"] = max_ts
            return True
        else:
            logging.warning(f"Cloudflare D1 Log Push HTTP {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        logging.error(f"Cloudflare D1 Log Push Error: {e}")
    return False


def push_squadron_log(payload):
    """Pilot uçuş ve operasyon loglarını canlı olarak Cloudflare D1'e gönderir."""
    if not kos_data.get("role"):
        return

    def _worker():
        if _send_logs_batch_d1([payload]):
            try:
                save_db_local()
            except Exception:
                pass

    threading.Thread(target=_worker, daemon=True).start()


def get_active_journal_dir():
    """EDMC'nin kendi Journal klasörünü, yoksa Windows Saved Games / Kaydedilen Oyunlar klasörünü bulur."""
    candidates = []
    if edmc_config is not None:
        try:
            jdir = edmc_config.get_str("journaldir") or edmc_config.default_journal_dir
            if jdir:
                candidates.append(jdir)
        except Exception:
            pass
    home = os.path.expanduser("~")
    candidates.extend([
        LOG_PATH,
        os.path.join(home, "Saved Games", "Frontier Developments", "Elite Dangerous"),
        os.path.join(home, "Kaydedilen Oyunlar", "Frontier Developments", "Elite Dangerous"),
        os.path.join(home, "OneDrive", "Saved Games", "Frontier Developments", "Elite Dangerous")
    ])
    for p in candidates:
        if p and os.path.exists(p):
            return p
    return LOG_PATH


def backfill_offline_journals(force_days=None, show_popup=False, parent_ui=None):
    """EDMC kapalıyken oluşan son günlerin Journal*.log dosyalarını 50'şerli paketler halinde Cloudflare D1'e tamamlar."""
    global _backfill_done_session
    initial_last_ts = kos_data.get("last_log_sync_ts", "").strip()
    if force_days is None:
        time.sleep(6)
    if not _backfill_lock.acquire(blocking=False):
        if show_popup and parent_ui:
            parent_ui.after(0, lambda: messagebox.showinfo("Bilgi", "Geçmiş log taraması zaten devam ediyor.", parent=parent_ui))
        return
    try:
        if force_days is None and _backfill_done_session:
            return
        if not kos_data.get("role"):
            if show_popup and parent_ui:
                parent_ui.after(0, lambda: messagebox.showwarning("Uyarı", "Önce sisteme giriş yapmalısınız.", parent=parent_ui))
            return
        if not kos_data.get("d1_api_url", "").strip() or not kos_data.get("squadron_api_key", "").strip():
            msg = "D1 API URL veya Squadron API Kodu boş! Ayarlar'dan kaydedin veya Data Güncelle yapın."
            update_status_label(msg, "orange")
            if show_popup and parent_ui:
                parent_ui.after(0, lambda: messagebox.showwarning("Eksik Ayar", msg, parent=parent_ui))
            return

        jdir = get_active_journal_dir()
        if not os.path.exists(jdir):
            msg = f"Journal klasörü bulunamadı: {jdir}"
            update_status_label(msg, "red")
            if show_popup and parent_ui:
                parent_ui.after(0, lambda: messagebox.showerror("Hata", msg, parent=parent_ui))
            return

        now_utc = datetime.utcnow()
        days_back = int(force_days) if force_days is not None else 7
        max_lookback = now_utc - timedelta(days=days_back)

        if force_days is not None or not initial_last_ts:
            cutoff_dt = max_lookback
        else:
            try:
                cutoff_dt = datetime.strptime(initial_last_ts, "%Y-%m-%dT%H:%M:%SZ")
                if cutoff_dt < now_utc - timedelta(days=14):
                    cutoff_dt = now_utc - timedelta(days=14)
            except Exception:
                cutoff_dt = max_lookback

        delta_sec = max(3600, (now_utc - cutoff_dt).total_seconds() + 7200)
        cutoff_epoch = time.time() - delta_sec

        journal_files = [
            f for f in os.listdir(jdir)
            if f.startswith("Journal") and f.endswith(".log")
            and os.path.getmtime(os.path.join(jdir, f)) >= cutoff_epoch
        ]
        journal_files.sort(key=lambda x: os.path.getmtime(os.path.join(jdir, x)))

        update_status_label(f"Geçmiş taranıyor ({len(journal_files)} dosya)...", "#1565C0")

        cur_cmdr = my_cmdr_name or ""
        cur_system = "Deep Space"
        cur_station = "-"
        cur_ship = "-"
        batch_queue = []
        total_sent = 0
        total_failed = 0

        for jf in journal_files:
            fpath = os.path.join(jdir, jf)
            is_beta_file = False
            try:
                with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        try:
                            entry = json.loads(line)
                        except Exception:
                            continue

                        ev = entry.get("event", "")
                        if ev == "Fileheader":
                            if "beta" in str(entry.get("gameversion", "")).lower():
                                is_beta_file = True
                                break
                            continue
                        if is_beta_file:
                            break

                        if ev in ("Commander", "LoadGame"):
                            c_name = entry.get("Commander") or entry.get("Name")
                            if c_name:
                                cur_cmdr = c_name
                            if entry.get("Ship_Localised") or entry.get("Ship"):
                                cur_ship = entry.get("Ship_Localised") or entry.get("Ship")
                        elif ev == "Loadout":
                            if entry.get("Ship"):
                                cur_ship = entry["Ship"]
                        elif ev == "Location":
                            cur_system = entry.get("StarSystem") or cur_system
                            cur_station = entry.get("StationName") or "-"
                        elif ev == "FSDJump":
                            cur_system = entry.get("StarSystem") or cur_system
                            cur_station = "-"
                        elif ev == "Docked":
                            cur_station = entry.get("StationName") or cur_station
                        elif ev == "Undocked":
                            cur_station = "-"

                        if ev == "ShipTargeted":
                            process_squadron_flight_log(cur_cmdr or "Unknown", cur_system, cur_station, entry, {"ShipType": cur_ship}, collect_list=batch_queue)
                            continue

                        ts_str = entry.get("timestamp", "")
                        if not ts_str or not cur_cmdr:
                            continue
                        try:
                            ev_dt = datetime.strptime(ts_str, "%Y-%m-%dT%H:%M:%SZ")
                        except Exception:
                            continue
                        if ev_dt <= cutoff_dt:
                            continue

                        process_squadron_flight_log(cur_cmdr, cur_system, cur_station, entry, {"ShipType": cur_ship}, collect_list=batch_queue)
                        if len(batch_queue) >= 50:
                            if _send_logs_batch_d1(batch_queue):
                                total_sent += len(batch_queue)
                            else:
                                total_failed += len(batch_queue)
                            batch_queue = []
                            time.sleep(0.12)
            except Exception as e:
                logging.error(f"Backfill file error ({jf}): {e}")

        if batch_queue:
            if _send_logs_batch_d1(batch_queue):
                total_sent += len(batch_queue)
            else:
                total_failed += len(batch_queue)

        if total_sent > 0:
            save_db_local()

        _backfill_done_session = True
        summary = f"Geçmiş tarandı: {len(journal_files)} dosya, {total_sent} kayıt aktarıldı"
        if total_failed > 0:
            summary += f" ({total_failed} hata)"
        update_status_label(summary, "green" if total_failed == 0 else "orange")
        if show_popup and parent_ui and parent_ui.winfo_exists():
            parent_ui.after(0, lambda: messagebox.showinfo("Geçmiş Log Taraması", f"{summary}\nKlasör: {jdir}", parent=parent_ui))
    except Exception as e:
        logging.error(f"Backfill error: {e}")
        update_status_label(f"Tarama hatası: {e}", "red")
    finally:
        _backfill_lock.release()


def process_squadron_flight_log(cmdr, system, station, entry, state, collect_list=None):
    """FSDJump, Docked, Location, PVPKill, Died, Powerplay, Bounty, Mission ve MarketSell loglarını işler."""
    event = entry.get("event", "")
    ts = entry.get("timestamp") or datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    cmdr_ship = (state.get("ShipType") if isinstance(state, dict) else None) or "-"
    cur_system = entry.get("StarSystem") or system or "Deep Space"
    cur_station = entry.get("StationName") or station or "-"

    # ShipTargeted önbellekleme (PVPKill zenginleştirmesi için)
    if event == "ShipTargeted" and entry.get("TargetLocked"):
        p_name = entry.get("PilotName_Localised", "")
        if p_name.startswith("CMDR "):
            p_name = p_name[5:]
        if not p_name:
            raw = entry.get("PilotName", "")
            if raw.startswith("$cmdr_decorate:#name="):
                p_name = raw.replace("$cmdr_decorate:#name=", "").replace(";", "")
            elif raw.startswith("$cmdr_"):
                p_name = raw.replace("$cmdr_", "").replace(";", "")
        if p_name:
            key = p_name.strip().lower()
            if entry.get("SquadronID"):
                sq_target_cache[key] = entry["SquadronID"]
            if entry.get("Power"):
                power_target_cache[key] = entry["Power"]
            ship = entry.get("Ship_Localised") or entry.get("Ship")
            if ship:
                ship_target_cache[key] = ship
        return

    payload = None

    if event == "FSDJump":
        dist = entry.get("JumpDist", 0)
        sys_fac = entry.get("SystemFaction", {})
        fac_name = sys_fac.get("Name", "-") if isinstance(sys_fac, dict) else "-"
        payload = {
            "timestamp": ts,
            "event": "FSDJump",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"Sisteme Atlama ({dist:.1f} LY)" if isinstance(dist, (int, float)) else "Sisteme Atlama",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": entry.get("ControllingPower") or "-",
            "system": cur_system,
            "station": "-",
            "details": f"Sistem Fraksiyonu: {fac_name}"
        }
    elif event == "Docked":
        st_type = entry.get("StationType", "-")
        st_fac = entry.get("StationFaction", {})
        fac_name = st_fac.get("Name", "-") if isinstance(st_fac, dict) else "-"
        payload = {
            "timestamp": ts,
            "event": "Docked",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": "İstasyon İnişi",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "details": f"İstasyon Tipi: {st_type} | Fraksiyon: {fac_name}"
        }
    elif event == "Location":
        payload = {
            "timestamp": ts,
            "event": "FSDJump",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": "Oyun Başlangıç Konumu",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": entry.get("ControllingPower") or "-",
            "system": cur_system,
            "station": cur_station,
            "details": "Oturum başlangıç sistemi / istasyonu."
        }
    elif event == "PVPKill":
        victim = entry.get("Victim", "?")
        v_key = victim.strip().lower()
        payload = {
            "timestamp": ts,
            "event": "PVPKill",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": victim,
            "rank": RANKS.get(entry.get("CombatRank", 0), str(entry.get("CombatRank", ""))),
            "ship": ship_target_cache.get(v_key, "?"),
            "targetSquadron": sq_target_cache.get(v_key, "-"),
            "power": power_target_cache.get(v_key, "-"),
            "system": cur_system,
            "station": cur_station,
            "details": "Talon Order Suite otomatik PVPKill kaydı."
        }
    elif event == "Died":
        killer = entry.get("KillerName") or "NPC / Çevre"
        payload = {
            "timestamp": ts,
            "event": "Died",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": killer,
            "rank": entry.get("KillerRank", ""),
            "ship": entry.get("KillerShip", "-"),
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "details": "Pilot gemisi imha oldu."
        }
    elif event == "PowerplayMerits":
        merits = entry.get("MeritsGained", 0)
        payload = {
            "timestamp": ts,
            "event": "Powerplay",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"+{merits} Merits",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": entry.get("Power", "-"),
            "system": cur_system,
            "station": cur_station,
            "details": f"Toplam Merit: {entry.get('TotalMerits', '-')}"
        }
    elif event == "RedeemVoucher" and entry.get("Type") in ("bounty", "CombatBond"):
        amount = int(entry.get("Amount", 0) or 0)
        v_type = entry.get("Type", "bounty")
        is_cb = (v_type == "CombatBond")
        fac = entry.get("Faction") or "-"
        if fac == "-" and isinstance(entry.get("Factions"), list) and entry["Factions"]:
            fac = entry["Factions"][0].get("Faction", "-")
        payload = {
            "timestamp": ts,
            "event": "CombatBond" if is_cb else "Bounty",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"{amount:,} CR",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "faction": fac,
            "credits": amount,
            "infDelta": 0,
            "bgsCategory": "combat_bond" if is_cb else "bounty",
            "details": f"{'Combat Bond' if is_cb else 'Bounty'} bozdurma ({cur_station})."
        }
    elif event == "MissionCompleted":
        fac = entry.get("Faction", "-")
        m_name = entry.get("LocalisedName") or entry.get("Name", "Görev")
        effects = entry.get("FactionEffects") or []

        # DÜZELTME: FactionEffects içinde birden fazla fraksiyon (gönderen + alan) bulunabilir.
        # Tümünü toplamak +3 görevi +6 yapıyordu. Sadece görevin kendi fraksiyonunun tek etkisini alıyoruz.
        inf_val = 0
        matched_ef = None
        for ef in effects:
            if isinstance(ef, dict) and fac != "-" and ef.get("Faction", "").lower() == fac.lower():
                matched_ef = ef
                break
        if matched_ef is None:
            for ef in effects:
                if isinstance(ef, dict) and ef.get("Influence"):
                    matched_ef = ef
                    if fac == "-" and ef.get("Faction"):
                        fac = ef.get("Faction")
                    break

        if matched_ef and isinstance(matched_ef.get("Influence"), list):
            for inf_item in matched_ef["Influence"]:
                if isinstance(inf_item, dict):
                    inf_str = str(inf_item.get("Influence", ""))
                    trend = str(inf_item.get("Trend", "UpGood"))
                    cnt = inf_str.count("+")
                    if cnt > 0:
                        inf_val = -cnt if trend.startswith("Down") else cnt
                        break  # Aynı fraksiyonda çift sayımı önle

        if inf_val == 0:
            raw_inf = str(entry.get("Influence", ""))
            inf_val = raw_inf.count("+") if "+" in raw_inf else 2

        sign = "+" if inf_val > 0 else ""
        payload = {
            "timestamp": ts,
            "event": "MissionCompleted",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"INF {sign}{inf_val} • {m_name}",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "faction": fac,
            "credits": int(entry.get("Reward", 0) or 0),
            "infDelta": inf_val,
            "bgsCategory": "mission_inf",
            "details": f"Fraksiyon: {fac} | INF {sign}{inf_val}"
        }
    elif event == "MissionFailed":
        m_name = entry.get("LocalisedName") or entry.get("Name", "Başarısız Görev")
        payload = {
            "timestamp": ts,
            "event": "MissionFailed",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"INF -2 • {m_name}",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "faction": entry.get("Faction", "-"),
            "credits": 0,
            "infDelta": -2,
            "bgsCategory": "mission_fail",
            "details": "Başarısız görev (negatif BGS etkisi)."
        }
    elif event == "MarketSell":
        count = int(entry.get("Count", 0) or 0)
        item = entry.get("Type_Localised") or entry.get("Type", "Emtia")
        total_sale = int(entry.get("TotalSale", 0) or 0)
        is_bm = bool(entry.get("BlackMarket", False))
        payload = {
            "timestamp": ts,
            "event": "BlackMarket" if is_bm else "MarketSell",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"{count}t {item} ({total_sale:,} CR)",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "faction": "-",
            "credits": total_sale,
            "infDelta": -1 if is_bm else 0,
            "bgsCategory": "black_market" if is_bm else "trade",
            "details": f"{'Karaborsa (Negatif INF)' if is_bm else 'Market satışı'} ({cur_station})."
        }
    elif event in ("SellExplorationData", "MultiSellExplorationData", "SellOrganicData"):
        earnings = int(entry.get("TotalEarnings") or entry.get("TotalValue") or 0)
        payload = {
            "timestamp": ts,
            "event": "Exploration",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"{earnings:,} CR (Cartographics)",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "faction": "-",
            "credits": earnings,
            "infDelta": 0,
            "bgsCategory": "cartographics",
            "details": f"Keşif / Biyoloji verisi satışı ({cur_station})."
        }
    elif event == "SearchAndRescue":
        cnt = int(entry.get("Count", 1) or 1)
        item_name = entry.get("Name_Localised") or entry.get("Name", "Salvage")
        payload = {
            "timestamp": ts,
            "event": "SearchAndRescue",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"{cnt}x {item_name}",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "faction": "-",
            "credits": int(entry.get("Reward", 0) or 0),
            "infDelta": 1,
            "bgsCategory": "search_rescue",
            "details": f"Search & Rescue teslimi ({cur_station})."
        }
    elif event == "CommitCrime" and "murder" in str(entry.get("CrimeType", "")).lower():
        fac = entry.get("Faction", "-")
        payload = {
            "timestamp": ts,
            "event": "Crime",
            "cmdr": cmdr,
            "cmdrShip": cmdr_ship,
            "target": f"Murder ({entry.get('Victim', 'NPC')})",
            "rank": "",
            "ship": cmdr_ship,
            "targetSquadron": "-",
            "power": "-",
            "system": cur_system,
            "station": cur_station,
            "faction": fac,
            "credits": int(entry.get("Bounty", 0) or 0),
            "infDelta": -2,
            "bgsCategory": "murder",
            "details": f"Suç / Murder (Fraksiyon: {fac} — Negatif INF)."
        }

    if payload:
        if collect_list is not None:
            collect_list.append(payload)
            return True
        push_squadron_log(payload)
        return True
    return False


def trigger_alert(name, status_str, max_threat, system, interaction_type):
    global last_detected_msg
    if kos_data.get("sound_enabled", True): winsound.Beep(1000, 400); winsound.Beep(1500, 400)
    
    embed_color = 16711680 
    if "KOS" in status_str: embed_color = 0 
    elif "Temiz" in status_str or "Clean" in status_str: embed_color = 65280 
        
    embed_payload = {
        "title": "🚨 TALON ORDER ALERT 🚨",
        "color": embed_color,
        "fields": [
            {"name": "🎯 Target", "value": f"**{name}**", "inline": True},
            {"name": "📍 System", "value": system, "inline": True},
            {"name": "⚔️ Interaction", "value": interaction_type, "inline": True},
            {"name": "📋 Status", "value": status_str, "inline": True}
        ],
        "footer": {"text": "Talon Order Enemy Tracker"}
    }
    
    if max_threat > 0: embed_payload["fields"].append({"name": "💀 Threat Lvl", "value": str(max_threat), "inline": True})
        
    last_detected_msg = {"embeds": [embed_payload]}
    hud_threat_info = f"[Lvl {max_threat}]" if max_threat > 0 else ""
    short_status = status_str.replace(" CMDR", "").replace(" Filosu", "").replace(" Squad", "")
    hud_text = f"{name} | {short_status} {hud_threat_info}"
    
    if kos_data.get("post_mode", "Oto") == "Manuel":
        update_status_label(f"Target: {hud_text}", "orange")
        if edmc_post_button and edmc_post_button.winfo_exists(): 
            edmc_post_button.after(0, lambda: edmc_post_button.config(state=tk.NORMAL))
    else:
        update_status_label(f"Auto Post: {hud_text}", "green")
        send_webhook_thread(last_detected_msg)

def journal_entry(cmdr, is_beta, system, station, entry, state):
    global my_cmdr_name
    my_cmdr_name = cmdr
    event = entry.get("event")
    
    if not is_beta and cmdr:
        try:
            process_squadron_flight_log(cmdr, system, station, entry, state)
        except Exception as e:
            logging.error(f"Flight Log Error: {e}")
            
    pilot_raw = ""
    squad_raw = ""
    interaction_type = ""
    
    if event == "ShipTargeted" and entry.get("TargetLocked"):
        pilot_raw = entry.get("PilotName", "")
        squad_raw = entry.get("SquadronID", "")
        interaction_type = "Targeting"
    elif event == "Interdicted" and entry.get("IsPlayer"):
        pilot_raw = entry.get("Interdictor", "")
        interaction_type = "Interdicted You"
    elif event == "Interdiction" and entry.get("IsPlayer"):
        pilot_raw = entry.get("Interdicted", "")
        interaction_type = "You Interdicted"

    if not pilot_raw or pilot_raw.startswith("$ShipName"): return

    if pilot_raw.startswith("$cmdr_decorate:#name="): pilot = pilot_raw.replace("$cmdr_decorate:#name=", "").replace(";", "").strip().lower()
    else: pilot = pilot_raw.strip().lower()
        
    squad = squad_raw.strip().lower() if squad_raw else ""
    sys_name = system if system else "Deep Space"
    status_list = []
    max_threat = 0
    
    if pilot in kos_data["kos_cmdrs"]:
        status_list.append("KOS")
        max_threat = max(max_threat, kos_data["kos_cmdrs"][pilot])
        
    if pilot in kos_data["enemy_cmdrs"]:
        status_list.append("Enemy")
        max_threat = max(max_threat, kos_data["enemy_cmdrs"][pilot])
        
    if squad:
        saved_squads = [s.lower().strip() for s in kos_data.get("enemy_squads", [])]
        if squad in saved_squads:
            status_list.append(f"Squad ({squad.upper()})")

    status_str = " + ".join(status_list) if status_list else "Clean"
    display_name = f"{pilot.upper()} [{squad.upper()}]" if squad else pilot.upper()
    current_time = time.time()
    
    log_key = f"{pilot}_{interaction_type}"
    if log_key not in last_log_times or (current_time - last_log_times[log_key] > 10):
        log_item = {
            "time": time.strftime("%d.%m.%Y %H:%M:%S"),
            "type": interaction_type,
            "cmdr": display_name,
            "status": status_str,
            "threat": max_threat,
            "system": sys_name
        }
        interaction_log.insert(0, log_item)
        if len(interaction_log) > 100: interaction_log.pop()
        last_log_times[log_key] = current_time

    if not status_list: return 
        
    target_key = pilot if pilot else f"SQUAD_{squad}"
    cooldown_seconds = int(kos_data.get("cooldown_minutes", 5)) * 60
    if target_key in last_alert_times:
        if current_time - last_alert_times[target_key] < cooldown_seconds: return

    last_alert_times[target_key] = current_time
    trigger_alert(display_name, status_str, max_threat, sys_name, interaction_type)

# ==========================================
# POST-SESSION PVP TRACKER
# ==========================================
COLOR_BG = "#2b2b2b"
COLOR_FG = "#e0e0e0"
COLOR_ENTRY_BG = "#404040"
COLOR_ENTRY_FG = "#ffffff"
COLOR_BTN_DISC = "#5865F2"
COLOR_BTN_WEB = "#D35400"
COLOR_BTN_ALERT = "#C0392B"
COLOR_ACCENT = "#4fc3f7"
COLOR_CREDIT = "#808080" 
DEF_AVATAR = "https://i.imgur.com/Y2e1l1e.png"

POWER_COLORS = {
    "Jerome Archer": "#FF00FF", "Nakato Kaine": "#CCFF00", "Zemina Torval": "#0077FF",
    "Yuri Grom": "#FF8800", "Pranav Antal": "#FFCC00", "Li Yong-Rui": "#00FF88",
    "Felicia Winters": "#A5682A", "Edmund Mahon": "#008800", "Denton Patreus": "#00FFFF",
    "Archon Delaine": "#FF0000", "Aisling Duval": "#00CCFF", "Arissa Lavigny-Duval": "#9900FF",
    "A. Lavigny-Duval": "#9900FF", "Zachary Hudson": "#B20000"
}

POWER_SHORT = {
    "A. Lavigny-Duval": "ALD", "Arissa Lavigny-Duval": "ALD", "Zachary Hudson": "Hudson",
    "Felicia Winters": "Winters", "Aisling Duval": "Aisling", "Li Yong-Rui": "LYR",
    "Denton Patreus": "Patreus", "Zemina Torval": "Torval", "Pranav Antal": "Antal",
    "Archon Delaine": "Delaine", "Yuri Grom": "Grom", "Edmund Mahon": "Mahon",
    "Nakato Kaine": "Kaine", "Jerome Archer": "Archer"
}

RANKS = {0:"Harmless",1:"Mostly Harmless",2:"Novice",3:"Competent",4:"Expert",5:"Master",6:"Dangerous",7:"Deadly",8:"Elite",9:"Elite I",10:"Elite II",11:"Elite III",12:"Elite IV",13:"Elite V"}

class PvPTrackerUI:
    def __init__(self, root):
        self.root = root
        self.root.title(t("pvp_title"))
        self.root.geometry("460x650") 
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_BG)
        self.root.attributes('-topmost', True)
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.cmdr_name = my_cmdr_name if my_cmdr_name else "Unknown"

        input_frame = tk.Frame(root, bg=COLOR_BG)
        input_frame.pack(padx=15, pady=15, fill="x")

        self.lbl_url = tk.Label(input_frame, text=t("lbl_url"), anchor="w", bg=COLOR_BG, fg=COLOR_FG)
        self.lbl_url.pack(fill="x")
        self.ent_url = tk.Entry(input_frame, bg=COLOR_ENTRY_BG, fg=COLOR_ENTRY_FG, insertbackground="white", relief="flat")
        self.ent_url.pack(fill="x", pady=(2, 10), ipady=3)

        self.lbl_avt = tk.Label(input_frame, text=t("lbl_avt"), anchor="w", bg=COLOR_BG, fg=COLOR_FG)
        self.lbl_avt.pack(fill="x")
        self.ent_avatar = tk.Entry(input_frame, bg=COLOR_ENTRY_BG, fg=COLOR_ENTRY_FG, insertbackground="white", relief="flat")
        self.ent_avatar.pack(fill="x", pady=(2, 10), ipady=3)

        self.lbl_exc = tk.Label(input_frame, text=t("lbl_exc"), anchor="w", bg=COLOR_BG, fg=COLOR_FG)
        self.lbl_exc.pack(fill="x")
        self.ent_exclude = tk.Entry(input_frame, bg=COLOR_ENTRY_BG, fg=COLOR_ENTRY_FG, insertbackground="white", relief="flat")
        self.ent_exclude.pack(fill="x", pady=(2, 5), ipady=3)

        self.load_config()
        
        self.lbl_cmdr = tk.Label(root, text=f"👤 CMDR: {self.cmdr_name}", fg=COLOR_ACCENT, bg=COLOR_BG, font=("Segoe UI", 11, "bold"))
        self.lbl_cmdr.pack(pady=5)

        btn_frame_disc = tk.Frame(root, bg=COLOR_BG)
        btn_frame_disc.pack(pady=2)
        btn_style = {"fg": "white", "font": ("Segoe UI", 8, "bold"), "width": 16, "relief": "flat"}
        
        self.b_disc_all = tk.Button(btn_frame_disc, text=t("btn_all"), bg=COLOR_BTN_DISC, command=lambda: self.start('ALL', 'DISCORD'), **btn_style)
        self.b_disc_all.pack(side="left", padx=5)

        self.b_disc_day = tk.Button(btn_frame_disc, text=t("btn_day"), bg=COLOR_BTN_DISC, command=lambda: self.start('DAILY', 'DISCORD'), **btn_style)
        self.b_disc_day.pack(side="left", padx=5)

        btn_frame_web = tk.Frame(root, bg=COLOR_BG)
        btn_frame_web.pack(pady=5)
        self.b_web_all = tk.Button(btn_frame_web, text=t("btn_web_all"), bg=COLOR_BTN_WEB, command=lambda: self.start('ALL', 'WEB'), **btn_style)
        self.b_web_all.pack(side="left", padx=5)

        self.b_web_day = tk.Button(btn_frame_web, text=t("btn_web_day"), bg=COLOR_BTN_WEB, command=lambda: self.start('DAILY', 'WEB'), **btn_style)
        self.b_web_day.pack(side="left", padx=5)

        btn_frame_alert = tk.Frame(root, bg=COLOR_BG)
        btn_frame_alert.pack(pady=5)
        self.b_disc_last = tk.Button(btn_frame_alert, text=t("btn_last"), bg=COLOR_BTN_ALERT, command=lambda: self.start('LAST_ONE', 'DISCORD'), **btn_style)
        self.b_disc_last.pack()

        log_frame = tk.Frame(root)
        log_frame.pack(padx=15, pady=(15, 5))
        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_box = tk.Text(log_frame, width=53, height=8, state='disabled', font=("Consolas", 9), bg=COLOR_ENTRY_BG, fg="#00ff00", relief="flat", yscrollcommand=scrollbar.set)
        self.log_box.pack(side=tk.LEFT, fill=tk.BOTH)
        scrollbar.config(command=self.log_box.yview)

        self.lbl_credit = tk.Label(root, text="ED PvP Tracker by Cmdr Yu-gen", bg=COLOR_BG, fg=COLOR_CREDIT, font=("Segoe UI", 8))
        self.lbl_credit.pack(side="bottom", anchor="e", padx=15, pady=(0, 10))

        self.find_cmdr()
        self.log(t("status_ready"))

    def on_close(self):
        self.save_config()
        self.root.destroy()

    def log(self, msg):
        self.log_box.config(state='normal')
        self.log_box.insert(tk.END, f"> {msg}\n")
        self.log_box.see(tk.END)
        self.log_box.config(state='disabled')

    def load_config(self):
        self.ent_url.insert(0, kos_data.get("pvp_webhook_url", ""))
        self.ent_avatar.insert(0, kos_data.get("pvp_avatar", ""))
        self.ent_exclude.insert(0, kos_data.get("pvp_exclude", ""))

    def save_config(self):
        kos_data["pvp_webhook_url"] = self.ent_url.get()
        kos_data["pvp_avatar"] = self.ent_avatar.get()
        kos_data["pvp_exclude"] = self.ent_exclude.get()
        save_db_local()

    def find_cmdr(self):
        if not os.path.exists(LOG_PATH): return
        try:
            files = sorted([f for f in os.listdir(LOG_PATH) if f.startswith("Journal") and f.endswith(".log")], key=lambda x: os.path.getmtime(os.path.join(LOG_PATH, x)), reverse=True)
            for lf in files[:20]:
                try:
                    with open(os.path.join(LOG_PATH, lf), 'r', encoding='utf-8', errors='replace') as f:
                        for line in f:
                            if '"event":"Commander"' in line or '"event":"LoadGame"' in line:
                                data = json.loads(line)
                                if "Commander" in data:
                                    self.cmdr_name = data["Commander"]
                                    if hasattr(self, 'lbl_cmdr'): self.lbl_cmdr.config(text=f"👤 CMDR: {self.cmdr_name}")
                                    return
                except: continue
        except: pass

    def start(self, mode, target):
        if target == 'DISCORD' and not self.ent_url.get().startswith("http"): 
            return messagebox.showerror("Error", "Please enter a valid Discord Webhook URL.", parent=self.root)
        self.save_config()
        ex_str = self.ent_exclude.get()
        excluded_list = [x.strip().upper() for x in ex_str.split(',') if x.strip()]
        for b in [self.b_disc_all, self.b_disc_day, self.b_disc_last, self.b_web_all, self.b_web_day]:
            if b and b.winfo_exists():
                b.config(state="disabled")
        threading.Thread(target=self.process, args=(mode, target, excluded_list), daemon=True).start()

    def get_link(self, name, t_type):
        if not name or name == "Yok": return ""
        safe_name = urllib.parse.quote(name)
        if t_type == 'sq': return f"https://inara.cz/elite/squadrons-search/?search={safe_name}"
        else: return f"https://inara.cz/elite/search/?search={safe_name}"

    def escape_markdown(self, text):
        if not text: return text
        special_chars = ['[', ']', '(', ')', '*', '_', '`', '~']
        for char in special_chars: text = text.replace(char, f'\\{char}')
        return text

    def get_safe_desktop_path(self):
        home = os.path.expanduser("~")
        paths_to_check = [
            os.path.join(home, "Desktop"),
            os.path.join(home, "OneDrive", "Desktop"),
            os.path.join(home, "Masaüstü"),
            os.path.join(home, "OneDrive", "Masaüstü")
        ]
        for p in paths_to_check:
            if os.path.exists(p): return p
        return os.getcwd()

    def process(self, mode, target, excluded_list):
        self.log(t("log_start"))
        kills, sq_map, power_map, ship_map = [], {}, {}, {}
        
        now = datetime.now()
        cutoff_time = now - timedelta(hours=12)
        
        try:
            if not os.path.exists(LOG_PATH): self.log("Error: Log path not found."); self.reset_btns(); return
            files = sorted([f for f in os.listdir(LOG_PATH) if f.startswith("Journal") and f.endswith(".log")], key=lambda x: os.path.getmtime(os.path.join(LOG_PATH, x)))
            
            target_files = files if mode == 'ALL' else files[-20:] 
            current_system = "Unknown"
            for i, lf in enumerate(target_files):
                if i % 10 == 0: self.log(f"{t('log_scan')} {i}/{len(target_files)}")
                try:
                    with open(os.path.join(LOG_PATH, lf), 'r', encoding='utf-8', errors='replace') as f:
                        for line in f:
                            try:
                                d = json.loads(line)
                                event = d.get("event")
                                if event in ["Location", "FSDJump"]:
                                    current_system = d.get("StarSystem", current_system)
                                elif event == "ShipTargeted":
                                    if d.get("TargetLocked"):
                                        p_name = d.get("PilotName_Localised", "")
                                        if p_name.startswith("CMDR "): p_name = p_name[5:]
                                        if not p_name:
                                            raw = d.get("PilotName", "")
                                            if raw.startswith("$cmdr_"): p_name = raw.replace("$cmdr_", "").replace(";", "")
                                        if p_name: 
                                            if d.get("SquadronID"): sq_map[p_name.lower()] = d.get("SquadronID")
                                            if d.get("Power"): power_map[p_name.lower()] = d.get("Power")
                                            ship = d.get("Ship_Localised", d.get("Ship", ""))
                                            if ship: ship_map[p_name.lower()] = ship
                                elif event == "PVPKill":
                                    dt = datetime.strptime(d.get("timestamp"), "%Y-%m-%dT%H:%M:%SZ")
                                    if mode == 'DAILY' and dt < cutoff_time: continue
                                    
                                    victim = d.get("Victim", "?")
                                    squadron = sq_map.get(victim.lower(), "Yok")
                                    if squadron.upper() in excluded_list: continue
                                    kills.append({
                                        "v": victim, 
                                        "r": RANKS.get(d.get("CombatRank",0), str(d.get("CombatRank"))), 
                                        "s": squadron, 
                                        "p": power_map.get(victim.lower(), ""), 
                                        "sh": ship_map.get(victim.lower(), "?"),
                                        "sys": current_system,
                                        "t": dt, 
                                        "ds": dt.strftime("%d-%m-%Y %H:%M"), 
                                        "ds_short": dt.strftime("%d/%m %H:%M")
                                    })
                            except: continue
                except: continue
            if not kills: self.log(t("log_none")); self.reset_btns(); return
            kills.sort(key=lambda x: x["t"], reverse=True)
            
            if mode == 'LAST_ONE' and target == 'DISCORD':
                self.send_discord_single(kills[0])
            elif target == 'DISCORD':
                top_v = Counter([k["v"] for k in kills]).most_common(10)
                top_s = Counter([k["s"] for k in kills if k["s"] != "Yok"]).most_common(10)
                self.send_discord(len(kills), kills[:10], top_v[:5], top_s[:5], mode)
            else:
                top_v = Counter([k["v"] for k in kills]).most_common(10)
                top_s = Counter([k["s"] for k in kills if k["s"] != "Yok"]).most_common(10)
                self.generate_html(len(kills), kills, top_v, top_s, mode)
                
        except Exception as e: 
            logging.error(f"PvP Tracker Process Error: {traceback.format_exc()}")
            self.log(f"Err: {e}")
        finally: self.reset_btns()

    def reset_btns(self):
        try:
            for b in [self.b_disc_all, self.b_disc_day, self.b_disc_last, self.b_web_all, self.b_web_day]:
                if b and b.winfo_exists():
                    b.config(state="normal")
        except: pass

    def send_discord_single(self, kill_data):
        self.log(t("log_sent"))
        avatar = self.ent_avatar.get() 
        if len(avatar) < 5: avatar = DEF_AVATAR
        
        v_safe = self.escape_markdown(kill_data['v'])
        s_safe = self.escape_markdown(kill_data['s'])
        
        link_v = self.get_link(kill_data['v'], 'cmdr')
        sq_text = f"[{s_safe}]" if kill_data['s'] != "Yok" else ""
        link_s = self.get_link(kill_data['s'], 'sq') if kill_data['s'] != "Yok" else ""
        sq_display = f"**[{sq_text}]({link_s})** " if sq_text else ""
        power_text = kill_data['p'] if kill_data['p'] else "None"
        ship_text = kill_data['sh']
        sys_text = kill_data['sys']
        embed_color = 12597547
        if kill_data['p'] in POWER_COLORS:
            try: embed_color = int(POWER_COLORS[kill_data['p']].lstrip('#'), 16)
            except: pass
        embed = {
            "title": f"🚨 {t('d_title_last')} 🚨",
            "description": f"**CMDR {self.cmdr_name}** has neutralized a hostile.",
            "color": embed_color, 
            "thumbnail": {"url": avatar},
            "fields": [
                {"name": "💀 Target", "value": f"{sq_display}**[{v_safe}]({link_v})**", "inline": True},
                {"name": "🔰 Rank", "value": f"`{kill_data['r']}`", "inline": True},
                {"name": "🚀 Ship", "value": f"`{ship_text}`", "inline": True},
                {"name": "⚡ Power", "value": f"`{power_text}`", "inline": True},
                {"name": "📍 System", "value": f"`{sys_text}`", "inline": True},
                {"name": "⏰ Time", "value": f"{kill_data['ds']}", "inline": False}
            ],
            "footer": {"text": "ED Kill Tracker • Alert System by Cmdr Yu-gen"}
        }
        
        try:
            headers = {"Connection": "close"}
            r = http_session.post(self.ent_url.get(), json={"username": "ED Kill Tracker", "avatar_url": avatar, "embeds": [embed]}, headers=headers, timeout=10)
            if r.status_code in [200, 204]:
                self.log(f"✅ {t('msg_ok')}"); messagebox.showinfo("OK", t("msg_sent"), parent=self.root)
            else:
                self.log(f"❌ Discord Error: {r.status_code}")
        except Exception as e: self.log(f"Err: {e}")

    def generate_html(self, total, kills, top_v, top_s, mode):
        self.log("Generating HTML...")
        title = t("d_title_day") if mode == 'DAILY' else t("d_title_all")
        table_title = t("d_list_full") if mode == 'ALL' else t("d_last")
        date_now = datetime.now().strftime('%d-%m-%Y %H:%M')
        
        html_pilots = ""
        for p, n in top_v:
            link = self.get_link(p, 'cmdr')
            html_pilots += f"<li><a href='{link}' target='_blank'>{p}</a> <span class='count'>{n}</span></li>"
            
        html_squads = ""
        for s, n in top_s:
            link = self.get_link(s, 'sq')
            html_squads += f"<li><a href='{link}' target='_blank'>{s}</a> <span class='count'>{n}</span></li>"
            
        html_rows = ""
        for k in kills: 
            link_v = self.get_link(k['v'], 'cmdr')
            link_s = self.get_link(k['s'], 'sq') if k['s'] != "Yok" else "#"
            s_display = f"<a href='{link_s}' target='_blank'>[{k['s']}]</a>" if k['s'] != "Yok" else "-"
            
            p_raw = k['p'] if k['p'] else "-"
            p_color = POWER_COLORS.get(p_raw, "#e0e0e0")
            p_display = f"<span style='color: {p_color}; font-weight: bold;'>{p_raw}</span>"
            
            html_rows += f"""
            <tr>
                <td>{k['ds']}</td>
                <td><a href='{link_v}' target='_blank' class='victim'>{k['v']}</a></td>
                <td>{k['r']}</td>
                <td>{k['sh']}</td>
                <td>{k['sys']}</td>
                <td>{s_display}</td>
                <td>{p_display}</td>
            </tr>
            """
        html_content = f"""
        <!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Elite Dangerous PvP Report</title><style>
        body {{ font-family: 'Segoe UI', sans-serif; background-color: #1a1a1a; color: #e0e0e0; padding: 20px; }}
        .container {{ max-width: 1000px; margin: 0 auto; background: #252525; padding: 30px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.5); }}
        h1 {{ color: #ff9800; text-align: center; border-bottom: 2px solid #ff9800; padding-bottom: 10px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #444; white-space: nowrap; }}
        th {{ background-color: #333; color: #ff9800; }}
        tr:hover {{ background-color: #2a2a2a; }}
        a {{ color: #ffffff; text-decoration: none; }} a:hover {{ color: #ff9800; }}
        .victim {{ font-weight: bold; color: #ffcc80; }}
        .summary {{ text-align: center; font-size: 1.5em; margin: 20px 0; font-weight: bold; color: #fff; }}
        .header-info {{ text-align: center; margin-bottom: 30px; color: #aaa; }}
        .stats-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 30px; }}
        .stat-box {{ background: #333; padding: 15px; border-radius: 8px; border-left: 5px solid #2196F3; }}
        h2 {{ color: #2196F3; font-size: 1.2em; margin-top: 0; }}
        ul {{ list-style: none; padding: 0; }}
        li {{ padding: 5px 0; border-bottom: 1px solid #444; display: flex; justify-content: space-between; }}
        .count {{ background: #ff9800; color: #000; padding: 2px 8px; border-radius: 10px; font-weight: bold; font-size: 0.9em; }}
        </style></head><body><div class="container">
        <h1>{title}</h1><div class="header-info">CMDR {self.cmdr_name} | {date_now}</div>
        <div class="summary">{t('d_kill').format(total)}</div>
        <div class="stats-grid"><div class="stat-box"><h2>{t('d_top_p')}</h2><ul>{html_pilots}</ul></div>
        <div class="stat-box"><h2>{t('d_top_s')}</h2><ul>{html_squads}</ul></div></div>
        <h2>{table_title}</h2><table><thead><tr><th>Date</th><th>Pilot</th><th>Rank</th><th>Ship</th><th>System</th><th>Squadron</th><th>Power</th></tr></thead><tbody>{html_rows}</tbody></table></div></body></html>
        """
        
        safe_path = self.get_safe_desktop_path()
        filename = f"PvP_Report_{mode}.html"
        filepath = os.path.join(safe_path, filename)
        
        try:
            with open(filepath, "w", encoding="utf-8") as f: f.write(html_content)
            self.log("Opening report..."); webbrowser.open(f"file://{filepath}")
            messagebox.showinfo("Success", f"Report saved to:\n{filepath}", parent=self.root)
        except Exception as e: self.log(f"HTML Error: {e}")

    def send_discord(self, total, last10, top_v, top_s, mode):
        self.log(t("log_sent"))
        avatar = self.ent_avatar.get() 
        if len(avatar) < 5: avatar = DEF_AVATAR
        
        str_cmdr_list = []
        for c, n in top_v:
            c_safe = self.escape_markdown(c)
            str_cmdr_list.append(f"💀 **[{c_safe}]({self.get_link(c,'cmdr')})**: {n}")
        str_cmdr = "\n".join(str_cmdr_list) or t("d_no_data")

        str_sq_list = []
        for s, n in top_s:
            s_safe = self.escape_markdown(s)
            str_sq_list.append(f"🏴 **[{s_safe}]({self.get_link(s,'sq')})**: {n} {t('d_sq_kill')}")
        str_sq = "\n".join(str_sq_list) or t("d_no_data")

        str_last = ""
        for k in last10:
            sq_t = ""
            if k['s'] != "Yok":
                s_safe = self.escape_markdown(k['s'])
                sq_t = f"[[{s_safe}]]({self.get_link(k['s'],'sq')}) "
                
            v_safe = self.escape_markdown(k['v'])
            p_short = POWER_SHORT.get(k['p'], k['p']) if k['p'] else ""
            p_tag = f" | {p_short}" if p_short else ""
            
            str_last += f"`{k['ds_short']}` | **{sq_t}[{v_safe}]({self.get_link(k['v'],'cmdr')})** ({k['r']}) [{k['sh']}] 📍 **{k['sys']}**{p_tag}\n"

        description_text = f"{t('d_desc').format(self.cmdr_name)}\n\n**{t('d_last')}**\n{str_last}"
        if len(description_text) > 4000: description_text = description_text[:4000] + "\n...(truncated)..."
        bold_total = f"**{total}**"
        embed = {
            "title": t("d_title_day") if mode == 'DAILY' else t("d_title_all"),
            "description": description_text,
            "color": 16753920 if mode == 'DAILY' else 3447003,
            "author": {"name": f"CMDR {self.cmdr_name}", "icon_url": avatar},
            "thumbnail": {"url": avatar},
            "fields": [
                {"name": t("d_sum"), "value": t("d_kill").format(bold_total), "inline": False},
                {"name": t("d_top_p"), "value": str_cmdr, "inline": True},
                {"name": t("d_top_s"), "value": str_sq, "inline": True}
            ],
            "footer": {"text": f"ED Kill Tracker by Cmdr Yu-gen • {datetime.now().strftime('%d-%m-%Y %H:%M')}"}
        }
        try:
            headers = {"Connection": "close"}
            r = http_session.post(self.ent_url.get(), json={"username": "ED Kill Tracker", "avatar_url": avatar, "embeds": [embed]}, headers=headers, timeout=10)
            if r.status_code in [200, 204]:
                self.log(f"✅ {t('msg_ok')}"); messagebox.showinfo("OK", t("msg_sent"), parent=self.root)
            else:
                self.log(f"❌ Discord Error: {r.status_code}")
        except Exception as e: self.log(f"Err: {e}")

# ==========================================
# UI ÇAĞIRMA (OPEN) FONKSİYONLARI 
# ==========================================
def open_pvp_tracker():
    global pvp_tracker_window
    if pvp_tracker_window is not None and pvp_tracker_window.winfo_exists():
        pvp_tracker_window.lift()
        pvp_tracker_window.focus_force()
        return
    pvp_tracker_window = tk.Toplevel()
    PvPTrackerUI(pvp_tracker_window)

def open_logbook():
    global logbook_window
    if logbook_window is not None and logbook_window.winfo_exists():
        logbook_window.lift()
        logbook_window.focus_force()
        return
    logbook_window = tk.Toplevel()
    logbook_window.title(t("lb_title"))
    logbook_window.geometry("750x400")
    logbook_window.attributes('-topmost', True)
    
    columns = ('Tarih/Saat', 'Etkileşim', 'Hedef', 'Durum', 'Threat', 'Sistem')
    tree = ttk.Treeview(logbook_window, columns=columns, show='headings', height=15)
    
    tree.heading('Tarih/Saat', text=t("lb_date"))
    tree.column('Tarih/Saat', width=130, anchor=tk.CENTER)
    tree.heading('Etkileşim', text=t("lb_interaction"))
    tree.column('Etkileşim', width=120, anchor=tk.CENTER)
    tree.heading('Hedef', text=t("lb_target"))
    tree.column('Hedef', width=150, anchor=tk.W)
    tree.heading('Durum', text=t("lb_status"))
    tree.column('Durum', width=150, anchor=tk.CENTER)
    tree.heading('Threat', text=t("lb_threat"))
    tree.column('Threat', width=50, anchor=tk.CENTER)
    tree.heading('Sistem', text=t("lb_system"))
    tree.column('Sistem', width=120, anchor=tk.CENTER)
    
    tree.pack(pady=10, padx=10, fill='both', expand=True)
    
    for log in interaction_log:
        tree.insert('', tk.END, values=(log['time'], log['type'], log['cmdr'], log['status'], log['threat'], log['system']))

    def post_selected():
        selected = tree.selection()
        if not selected: return
        val = tree.item(selected[0], "values")
        threat_val = val[4]
        
        embed_payload = {
            "title": "🚨 TALON ORDER LOGBOOK ENTRY 🚨",
            "color": 16744192, 
            "fields": [
                {"name": "🎯 Target", "value": f"**{val[2]}**", "inline": True},
                {"name": "📍 System", "value": val[5], "inline": True},
                {"name": "⚔️ Interaction", "value": val[1], "inline": True},
                {"name": "📋 Status", "value": val[3], "inline": True},
                {"name": "🕒 Time", "value": val[0], "inline": False}
            ],
            "footer": {"text": "Talon Order Logbook"}
        }
        
        if str(threat_val) != "0": embed_payload["fields"].insert(4, {"name": "💀 Threat Lvl", "value": str(threat_val), "inline": True})
        send_webhook_thread({"embeds": [embed_payload]})
        messagebox.showinfo("OK", t("msg_sent_discord"), parent=logbook_window)

    tk.Button(logbook_window, text=t("btn_lb_send"), command=post_selected, bg="orange", font=("Arial", 10, "bold")).pack(pady=10)

def open_ui():
    global ui_window
    if ui_window is not None and ui_window.winfo_exists():
        ui_window.lift()
        ui_window.focus_force()
        return
    ui_window = tk.Toplevel()
    ui_window.title(t("set_settings"))
    ui_window.geometry("520x720")
    ui_window.attributes('-topmost', True)
    
    notebook = ttk.Notebook(ui_window)
    notebook.pack(expand=True, fill='both', padx=10, pady=10)

    # 1. AYARLAR VE GİRİŞ SEKMESİ (Her zaman görünür)
    tab_settings = ttk.Frame(notebook)
    notebook.add(tab_settings, text=t("btn_settings"))
    
    tk.Label(tab_settings, text=t("discord_webhook"), font=("Arial", 9, "bold")).pack(pady=(10, 2))
    web_entry = tk.Entry(tab_settings, width=50)
    web_entry.pack(pady=2)
    web_entry.insert(0, kos_data.get("webhook_url", ""))

    sqd_api_entry = None
    d1_api_entry = None
    portal_url_entry = None
    if kos_data.get("role") in ["master", "admin"]:
        tk.Label(tab_settings, text=t("lbl_sqd_api_key"), font=("Arial", 9, "bold"), fg="#1565C0").pack(pady=(4, 1))
        sqd_api_entry = tk.Entry(tab_settings, width=50)
        sqd_api_entry.pack(pady=1)
        sqd_api_entry.insert(0, kos_data.get("squadron_api_key", ""))

        tk.Label(tab_settings, text=t("lbl_d1_api_url"), font=("Arial", 9, "bold"), fg="#E65100").pack(pady=(4, 1))
        d1_api_entry = tk.Entry(tab_settings, width=50)
        d1_api_entry.pack(pady=1)
        d1_api_entry.insert(0, kos_data.get("d1_api_url", ""))

        tk.Label(tab_settings, text=t("lbl_portal_url"), font=("Arial", 9, "bold")).pack(pady=(4, 1))
        portal_url_entry = tk.Entry(tab_settings, width=50)
        portal_url_entry.pack(pady=1)
        portal_url_entry.insert(0, kos_data.get("log_portal_url", ""))

    ttk.Separator(tab_settings, orient='horizontal').pack(fill='x', pady=15, padx=20)
    
    if kos_data.get("role"):
        tk.Label(tab_settings, text=f"{t('msg_auth_success')} {kos_data['role'].upper()}", fg="green", font=("Arial", 10, "bold")).pack(pady=10)
        
        def logout_action():
            kos_data["role"] = ""
            kos_data["enemy_cmdrs"] = {}
            kos_data["kos_cmdrs"] = {}
            kos_data["enemy_squads"] = []
            save_db_local()
            refresh_main_ui_texts()
            ui_window.destroy()
            open_ui()
            
        tk.Button(tab_settings, text=t("btn_logout"), command=logout_action, bg="#ffcccb", width=20).pack()
    else:
        tk.Label(tab_settings, text=t("lbl_username"), font=("Arial", 9, "bold"), fg="blue").pack()
        user_entry = tk.Entry(tab_settings, width=30)
        user_entry.pack()
        user_entry.insert(0, kos_data.get("username", ""))
        
        tk.Label(tab_settings, text=t("lbl_password"), font=("Arial", 9, "bold"), fg="red").pack(pady=(5, 0))
        pass_entry = tk.Entry(tab_settings, width=30, show="*")
        pass_entry.pack()
        pass_entry.insert(0, kos_data.get("password", ""))
        
        def login_action():
            usr = user_entry.get().strip().lower()
            pwd = pass_entry.get().strip()
            
            if not usr or not pwd:
                messagebox.showerror("Hata", t("err_read_pass"), parent=ui_window)
                return
                
            try:
                headers = {"Connection": "close"}
                resp = http_session.get(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users.json", headers=headers, timeout=5)
                
                if resp.status_code in [401, 403]:
                    messagebox.showerror("Yetki Hatası", "Firebase okuma izni reddedildi!\n\nVeritabanı kurallarınızı doğru ayarladığınızdan emin olun.", parent=ui_window)
                    return
                    
                users_db = resp.json()
                
                if not users_db:
                    put_resp = http_session.put(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{usr}.json", json={"password": pwd, "role": "master"}, headers=headers, timeout=5)
                    if put_resp.status_code != 200:
                        messagebox.showerror("Yazma Hatası", f"Veritabanına yazılamadı (Hata Kodu: {put_resp.status_code})", parent=ui_window)
                        return
                        
                    kos_data["username"] = usr
                    kos_data["password"] = pwd
                    kos_data["role"] = "master"
                    save_db_local()
                    messagebox.showinfo("Başarılı", t("msg_first_master"), parent=ui_window)
                    ui_window.destroy()
                    open_ui()
                    return
                    
                if isinstance(users_db, dict) and "error" in users_db:
                    messagebox.showerror("Firebase Hatası", str(users_db["error"]), parent=ui_window)
                    return
                    
                if usr in users_db and users_db[usr].get("password") == pwd:
                    kos_data["username"] = usr
                    kos_data["password"] = pwd
                    kos_data["role"] = users_db[usr].get("role", "user")
                    save_db_local()
                    refresh_main_ui_texts()
                    threading.Thread(target=backfill_offline_journals, daemon=True).start()
                    messagebox.showinfo("Başarılı", f"{t('msg_auth_success')} {kos_data['role'].upper()}", parent=ui_window)
                    ui_window.destroy()
                    open_ui()
                else:
                    messagebox.showerror("Hata", f"Giriş Başarısız!\n\n1. Şifreniz yanlış olabilir.\n2. Bir başkası sizden önce Master yetkisini almış olabilir.", parent=ui_window)
            except Exception as e:
                messagebox.showerror("Bağlantı Hatası", str(e), parent=ui_window)
                
        tk.Button(tab_settings, text=t("btn_login"), command=login_action, bg="lightblue", font=("Arial", 9, "bold"), width=20).pack(pady=15)

    ttk.Separator(tab_settings, orient='horizontal').pack(fill='x', pady=15, padx=20)
    
    lang_frame = tk.Frame(tab_settings)
    lang_frame.pack(pady=5)
    tk.Label(lang_frame, text=t("language"), font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=10)
    lang_combo = ttk.Combobox(lang_frame, values=["TR", "EN"], width=5, state="readonly")
    lang_combo.pack(side=tk.LEFT)
    lang_combo.set(kos_data.get("language", "TR"))
    
    mode_frame = tk.Frame(tab_settings)
    mode_frame.pack(pady=5)
    tk.Label(mode_frame, text=t("discord_mode"), font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=10)
    
    mode_var = tk.StringVar(value=kos_data.get("post_mode", "Oto"))
    tk.Radiobutton(mode_frame, text=t("mode_auto"), variable=mode_var, value="Oto").pack(side=tk.LEFT)
    tk.Radiobutton(mode_frame, text=t("mode_manual"), variable=mode_var, value="Manuel").pack(side=tk.LEFT)
    
    sound_var = tk.BooleanVar(value=kos_data.get("sound_enabled", True))
    tk.Checkbutton(tab_settings, text=t("sound_alert"), variable=sound_var).pack(pady=2)
    
    cooldown_frame = tk.Frame(tab_settings)
    cooldown_frame.pack(pady=5)
    tk.Label(cooldown_frame, text=t("cooldown_text")).pack(side=tk.LEFT)
    cooldown_combo = ttk.Combobox(cooldown_frame, values=[1, 2, 5, 10, 15, 30], width=3, state="readonly")
    cooldown_combo.pack(side=tk.LEFT, padx=5)
    tk.Label(cooldown_frame, text=t("cooldown_min")).pack(side=tk.LEFT)
    cooldown_combo.set(str(kos_data.get("cooldown_minutes", 5)))

    def save_settings():
        kos_data["webhook_url"] = web_entry.get().strip()
        if sqd_api_entry is not None:
            kos_data["squadron_api_key"] = sqd_api_entry.get().strip()
        if d1_api_entry is not None:
            kos_data["d1_api_url"] = d1_api_entry.get().strip()
        if portal_url_entry is not None:
            kos_data["log_portal_url"] = portal_url_entry.get().strip()
        kos_data["post_mode"] = mode_var.get()
        kos_data["sound_enabled"] = sound_var.get()
        kos_data["cooldown_minutes"] = int(cooldown_combo.get())
        kos_data["language"] = lang_combo.get()
        if kos_data.get("role") in ["master", "admin"]:
            push_to_firebase_action()
        
        refresh_main_ui_texts()
        save_db_local()
        messagebox.showinfo("OK", t("msg_saved_local"), parent=ui_window)
        
        if edmc_post_button and edmc_post_button.winfo_exists():
            if kos_data["post_mode"] == "Manuel": edmc_post_button.pack()
            else: edmc_post_button.pack_forget(); edmc_post_button.config(state=tk.DISABLED)
            
        ui_window.destroy()
        
    btn_row_set = tk.Frame(tab_settings)
    btn_row_set.pack(pady=10)
    tk.Button(btn_row_set, text=t("btn_save_settings"), command=save_settings, bg="lightgreen").pack(side=tk.LEFT, padx=5)
    tk.Button(
        btn_row_set,
        text=t("btn_rescan_7d"),
        command=lambda: threading.Thread(target=backfill_offline_journals, args=(7, True, ui_window), daemon=True).start(),
        bg="#81D4FA",
        fg="black"
    ).pack(side=tk.LEFT, padx=5)

    # SADECE GİRİŞ YAPILDIYSA DİĞER SEKMELERİ GÖSTER
    if kos_data.get("role"):
        tab_kos = ttk.Frame(notebook)
        tab_enemy = ttk.Frame(notebook)
        tab_squad = ttk.Frame(notebook)
        
        notebook.add(tab_kos, text=t("set_kos_cmdr"))
        notebook.add(tab_enemy, text=t("set_enemy_cmdr"))
        notebook.add(tab_squad, text=t("set_enemy_squad"))

        def sync_and_push(parent_window):
            save_db_local()
            success, msg = push_to_firebase_action()
            if not success: messagebox.showerror("Firebase Error", msg, parent=parent_window); return False
            return True

        def bulk_add_cmdrs(dict_key, refresh_callback):
            bulk_win = tk.Toplevel(ui_window)
            bulk_win.title(t("btn_bulk_add"))
            bulk_win.geometry("320x400")
            bulk_win.attributes('-topmost', True)
            
            tk.Label(bulk_win, text=t("lbl_bulk_cmdr"), font=("Arial", 9)).pack(pady=5)
            txt_box = tk.Text(bulk_win, width=35, height=15)
            txt_box.pack(pady=5)
            
            frame_bot = tk.Frame(bulk_win)
            frame_bot.pack(pady=5)
            tk.Label(frame_bot, text=t("lbl_default_threat")).pack(side=tk.LEFT)
            combo_t = ttk.Combobox(frame_bot, values=[1, 2, 3, 4, 5], width=3, state="readonly")
            combo_t.current(0)
            combo_t.pack(side=tk.LEFT, padx=5)
            
            def apply_bulk():
                text = txt_box.get("1.0", tk.END).strip()
                if text:
                    lines = [x.strip().lower() for x in text.split('\n') if x.strip()]
                    default_lvl = int(combo_t.get())
                    old_values = {}
                    
                    for line in lines:
                        match = re.search(r'^(.*?)[,\s]+([1-5])$', line)
                        if match:
                            name = match.group(1).strip()
                            lvl = int(match.group(2))
                        else:
                            name = line
                            lvl = default_lvl
                            
                        if name:
                            old_values[name] = kos_data[dict_key].get(name)
                            kos_data[dict_key][name] = lvl
                            
                    if sync_and_push(bulk_win):
                        refresh_callback()
                        bulk_win.destroy()
                    else:
                        for name, old_lvl in old_values.items():
                            if old_lvl is not None:
                                kos_data[dict_key][name] = old_lvl
                            else:
                                del kos_data[dict_key][name]
                                
            tk.Button(bulk_win, text="OK", command=apply_bulk, bg="lightgreen", width=15).pack(pady=5)

        def bulk_add_squads(refresh_callback):
            bulk_win = tk.Toplevel(ui_window)
            bulk_win.title(t("btn_bulk_add"))
            bulk_win.geometry("320x400")
            bulk_win.attributes('-topmost', True)
            
            tk.Label(bulk_win, text=t("lbl_bulk_sq"), font=("Arial", 9)).pack(pady=5)
            txt_box = tk.Text(bulk_win, width=35, height=15)
            txt_box.pack(pady=5)
            
            def apply_bulk():
                text = txt_box.get("1.0", tk.END).strip()
                if text:
                    lines = [x.strip().lower() for x in text.split('\n') if x.strip()]
                    for sq in lines:
                        if sq not in kos_data["enemy_squads"]:
                            kos_data["enemy_squads"].append(sq)
                    if sync_and_push(bulk_win):
                        refresh_callback()
                        bulk_win.destroy()
            tk.Button(bulk_win, text="OK", command=apply_bulk, bg="lightgreen", width=15).pack(pady=5)

        def create_cmdr_ui(parent_tab, dict_key):
            frame = tk.Frame(parent_tab)
            frame.pack(pady=10)
            
            tk.Label(frame, text=t("cmdr_name")).grid(row=0, column=0, padx=5)
            entry_name = tk.Entry(frame, width=15)
            entry_name.grid(row=0, column=1, padx=5)
            
            tk.Label(frame, text=t("threat")).grid(row=0, column=2, padx=5)
            combo_threat = ttk.Combobox(frame, values=[1, 2, 3, 4, 5], width=3, state="readonly")
            combo_threat.current(0)
            combo_threat.grid(row=0, column=3, padx=5)
            
            listbox = tk.Listbox(parent_tab, height=15, width=45)
            listbox.pack(pady=10)
            
            def refresh_list():
                listbox.delete(0, tk.END)
                for name, lvl in kos_data[dict_key].items(): listbox.insert(tk.END, f"{name} (Lvl: {lvl})")
                
            def on_select(event):
                sel = listbox.curselection()
                if sel:
                    item_text = listbox.get(sel[0])
                    name = item_text.split(" (Lvl:")[0]
                    lvl_str = item_text.split(" (Lvl: ")[1].replace(")", "")
                    entry_name.delete(0, tk.END)
                    entry_name.insert(0, name)
                    combo_threat.set(lvl_str)
                    
            listbox.bind('<<ListboxSelect>>', on_select)

            def add_item():
                val = entry_name.get().strip().lower()
                lvl = int(combo_threat.get())
                if val:
                    old_lvl = kos_data[dict_key].get(val)
                    kos_data[dict_key][val] = lvl
                    if sync_and_push(ui_window): 
                        refresh_list()
                        entry_name.delete(0, tk.END)
                    else: 
                        if old_lvl is not None: kos_data[dict_key][val] = old_lvl
                        else: del kos_data[dict_key][val]
                        
            def del_item():
                sel = listbox.curselection()
                if sel:
                    item_text = listbox.get(sel[0])
                    name = item_text.split(" (Lvl:")[0]
                    if name in kos_data[dict_key]:
                        backup_val = kos_data[dict_key][name]
                        del kos_data[dict_key][name]
                        if sync_and_push(ui_window): refresh_list()
                        else: kos_data[dict_key][name] = backup_val

            if kos_data.get("role") in ["master", "admin"]:
                btn_frame = tk.Frame(parent_tab)
                btn_frame.pack()
                tk.Button(btn_frame, text=t("btn_add"), command=add_item, width=15).pack(side=tk.LEFT, padx=5)
                tk.Button(btn_frame, text=t("btn_bulk_add"), command=lambda: bulk_add_cmdrs(dict_key, refresh_list), width=15, bg="#FFF59D").pack(side=tk.LEFT, padx=5)
                tk.Button(parent_tab, text=t("btn_del_selected"), command=del_item).pack(pady=5)
                
            refresh_list()

        create_cmdr_ui(tab_kos, "kos_cmdrs")
        create_cmdr_ui(tab_enemy, "enemy_cmdrs")

        tk.Label(tab_squad, text=t("squad_id"), font=("Arial", 9, "bold")).pack(pady=15)
        squad_frame = tk.Frame(tab_squad)
        squad_frame.pack()
        
        squad_entry = tk.Entry(squad_frame, width=15)
        squad_entry.pack(side=tk.LEFT, padx=5)
        
        squad_listbox = tk.Listbox(tab_squad, height=12, width=45)
        squad_listbox.pack(pady=10)
        
        def refresh_squads():
            squad_listbox.delete(0, tk.END)
            for s in kos_data["enemy_squads"]: squad_listbox.insert(tk.END, s.upper())
            
        def on_sq_select(event):
            sel = squad_listbox.curselection()
            if sel:
                val = squad_listbox.get(sel[0])
                squad_entry.delete(0, tk.END)
                squad_entry.insert(0, val)
        squad_listbox.bind('<<ListboxSelect>>', on_sq_select)

        def add_squad():
            val = squad_entry.get().strip().lower()
            if val and val not in kos_data["enemy_squads"]:
                kos_data["enemy_squads"].append(val)
                if sync_and_push(ui_window): refresh_squads(); squad_entry.delete(0, tk.END)
                else: kos_data["enemy_squads"].remove(val)
                
        def del_squad():
            sel = squad_listbox.curselection()
            if sel:
                val = squad_listbox.get(sel[0]).lower()
                if val in kos_data["enemy_squads"]:
                    kos_data["enemy_squads"].remove(val)
                    if sync_and_push(ui_window): refresh_squads()
                    else: kos_data["enemy_squads"].append(val)

        if kos_data.get("role") in ["master", "admin"]:
            btn_frame_sq = tk.Frame(tab_squad)
            btn_frame_sq.pack()
            tk.Button(btn_frame_sq, text=t("btn_add"), command=add_squad, width=15).pack(side=tk.LEFT, padx=5)
            tk.Button(btn_frame_sq, text=t("btn_bulk_add"), command=lambda: bulk_add_squads(refresh_squads), width=15, bg="#FFF59D").pack(side=tk.LEFT, padx=5)
            tk.Button(tab_squad, text=t("btn_del_squad"), command=del_squad).pack(pady=5)
            
        refresh_squads()
        
        # 3. KULLANICI YÖNETİMİ SEKMESİ (SADECE MASTER/ADMIN)
        if kos_data.get("role") in ["master", "admin"]:
            tab_users = ttk.Frame(notebook)
            notebook.add(tab_users, text=t("tab_users"))
            
            user_listbox = tk.Listbox(tab_users, height=12, width=45)
            user_listbox.pack(pady=15)
            
            def refresh_users():
                user_listbox.delete(0, tk.END)
                try:
                    resp = http_session.get(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users.json", headers={"Connection": "close"}, timeout=5)
                    if resp.status_code == 200 and resp.json():
                        for u, d in resp.json().items():
                            user_listbox.insert(tk.END, f"{u} [{d.get('role', 'user').upper()}]")
                except: pass
                
            u_frame = tk.Frame(tab_users)
            u_frame.pack()
            
            tk.Label(u_frame, text=t("lbl_username")).grid(row=0, column=0, padx=5)
            new_u_entry = tk.Entry(u_frame, width=12)
            new_u_entry.grid(row=0, column=1, padx=5)
            
            tk.Label(u_frame, text=t("lbl_password")).grid(row=0, column=2, padx=5)
            new_p_entry = tk.Entry(u_frame, width=12)
            new_p_entry.grid(row=0, column=3, padx=5)
            
            tk.Label(u_frame, text=t("lbl_role")).grid(row=1, column=0, pady=10)
            role_combo = ttk.Combobox(u_frame, state="readonly", width=10)
            if kos_data.get("role") == "master": role_combo['values'] = ("admin", "user")
            else: role_combo['values'] = ("user",)
            role_combo.current(0)
            role_combo.grid(row=1, column=1, pady=10)
            
            def on_u_select(event):
                sel = user_listbox.curselection()
                if sel:
                    val = user_listbox.get(sel[0])
                    new_u_entry.delete(0, tk.END)
                    new_u_entry.insert(0, val.split(" [")[0])
            user_listbox.bind('<<ListboxSelect>>', on_u_select)
            
            def add_usr():
                u = new_u_entry.get().strip().lower()
                p = new_p_entry.get().strip()
                r = role_combo.get()
                if u and p:
                    try:
                        http_session.put(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{u}.json", json={"password": p, "role": r}, headers={"Connection":"close"}, timeout=5)
                        refresh_users()
                        new_u_entry.delete(0, tk.END)
                        new_p_entry.delete(0, tk.END)
                        messagebox.showinfo("OK", "Kullanıcı Kaydedildi.", parent=ui_window)
                    except Exception as e: messagebox.showerror("Hata", str(e), parent=ui_window)
                    
            def del_usr():
                sel = user_listbox.curselection()
                if sel:
                    val = user_listbox.get(sel[0])
                    u = val.split(" [")[0]
                    r = val.split(" [")[1].replace("]", "").lower()
                    
                    if u == kos_data["username"]:
                        messagebox.showerror("Hata", "Kendinizi silemezsiniz!", parent=ui_window)
                        return
                    if kos_data["role"] == "admin" and r in ["master", "admin"]:
                        messagebox.showerror("Hata", "Sadece Normal Kullanıcıları(User) silebilirsiniz!", parent=ui_window)
                        return
                        
                    try:
                        http_session.delete(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{u}.json", headers={"Connection":"close"}, timeout=5)
                        refresh_users()
                    except Exception as e: messagebox.showerror("Hata", str(e), parent=ui_window)
                    
            ubtn_frame = tk.Frame(tab_users)
            ubtn_frame.pack()
            tk.Button(ubtn_frame, text=t("btn_add"), command=add_usr, width=15, bg="lightgreen").pack(side=tk.LEFT, padx=5)
            tk.Button(ubtn_frame, text=t("btn_del_selected"), command=del_usr, width=15, bg="#ffcccb").pack(side=tk.LEFT, padx=5)
            
            refresh_users()

        # 4. YEDEKLEME SEKMESİ (SADECE MASTER/ADMIN)
        if kos_data.get("role") in ["master", "admin"]:
            tab_backup = ttk.Frame(notebook)
            notebook.add(tab_backup, text=t("tab_backup"))
            
            tk.Label(tab_backup, text="--- LOKAL YEDEKLEME ---", font=("Arial", 10, "bold")).pack(pady=(20, 10))
            frame_loc1 = tk.Frame(tab_backup)
            frame_loc1.pack(pady=2)
            tk.Button(frame_loc1, text=t("btn_backup_logs"), bg="#607D8B", fg="white", font=("Segoe UI", 9, "bold"), width=22, command=lambda: local_backup(LOG_PATH, "ED_Logs", ui_window)).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_loc1, text=t("btn_restore_logs"), bg="#455A64", fg="white", font=("Segoe UI", 9, "bold"), width=22, command=lambda: local_restore(LOG_PATH, ui_window)).pack(side=tk.LEFT, padx=5)
            
            frame_loc2 = tk.Frame(tab_backup)
            frame_loc2.pack(pady=2)
            tk.Button(frame_loc2, text=t("btn_backup_binds"), bg="#8D6E63", fg="white", font=("Segoe UI", 9, "bold"), width=22, command=lambda: local_backup(BINDS_PATH, "ED_Binds", ui_window)).pack(side=tk.LEFT, padx=5)
            tk.Button(frame_loc2, text=t("btn_restore_binds"), bg="#5D4037", fg="white", font=("Segoe UI", 9, "bold"), width=22, command=lambda: local_restore(BINDS_PATH, ui_window)).pack(side=tk.LEFT, padx=5)

            ttk.Separator(tab_backup, orient='horizontal').pack(fill='x', pady=20, padx=20)

            tk.Label(tab_backup, text="--- BULUT YEDEKLEME (VERİTABANI) ---", font=("Arial", 10, "bold"), fg="blue").pack(pady=(0, 5))
            tk.Label(tab_backup, text="Sadece Binds (Tuş Atamaları) buluta yedeklenir.", font=("Arial", 8), fg="gray").pack(pady=(0, 10))
            
            lbl_cloud_binds_date = tk.Label(tab_backup, text=t("lbl_cloud_checking"), fg="gray", font=("Arial", 9, "bold"))
            lbl_cloud_binds_date.pack(pady=(0, 10))
            
            def check_cloud_backup():
                try:
                    usr = kos_data.get("username", "")
                    if not usr: return
                    
                    resp_full = http_session.get(f"{FIREBASE_URL}/{FIREBASE_VAULT}/users/{usr}/backups/binds.json", headers={"Connection":"close"}, timeout=5)
                    if resp_full.status_code == 200 and resp_full.json():
                        data = resp_full.json()
                        if isinstance(data, dict) and "date" in data:
                            date_str = data["date"]
                            if lbl_cloud_binds_date and lbl_cloud_binds_date.winfo_exists():
                                lbl_cloud_binds_date.after(0, lambda: lbl_cloud_binds_date.config(text=t("lbl_cloud_date").format(date_str), fg="green"))
                        else:
                            if lbl_cloud_binds_date and lbl_cloud_binds_date.winfo_exists():
                                lbl_cloud_binds_date.after(0, lambda: lbl_cloud_binds_date.config(text=t("lbl_cloud_date").format("Bilinmeyen Tarih (Eski Sürüm)"), fg="green"))
                    else:
                        if lbl_cloud_binds_date and lbl_cloud_binds_date.winfo_exists():
                            lbl_cloud_binds_date.after(0, lambda: lbl_cloud_binds_date.config(text=t("lbl_cloud_none"), fg="orange"))
                except:
                    if lbl_cloud_binds_date and lbl_cloud_binds_date.winfo_exists():
                        lbl_cloud_binds_date.after(0, lambda: lbl_cloud_binds_date.config(text="Bulut bağlantısı kurulamadı.", fg="red"))
            threading.Thread(target=check_cloud_backup, daemon=True).start()
            
            frame_cld2 = tk.Frame(tab_backup)
            frame_cld2.pack(pady=2)
            tk.Button(frame_cld2, text=t("btn_backup_binds_cloud"), bg="#512DA8", fg="white", font=("Segoe UI", 9, "bold"), width=15, command=lambda: perform_cloud_backup(BINDS_PATH, "binds", ui_window, lbl_cloud_binds_date)).pack(side=tk.LEFT, padx=2)
            tk.Button(frame_cld2, text=t("btn_restore_binds_cloud"), bg="#311B92", fg="white", font=("Segoe UI", 9, "bold"), width=15, command=lambda: perform_cloud_restore(BINDS_PATH, "binds", ui_window)).pack(side=tk.LEFT, padx=2)
            tk.Button(frame_cld2, text=t("btn_del_binds_cloud"), bg="#D32F2F", fg="white", font=("Segoe UI", 9, "bold"), width=15, command=lambda: delete_cloud_backup("binds", ui_window, lbl_cloud_binds_date)).pack(side=tk.LEFT, padx=2)

# ==========================================
# EDMC ANA ÇİZDİRME (PLUGIN APP) EKRANI
# ==========================================
def plugin_app(parent):
    global edmc_status_label, edmc_post_button, edmc_sync_label, logo_image, logsync_btn, portal_btn
    global b1, b2, b3, b4, edmc_app_frame
    
    edmc_app_frame = tk.Frame(parent)
    
    logo_path = os.path.join(PLUGIN_DIR, "kosstrack.png")
    try:
        if os.path.exists(logo_path):
            logo_image = tk.PhotoImage(file=logo_path)
            tk.Label(edmc_app_frame, image=logo_image).pack(side=tk.TOP, pady=3)
    except: pass
        
    tk.Label(edmc_app_frame, text=f"{PLUGIN_NAME} v{VERSION}", font=("Arial", 12, "bold"), fg="#B71C1C").pack(side=tk.TOP, pady=2)
    
    edmc_status_label = tk.Label(edmc_app_frame, text=t("status_waiting"), fg="gray", wraplength=250)
    edmc_status_label.pack(side=tk.TOP, pady=(0, 5))
    
    btn_frame = tk.Frame(edmc_app_frame)
    btn_frame.pack(side=tk.TOP, pady=2)
    
    edmc_post_button = tk.Button(btn_frame, text=t("btn_discord"), command=manual_post_action, bg="#FF9800", fg="black", font=("Arial", 9, "bold"), width=34)
    if kos_data.get("post_mode", "Oto") == "Manuel":
        edmc_post_button.pack()
        
    menu_frame = tk.Frame(edmc_app_frame)
    menu_frame.pack(side=tk.TOP, pady=5)
    
    b1 = tk.Button(menu_frame, text=t("btn_update_data"), command=manual_sync_action, bg="#A5D6A7", fg="black", font=("Arial", 9, "bold"), width=16)
    b1.grid(row=0, column=0, padx=2, pady=2)
    
    b2 = tk.Button(menu_frame, text=t("btn_logbook"), command=open_logbook, bg="#90CAF9", fg="black", font=("Arial", 9, "bold"), width=16)
    b2.grid(row=0, column=1, padx=2, pady=2)
    
    b3 = tk.Button(menu_frame, text=t("btn_settings"), command=open_ui, bg="#B39DDB", fg="black", font=("Arial", 9, "bold"), width=16)
    b3.grid(row=1, column=0, padx=2, pady=2)
    
    b4 = tk.Button(menu_frame, text=t("btn_pvp_report"), command=open_pvp_tracker, bg="#FFCC80", fg="black", font=("Arial", 9, "bold"), width=16)
    b4.grid(row=1, column=1, padx=2, pady=2)
    
    logsync_frame = tk.Frame(edmc_app_frame)
    logsync_frame.pack(side=tk.TOP, pady=5)

    logsync_btn = tk.Label(
        logsync_frame,
        text=t("lbl_logsync_active"),
        fg="#2E7D32",
        font=("Arial", 8, "bold")
    )
    logsync_btn.pack(pady=(0, 4))

    def open_web_portal():
        if kos_data.get("role") not in ["master", "admin"]:
            messagebox.showerror("Yetkisiz Erişim", "Squadron Log Portalı yalnızca ADMIN ve MASTER (Helm) üyeleri içindir.")
            return
        url = kos_data.get("log_portal_url", "").strip()
        if url:
            webbrowser.open(url)
        else:
            messagebox.showinfo("Talon Order Suite", "Web Log Portalı URL henüz ayarlanmadı. Ayarlar / Giriş penceresinden ekleyebilirsiniz.")

    portal_btn = tk.Button(
        logsync_frame,
        text=t("btn_open_portal"),
        command=open_web_portal,
        bg="#81D4FA",
        fg="black",
        font=("Arial", 9, "bold"),
        width=34
    )
    if kos_data.get("role") in ["master", "admin"]:
        portal_btn.pack()

    edmc_sync_label = tk.Label(edmc_app_frame, text=t("sync_waiting"), fg="gray", font=("Arial", 8))
    edmc_sync_label.pack(side=tk.TOP, pady=(5, 0))
    
    return edmc_app_frame