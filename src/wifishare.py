#!/usr/bin/env python3
import os,sys,re,json,subprocess,threading
from pathlib import Path
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk,Adw,Gio,GLib
from backend import *
WIFI_LANGS={'de':'Deutsch','en':'English','zh':'简体中文','es':'Español','fr':'Français','it':'Italiano','pt':'Português','ja':'日本語','pl':'Polski'}

WIFI_I18N={'Hotspot': {'de': 'Hotspot', 'en': 'Hotspot', 'zh': '热点', 'es': 'Punto de acceso', 'fr': 'Point d’accès', 'it': 'Hotspot', 'pt': 'Ponto de acesso', 'ja': 'ホットスポット', 'pl': 'Hotspot'}, 'NetworkManager · WLAN-Verbindung': {'de': 'NetworkManager · WLAN-Verbindung', 'en': 'NetworkManager · Wi-Fi connection', 'zh': 'NetworkManager · 无线连接', 'es': 'NetworkManager · conexión Wi-Fi', 'fr': 'NetworkManager · connexion Wi-Fi', 'it': 'NetworkManager · connessione Wi-Fi', 'pt': 'NetworkManager · ligação Wi-Fi', 'ja': 'NetworkManager · Wi-Fi 接続', 'pl': 'NetworkManager · połączenie Wi-Fi'}, 'Status wird geprüft': {'de': 'Status wird geprüft', 'en': 'Checking status', 'zh': '正在检查状态', 'es': 'Comprobando estado', 'fr': 'Vérification de l’état', 'it': 'Verifica dello stato', 'pt': 'A verificar estado', 'ja': '状態を確認中', 'pl': 'Sprawdzanie stanu'}, 'Sicherheit': {'de': 'Sicherheit', 'en': 'Security', 'zh': '安全', 'es': 'Seguridad', 'fr': 'Sécurité', 'it': 'Sicurezza', 'pt': 'Segurança', 'ja': 'セキュリティ', 'pl': 'Bezpieczeństwo'}, 'Passwortänderungen gelten beim nächsten Hotspot-Start. Kein automatischer Neustart.': {'de': 'Passwortänderungen gelten beim nächsten Hotspot-Start. Kein automatischer Neustart.', 'en': 'Password changes apply at the next hotspot start. No automatic restart.', 'zh': '密码将在热点下次启动时生效，不会自动重启。', 'es': 'Los cambios se aplican al próximo inicio del punto de acceso. Sin reinicio automático.', 'fr': 'Le mot de passe change au prochain démarrage du point d’accès, sans redémarrage automatique.', 'it': 'La password cambia al prossimo avvio dell’hotspot, senza riavvio automatico.', 'pt': 'A senha muda no próximo início do hotspot, sem reinício automático.', 'ja': 'パスワードは次回の起動時に反映されます。自動再起動はしません。', 'pl': 'Hasło zmieni się przy następnym uruchomieniu hotspotu. Bez automatycznego restartu.'}, 'WLAN-Passwort': {'de': 'WLAN-Passwort', 'en': 'Wi-Fi password', 'zh': 'Wi-Fi 密码', 'es': 'Contraseña Wi-Fi', 'fr': 'Mot de passe Wi-Fi', 'it': 'Password Wi-Fi', 'pt': 'Senha Wi-Fi', 'ja': 'Wi-Fi パスワード', 'pl': 'Hasło Wi-Fi'}, 'Lokal anzeigen oder ändern': {'de': 'Lokal anzeigen oder ändern', 'en': 'View or change locally', 'zh': '在本机查看或修改', 'es': 'Ver o cambiar localmente', 'fr': 'Afficher ou modifier localement', 'it': 'Visualizza o modifica in locale', 'pt': 'Ver ou alterar localmente', 'ja': 'ローカルで表示・変更', 'pl': 'Wyświetl lub zmień lokalnie'}, 'Verwalten': {'de': 'Verwalten', 'en': 'Manage', 'zh': '管理', 'es': 'Gestionar', 'fr': 'Gérer', 'it': 'Gestisci', 'pt': 'Gerir', 'ja': '管理', 'pl': 'Zarządzaj'}, 'Energieverwaltung': {'de': 'Energieverwaltung', 'en': 'Power management', 'zh': '电源管理', 'es': 'Gestión de energía', 'fr': 'Gestion de l’énergie', 'it': 'Gestione energetica', 'pt': 'Gestão de energia', 'ja': '電源管理', 'pl': 'Zarządzanie energią'}, 'Manueller Suspend-/Idle-Inhibitor. Unabhängig vom Hotspot, bleibt nach Schließen der App aktiv.': {'de': 'Manueller Suspend-/Idle-Inhibitor. Unabhängig vom Hotspot, bleibt nach Schließen der App aktiv.', 'en': 'Manual sleep inhibitor. Independent of hotspot; stays active when the app closes.', 'zh': '手动防休眠，独立于热点，关闭应用后仍有效。', 'es': 'Bloqueo manual de suspensión, independiente del hotspot y activo al cerrar la app.', 'fr': 'Blocage manuel de veille, indépendant du point d’accès et actif après fermeture.', 'it': 'Blocco manuale della sospensione, indipendente dall’hotspot e attivo dopo la chiusura.', 'pt': 'Bloqueio manual da suspensão, independente do hotspot e ativo após fechar a aplicação.', 'ja': '手動スリープ防止。ホットスポットと独立し、アプリ終了後も有効です。', 'pl': 'Ręczna blokada uśpienia, niezależna od hotspotu, działa po zamknięciu aplikacji.'}, 'Verbundene Geräte': {'de': 'Verbundene Geräte', 'en': 'Connected devices', 'zh': '已连接设备', 'es': 'Dispositivos conectados', 'fr': 'Appareils connectés', 'it': 'Dispositivi connessi', 'pt': 'Dispositivos ligados', 'ja': '接続中のデバイス', 'pl': 'Połączone urządzenia'}, 'Verbindung': {'de': 'Verbindung', 'en': 'Connection', 'zh': '连接', 'es': 'Conexión', 'fr': 'Connexion', 'it': 'Connessione', 'pt': 'Ligação', 'ja': '接続', 'pl': 'Połączenie'}, 'Status aktualisieren': {'de': 'Status aktualisieren', 'en': 'Refresh status', 'zh': '刷新状态', 'es': 'Actualizar estado', 'fr': 'Actualiser l’état', 'it': 'Aggiorna stato', 'pt': 'Atualizar estado', 'ja': '状態を更新', 'pl': 'Odśwież stan'}, 'Aktualisieren': {'de': 'Aktualisieren', 'en': 'Refresh', 'zh': '刷新', 'es': 'Actualizar', 'fr': 'Actualiser', 'it': 'Aggiorna', 'pt': 'Atualizar', 'ja': '更新', 'pl': 'Odśwież'}, 'IP unbekannt': {'de': 'IP unbekannt', 'en': 'Unknown IP', 'zh': '未知 IP', 'es': 'IP desconocida', 'fr': 'IP inconnue', 'it': 'IP sconosciuto', 'pt': 'IP desconhecido', 'ja': 'IP 不明', 'pl': 'Nieznany IP'}, 'WLAN-Stationsdaten nicht verfügbar': {'de': 'WLAN-Stationsdaten nicht verfügbar', 'en': 'Wi-Fi station data unavailable', 'zh': '无线客户端数据不可用', 'es': 'Datos Wi-Fi no disponibles', 'fr': 'Données Wi-Fi indisponibles', 'it': 'Dati Wi-Fi non disponibili', 'pt': 'Dados Wi-Fi indisponíveis', 'ja': 'Wi-Fi 端末情報を取得できません', 'pl': 'Dane Wi-Fi niedostępne'}, 'Status nicht verfügbar': {'de': 'Status nicht verfügbar', 'en': 'Status unavailable', 'zh': '状态不可用', 'es': 'Estado no disponible', 'fr': 'État indisponible', 'it': 'Stato non disponibile', 'pt': 'Estado indisponível', 'ja': '状態不明', 'pl': 'Stan niedostępny'}, 'Aktiv': {'de': 'Aktiv', 'en': 'Active', 'zh': '已启用', 'es': 'Activo', 'fr': 'Actif', 'it': 'Attivo', 'pt': 'Ativo', 'ja': '有効', 'pl': 'Aktywny'}, 'Deaktiviert': {'de': 'Deaktiviert', 'en': 'Disabled', 'zh': '已停用', 'es': 'Desactivado', 'fr': 'Désactivé', 'it': 'Disattivato', 'pt': 'Desativado', 'ja': '無効', 'pl': 'Wyłączony'}, 'Aktiv · verhindert automatischen Ruhezustand': {'de': 'Aktiv · verhindert automatischen Ruhezustand', 'en': 'Active · prevents automatic sleep', 'zh': '已启用 · 防止自动休眠', 'es': 'Activo · evita la suspensión automática', 'fr': 'Actif · empêche la veille automatique', 'it': 'Attivo · impedisce la sospensione automatica', 'pt': 'Ativo · impede a suspensão automática', 'ja': '有効 · 自動スリープを防止', 'pl': 'Aktywny · zapobiega uśpieniu'}, 'Aus · normale Energieverwaltung': {'de': 'Aus · normale Energieverwaltung', 'en': 'Off · normal power management', 'zh': '已关闭 · 正常电源管理', 'es': 'Desactivado · gestión de energía normal', 'fr': 'Inactif · gestion normale de l’énergie', 'it': 'Disattivo · gestione energetica normale', 'pt': 'Desativado · gestão de energia normal', 'ja': '無効 · 通常の電源管理', 'pl': 'Wyłączony · normalne zarządzanie energią'}, '{n} verbunden · WLAN-Stationsdaten': {'de': '{n} verbunden · WLAN-Stationsdaten', 'en': 'Connected: {n} · Wi-Fi station data', 'zh': '已连接 {n} 台 · 无线数据', 'es': 'Conectados: {n} · datos Wi-Fi', 'fr': 'Connectés : {n} · données Wi-Fi', 'it': 'Connessi: {n} · dati Wi-Fi', 'pt': 'Ligados: {n} · dados Wi-Fi', 'ja': '接続数: {n} · Wi-Fi 端末情報', 'pl': 'Połączone: {n} · dane Wi-Fi'}, 'Hotspot ist aus': {'de': 'Hotspot ist aus', 'en': 'Hotspot is off', 'zh': '热点已关闭', 'es': 'Punto de acceso apagado', 'fr': 'Point d’accès désactivé', 'it': 'Hotspot spento', 'pt': 'Hotspot desligado', 'ja': 'ホットスポットは無効です', 'pl': 'Hotspot wyłączony'}, 'MAC-Adresse': {'de': 'MAC-Adresse', 'en': 'MAC address', 'zh': 'MAC 地址', 'es': 'Dirección MAC', 'fr': 'Adresse MAC', 'it': 'Indirizzo MAC', 'pt': 'Endereço MAC', 'ja': 'MAC アドレス', 'pl': 'Adres MAC'}, 'Traffic seit Verbindung': {'de': 'Traffic seit Verbindung', 'en': 'Traffic since connection', 'zh': '连接以来的流量', 'es': 'Tráfico desde la conexión', 'fr': 'Trafic depuis la connexion', 'it': 'Traffico dalla connessione', 'pt': 'Tráfego desde a ligação', 'ja': '接続後の通信量', 'pl': 'Ruch od połączenia'}, 'Upload': {'de': 'Upload', 'en': 'Upload', 'zh': '上传', 'es': 'Subida', 'fr': 'Envoi', 'it': 'Upload', 'pt': 'Envio', 'ja': 'アップロード', 'pl': 'Wysyłanie'}, 'Download': {'de': 'Download', 'en': 'Download', 'zh': '下载', 'es': 'Descarga', 'fr': 'Réception', 'it': 'Download', 'pt': 'Receção', 'ja': 'ダウンロード', 'pl': 'Pobieranie'}, 'Verbunden seit': {'de': 'Verbunden seit', 'en': 'Connected for', 'zh': '连接时长', 'es': 'Tiempo conectado', 'fr': 'Durée de connexion', 'it': 'Durata connessione', 'pt': 'Tempo ligado', 'ja': '接続時間', 'pl': 'Czas połączenia'}, 'Gerätename': {'de': 'Gerätename', 'en': 'Device name', 'zh': '设备名称', 'es': 'Nombre del dispositivo', 'fr': 'Nom de l’appareil', 'it': 'Nome dispositivo', 'pt': 'Nome do dispositivo', 'ja': 'デバイス名', 'pl': 'Nazwa urządzenia'}, 'Umbenennen': {'de': 'Umbenennen', 'en': 'Rename', 'zh': '重命名', 'es': 'Renombrar', 'fr': 'Renommer', 'it': 'Rinomina', 'pt': 'Renomear', 'ja': '名前を変更', 'pl': 'Zmień nazwę'}, 'WLAN-Verbindung': {'de': 'WLAN-Verbindung', 'en': 'Wi-Fi connection', 'zh': '无线连接', 'es': 'Conexión Wi-Fi', 'fr': 'Connexion Wi-Fi', 'it': 'Connessione Wi-Fi', 'pt': 'Ligação Wi-Fi', 'ja': 'Wi-Fi 接続', 'pl': 'Połączenie Wi-Fi'}, 'Trennen': {'de': 'Trennen', 'en': 'Disconnect', 'zh': '断开', 'es': 'Desconectar', 'fr': 'Déconnecter', 'it': 'Disconnetti', 'pt': 'Desligar', 'ja': '切断', 'pl': 'Rozłącz'}, 'Lokaler Anzeigename, nicht der Hostname des Geräts.': {'de': 'Lokaler Anzeigename, nicht der Hostname des Geräts.', 'en': 'Local display name, not the device hostname.', 'zh': '本地显示名称，不是设备主机名。', 'es': 'Nombre visible local, no el nombre del host.', 'fr': 'Nom d’affichage local, pas le nom d’hôte.', 'it': 'Nome visualizzato locale, non il nome host.', 'pt': 'Nome de apresentação local, não o nome do host.', 'ja': 'ローカル表示名であり、ホスト名ではありません。', 'pl': 'Lokalna nazwa wyświetlana, nie nazwa hosta.'}, 'z. B. iPhone': {'de': 'z. B. iPhone', 'en': 'e.g. iPhone', 'zh': '例如 iPhone', 'es': 'p. ej. iPhone', 'fr': 'p. ex. iPhone', 'it': 'es. iPhone', 'pt': 'ex. iPhone', 'ja': '例: iPhone', 'pl': 'np. iPhone'}, 'Abbrechen': {'de': 'Abbrechen', 'en': 'Cancel', 'zh': '取消', 'es': 'Cancelar', 'fr': 'Annuler', 'it': 'Annulla', 'pt': 'Cancelar', 'ja': 'キャンセル', 'pl': 'Anuluj'}, 'Speichern': {'de': 'Speichern', 'en': 'Save', 'zh': '保存', 'es': 'Guardar', 'fr': 'Enregistrer', 'it': 'Salva', 'pt': 'Guardar', 'ja': '保存', 'pl': 'Zapisz'}, 'Hotspot ist nicht aktiv.': {'de': 'Hotspot ist nicht aktiv.', 'en': 'Hotspot is not active.', 'zh': '热点未启用。', 'es': 'El punto de acceso no está activo.', 'fr': 'Le point d’accès est inactif.', 'it': 'L’hotspot non è attivo.', 'pt': 'O hotspot não está ativo.', 'ja': 'ホットスポットは無効です。', 'pl': 'Hotspot nie jest aktywny.'}, 'Gerät trennen?': {'de': 'Gerät trennen?', 'en': 'Disconnect device?', 'zh': '断开设备？', 'es': '¿Desconectar dispositivo?', 'fr': 'Déconnecter l’appareil ?', 'it': 'Disconnettere il dispositivo?', 'pt': 'Desligar o dispositivo?', 'ja': 'デバイスを切断しますか？', 'pl': 'Rozłączyć urządzenie?'}, 'Das Gerät kann sich mit gültigem Passwort erneut verbinden. Kein dauerhafter Block.': {'de': 'Das Gerät kann sich mit gültigem Passwort erneut verbinden. Kein dauerhafter Block.', 'en': 'The device can reconnect with a valid password. Not a permanent block.', 'zh': '设备可用有效密码重新连接，不会永久封锁。', 'es': 'El dispositivo puede volver a conectarse con una contraseña válida. No es un bloqueo permanente.', 'fr': 'L’appareil peut se reconnecter avec un mot de passe valide. Pas de blocage permanent.', 'it': 'Il dispositivo può riconnettersi con la password valida. Nessun blocco permanente.', 'pt': 'O dispositivo pode voltar a ligar-se com uma senha válida. Não é um bloqueio permanente.', 'ja': '有効なパスワードで再接続できます。恒久的なブロックではありません。', 'pl': 'Urządzenie może połączyć się ponownie z poprawnym hasłem. To nie jest trwała blokada.'}, 'Trennbefehl ausgeführt': {'de': 'Trennbefehl ausgeführt', 'en': 'Disconnect command executed', 'zh': '已执行断开命令', 'es': 'Orden de desconexión ejecutada', 'fr': 'Commande de déconnexion exécutée', 'it': 'Comando di disconnessione eseguito', 'pt': 'Comando de desligação executado', 'ja': '切断コマンドを実行しました', 'pl': 'Wykonano polecenie rozłączenia'}, 'Das aktuelle Passwort wird nur lokal angezeigt. Ein neues Passwort gilt nach dem nächsten Hotspot-Start.': {'de': 'Das aktuelle Passwort wird nur lokal angezeigt. Ein neues Passwort gilt nach dem nächsten Hotspot-Start.', 'en': 'The current password is shown locally only. A new password applies at the next hotspot start.', 'zh': '当前密码仅在本机显示，新密码将在热点下次启动时生效。', 'es': 'La contraseña actual solo se muestra localmente. La nueva se aplica al próximo inicio.', 'fr': 'Le mot de passe actuel est affiché localement. Le nouveau s’applique au prochain démarrage.', 'it': 'La password attuale è mostrata in locale. La nuova vale al prossimo avvio.', 'pt': 'A senha atual é mostrada localmente. A nova aplica-se no próximo início.', 'ja': '現在のパスワードはローカルにのみ表示されます。新しいものは次回起動時に有効です。', 'pl': 'Obecne hasło jest wyświetlane lokalnie. Nowe obowiązuje przy następnym uruchomieniu.'}, 'Aktuelles Passwort': {'de': 'Aktuelles Passwort', 'en': 'Current password', 'zh': '当前密码', 'es': 'Contraseña actual', 'fr': 'Mot de passe actuel', 'it': 'Password attuale', 'pt': 'Senha atual', 'ja': '現在のパスワード', 'pl': 'Obecne hasło'}, 'Aktuelles Passwort laden': {'de': 'Aktuelles Passwort laden', 'en': 'Load current password', 'zh': '加载当前密码', 'es': 'Cargar contraseña actual', 'fr': 'Charger le mot de passe actuel', 'it': 'Carica password attuale', 'pt': 'Carregar senha atual', 'ja': '現在のパスワードを読み込む', 'pl': 'Wczytaj obecne hasło'}, 'Neues Passwort (8–63 ASCII-Zeichen)': {'de': 'Neues Passwort (8–63 ASCII-Zeichen)', 'en': 'New password (8–63 ASCII characters)', 'zh': '新密码（8–63 个 ASCII 字符）', 'es': 'Nueva contraseña (8–63 caracteres ASCII)', 'fr': 'Nouveau mot de passe (8–63 caractères ASCII)', 'it': 'Nuova password (8–63 caratteri ASCII)', 'pt': 'Nova senha (8–63 caracteres ASCII)', 'ja': '新しいパスワード（ASCII 8–63 文字）', 'pl': 'Nowe hasło (8–63 znaki ASCII)'}, 'Schließen': {'de': 'Schließen', 'en': 'Close', 'zh': '关闭', 'es': 'Cerrar', 'fr': 'Fermer', 'it': 'Chiudi', 'pt': 'Fechar', 'ja': '閉じる', 'pl': 'Zamknij'}, 'Ändern': {'de': 'Ändern', 'en': 'Change', 'zh': '修改', 'es': 'Cambiar', 'fr': 'Modifier', 'it': 'Modifica', 'pt': 'Alterar', 'ja': '変更', 'pl': 'Zmień'}, 'Augensymbol zum Anzeigen verwenden.': {'de': 'Augensymbol zum Anzeigen verwenden.', 'en': 'Use the eye icon to reveal.', 'zh': '点击眼睛图标查看。', 'es': 'Usa el icono del ojo para mostrarla.', 'fr': 'Utilisez l’icône œil pour afficher.', 'it': 'Usa l’icona dell’occhio per mostrare.', 'pt': 'Use o ícone de olho para mostrar.', 'ja': '目のアイコンで表示します。', 'pl': 'Użyj ikony oka, aby wyświetlić.'}, 'Passwort konnte nicht gelesen werden.': {'de': 'Passwort konnte nicht gelesen werden.', 'en': 'Could not read password.', 'zh': '无法读取密码。', 'es': 'No se pudo leer la contraseña.', 'fr': 'Impossible de lire le mot de passe.', 'it': 'Impossibile leggere la password.', 'pt': 'Não foi possível ler a senha.', 'ja': 'パスワードを読み取れませんでした。', 'pl': 'Nie udało się odczytać hasła.'}, 'Passwort gespeichert · wirksam beim nächsten Hotspot-Start': {'de': 'Passwort gespeichert · wirksam beim nächsten Hotspot-Start', 'en': 'Password saved · applies at next hotspot start', 'zh': '密码已保存 · 下次启动热点时生效', 'es': 'Contraseña guardada · se aplica al próximo inicio', 'fr': 'Mot de passe enregistré · actif au prochain démarrage', 'it': 'Password salvata · valida al prossimo avvio', 'pt': 'Senha guardada · ativa no próximo início', 'ja': '保存済み · 次回の起動時に反映', 'pl': 'Hasło zapisane · działa przy następnym uruchomieniu'}, 'Wird aktiviert …': {'de': 'Wird aktiviert …', 'en': 'Enabling …', 'zh': '正在启用…', 'es': 'Activando…', 'fr': 'Activation…', 'it': 'Attivazione…', 'pt': 'A ativar…', 'ja': '有効化中…', 'pl': 'Włączanie…'}, 'Wird deaktiviert …': {'de': 'Wird deaktiviert …', 'en': 'Disabling …', 'zh': '正在停用…', 'es': 'Desactivando…', 'fr': 'Désactivation…', 'it': 'Disattivazione…', 'pt': 'A desativar…', 'ja': '無効化中…', 'pl': 'Wyłączanie…'}, 'Bestätigen': {'de': 'Bestätigen', 'en': 'Confirm', 'zh': '确认', 'es': 'Confirmar', 'fr': 'Confirmer', 'it': 'Conferma', 'pt': 'Confirmar', 'ja': '確認', 'pl': 'Potwierdź'}, 'Einstellungen': {'de': 'Einstellungen', 'en': 'Settings', 'zh': '设置', 'es': 'Ajustes', 'fr': 'Paramètres', 'it': 'Impostazioni', 'pt': 'Definições', 'ja': '設定', 'pl': 'Ustawienia'}, 'Sprache': {'de': 'Sprache', 'en': 'Language', 'zh': '语言', 'es': 'Idioma', 'fr': 'Langue', 'it': 'Lingua', 'pt': 'Idioma', 'ja': '言語', 'pl': 'Język'}, 'Darstellung': {'de': 'Darstellung', 'en': 'Appearance', 'zh': '外观', 'es': 'Apariencia', 'fr': 'Apparence', 'it': 'Aspetto', 'pt': 'Aparência', 'ja': '外観', 'pl': 'Wygląd'}, 'Design': {'de': 'Design', 'en': 'Theme', 'zh': '主题', 'es': 'Tema', 'fr': 'Thème', 'it': 'Tema', 'pt': 'Tema', 'ja': 'テーマ', 'pl': 'Motyw'}, 'System': {'de': 'System', 'en': 'System', 'zh': '跟随系统', 'es': 'Sistema', 'fr': 'Système', 'it': 'Sistema', 'pt': 'Sistema', 'ja': 'システム', 'pl': 'Systemowy'}, 'Hell': {'de': 'Hell', 'en': 'Light', 'zh': '浅色', 'es': 'Claro', 'fr': 'Clair', 'it': 'Chiaro', 'pt': 'Claro', 'ja': 'ライト', 'pl': 'Jasny'}, 'Dunkel': {'de': 'Dunkel', 'en': 'Dark', 'zh': '深色', 'es': 'Oscuro', 'fr': 'Sombre', 'it': 'Scuro', 'pt': 'Escuro', 'ja': 'ダーク', 'pl': 'Ciemny'}, 'Über WiFiShare': {'de': 'Über WiFiShare', 'en': 'About WiFiShare', 'zh': '关于 WiFiShare', 'es': 'Acerca de WiFiShare', 'fr': 'À propos de WiFiShare', 'it': 'Informazioni su WiFiShare', 'pt': 'Sobre WiFiShare', 'ja': 'WiFiShare について', 'pl': 'O WiFiShare'}, 'GitHub-Profil': {'de': 'GitHub-Profil', 'en': 'GitHub profile', 'zh': 'GitHub 个人主页', 'es': 'Perfil de GitHub', 'fr': 'Profil GitHub', 'it': 'Profilo GitHub', 'pt': 'Perfil GitHub', 'ja': 'GitHub プロフィール', 'pl': 'Profil GitHub'}, 'Repository': {'de': 'Repository', 'en': 'Repository', 'zh': '代码仓库', 'es': 'Repositorio', 'fr': 'Dépôt', 'it': 'Repository', 'pt': 'Repositório', 'ja': 'リポジトリ', 'pl': 'Repozytorium'}, 'Öffnen': {'de': 'Öffnen', 'en': 'Open', 'zh': '打开', 'es': 'Abrir', 'fr': 'Ouvrir', 'it': 'Apri', 'pt': 'Abrir', 'ja': '開く', 'pl': 'Otwórz'}, 'Vorgang fehlgeschlagen. Details im Systemprotokoll.': {'de': 'Vorgang fehlgeschlagen. Details im Systemprotokoll.', 'en': 'Operation failed. See the system log.', 'zh': '操作失败。请查看系统日志。', 'es': 'Error en la operación. Consulta el registro.', 'fr': 'Échec de l’opération. Consultez le journal système.', 'it': 'Operazione non riuscita. Consulta il registro.', 'pt': 'Falha na operação. Consulte o registo.', 'ja': '操作に失敗しました。システムログを確認してください。', 'pl': 'Operacja nie powiodła się. Sprawdź dziennik.'}, 'Einstellungen konnten nicht gespeichert werden.': {'de': 'Einstellungen konnten nicht gespeichert werden.', 'en': 'Could not save settings.', 'zh': '无法保存设置。', 'es': 'No se pudieron guardar los ajustes.', 'fr': 'Impossible d’enregistrer les paramètres.', 'it': 'Impossibile salvare le impostazioni.', 'pt': 'Não foi possível guardar as definições.', 'ja': '設定を保存できませんでした。', 'pl': 'Nie udało się zapisać ustawień.'}}

WIFI_I18N.update({'Netzwerk': {'de': 'Netzwerk', 'en': 'Network', 'zh': '网络', 'es': 'Red', 'fr': 'Réseau', 'it': 'Rete', 'pt': 'Rede', 'ja': 'ネットワーク', 'pl': 'Sieć'}, 'Frequenzband': {'de': 'Frequenzband', 'en': 'Frequency band', 'zh': '频段', 'es': 'Banda de frecuencia', 'fr': 'Bande de fréquence', 'it': 'Banda di frequenza', 'pt': 'Banda de frequência', 'ja': '周波数帯', 'pl': 'Pasmo częstotliwości'}, 'Beim nächsten Hotspot-Start wirksam.': {'de': 'Beim nächsten Hotspot-Start wirksam.', 'en': 'Applies at next hotspot start.', 'zh': '下次启动热点时生效。', 'es': 'Se aplica al próximo inicio.', 'fr': 'Actif au prochain démarrage.', 'it': 'Valido al prossimo avvio.', 'pt': 'Aplica-se no próximo início.', 'ja': '次回起動時に反映。', 'pl': 'Obowiązuje przy następnym uruchomieniu.'}, 'Automatisch': {'de': 'Automatisch', 'en': 'Automatic', 'zh': '自动', 'es': 'Automático', 'fr': 'Automatique', 'it': 'Automatico', 'pt': 'Automático', 'ja': '自動', 'pl': 'Automatycznie'}, 'WLAN-Kanal': {'de': 'WLAN-Kanal', 'en': 'Wi-Fi channel', 'zh': '无线信道', 'es': 'Canal Wi-Fi', 'fr': 'Canal Wi-Fi', 'it': 'Canale Wi-Fi', 'pt': 'Canal Wi-Fi', 'ja': 'Wi-Fi チャンネル', 'pl': 'Kanał Wi-Fi'}, 'Systemstandard für Energiesparen': {'de': 'Systemstandard für Energiesparen', 'en': 'System default for power saving', 'zh': '系统默认节能', 'es': 'Ahorro de energía del sistema', 'fr': 'Économie d’énergie du système', 'it': 'Risparmio energetico di sistema', 'pt': 'Poupança de energia do sistema', 'ja': 'システム既定の省電力', 'pl': 'Systemowe oszczędzanie energii'}, 'Frequenzband gespeichert.': {'de': 'Frequenzband gespeichert.', 'en': 'Frequency band saved.', 'zh': '频段已保存。', 'es': 'Banda guardada.', 'fr': 'Bande enregistrée.', 'it': 'Banda salvata.', 'pt': 'Banda guardada.', 'ja': '周波数帯を保存しました。', 'pl': 'Pasmo zapisane.'}, 'Frequenzband konnte nicht gespeichert werden.': {'de': 'Frequenzband konnte nicht gespeichert werden.', 'en': 'Could not save frequency band.', 'zh': '无法保存频段。', 'es': 'No se pudo guardar la banda.', 'fr': 'Impossible d’enregistrer la bande.', 'it': 'Impossibile salvare la banda.', 'pt': 'Não foi possível guardar a banda.', 'ja': '周波数帯を保存できませんでした。', 'pl': 'Nie udało się zapisać pasma.'}, 'Frequenzband nicht verfügbar.': {'de': 'Frequenzband nicht verfügbar.', 'en': 'Frequency band unavailable.', 'zh': '频段不可用。', 'es': 'Banda no disponible.', 'fr': 'Bande indisponible.', 'it': 'Banda non disponibile.', 'pt': 'Banda indisponível.', 'ja': '周波数帯が利用できません。', 'pl': 'Pasmo niedostępne.'}})


WIFI_I18N['WLAN-Adapter']={'de':'WLAN-Adapter','en':'Wi-Fi adapter','zh':'无线网卡','es':'Adaptador Wi-Fi','fr':'Adaptateur Wi-Fi','it':'Adattatore Wi-Fi','pt':'Adaptador Wi-Fi','ja':'Wi-Fi アダプター','pl':'Karta Wi-Fi'}

class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id='io.sypcer.WiFiShare')
        self.wifi=True; self.busy=False
    def do_activate(self):
        if self.props.active_window: self.props.active_window.present(); return
        self.win=Adw.ApplicationWindow(application=self,title='WiFiShare',default_width=480,default_height=650)
        view=Adw.ToolbarView(); header=Adw.HeaderBar()
        # Preserve the desktop's button placement, but omit the title-bar app icon.
        layout=Gtk.Settings.get_default().get_property('gtk-decoration-layout') or ':minimize,maximize,close'
        header.set_decoration_layout(':'.join(','.join(button for button in side.split(',') if button not in ('icon','')) for side in layout.split(':')))
        icon=Gtk.Image.new_from_icon_name('network-wireless')
        icon.set_pixel_size(24); icon.set_margin_start(6)
        header.pack_start(icon)
        view.add_top_bar(header); self.win.set_content(view)
        if self.wifi:
            self.wifi_init_settings()
            self.settings_button=Gtk.Button(icon_name='preferences-system-symbolic',tooltip_text=self.tr('Einstellungen'))
            header.pack_end(self.settings_button); self.settings_button.connect('clicked',lambda *_:self.open_settings())
        self.toast=Adw.ToastOverlay(); view.set_content(self.toast)
        self.page=Adw.PreferencesPage(); self.toast.set_child(self.page)
        self.status=Adw.PreferencesGroup()
        if self.wifi:
            self.build_wifi(); GLib.timeout_add_seconds(8,self.refresh_wifi)
        self.win.present()
    def group(self,title,desc=None):
        g=Adw.PreferencesGroup(title=title)
        if desc: g.set_description(desc)
        self.page.add(g); return g
    def row(self,g,title,sub=''):
        r=Adw.ActionRow(title=title,subtitle=sub); g.add(r); return r
    def button(self,g,title,sub,caption,cb,style=None):
        r=self.row(g,title,sub); b=Gtk.Button(label=caption,valign=Gtk.Align.CENTER)
        if style: b.add_css_class(style)
        r.add_suffix(b); b.connect('clicked',lambda *_:cb()); return b
    def note(self,s):
        self.toast.add_toast(Adw.Toast(title=s[:250],timeout=5))
    def job(self,fn,done=None):
        if self.busy: return
        self.busy=True; self.page.set_sensitive(False)
        def worker():
            try: result=fn(); err=None
            except Exception as e: result=None; err=str(e)
            GLib.idle_add(finish,result,err)
        def finish(result,err):
            self.busy=False; self.page.set_sensitive(True)
            if err: self.note(self.tr('Vorgang fehlgeschlagen. Details im Systemprotokoll.') if self.wifi and self.lang!='de' else err); print(err,file=sys.stderr)
            if done: done(result,err)
            return False
        threading.Thread(target=worker,daemon=True).start()
    def wifi_init_settings(self):
        self.prefs_path=BASE/'wifi-settings.json'
        try: self.prefs=json.loads(self.prefs_path.read_text())
        except Exception: self.prefs={}
        if not isinstance(self.prefs,dict): self.prefs={}
        self.lang=self.prefs.get('language',(os.environ.get('LANG','en').split('_')[0].split('.')[0]))
        if self.lang not in WIFI_LANGS:self.lang='en'
        self.theme=self.prefs.get('theme','system')
        if self.theme not in ('system','light','dark'):self.theme='system'
        self.apply_theme()
    def tr(self,s):
        return WIFI_I18N.get(s,{}).get(getattr(self,'lang','de'),s)
    def apply_theme(self):
        modes={'system':Adw.ColorScheme.DEFAULT,'light':Adw.ColorScheme.FORCE_LIGHT,'dark':Adw.ColorScheme.FORCE_DARK}
        Adw.StyleManager.get_default().set_color_scheme(modes[self.theme])
    def save_prefs(self):
        try:
            self.prefs_path.parent.mkdir(parents=True,exist_ok=True)
            tmp=self.prefs_path.with_suffix('.tmp')
            tmp.write_text(json.dumps({'language':self.lang,'theme':self.theme},indent=2))
            tmp.replace(self.prefs_path)
        except OSError:self.note(self.tr('Einstellungen konnten nicht gespeichert werden.'))
    def rebuild_wifi(self):
        if self.busy:return True
        self.page=Adw.PreferencesPage(); self.toast.set_child(self.page)
        self.settings_button.set_tooltip_text(self.tr('Einstellungen'))
        self.build_wifi()
        return False
    def open_settings(self):
        if self.busy:return
        d=Adw.PreferencesDialog(title=self.tr('Einstellungen'))
        p=Adw.PreferencesPage(title=self.tr('Einstellungen'),icon_name='preferences-system-symbolic'); d.add(p)
        appearance=Adw.PreferencesGroup(title=self.tr('Darstellung')); p.add(appearance)
        language=Adw.ComboRow(title=self.tr('Sprache'),model=Gtk.StringList.new(list(WIFI_LANGS.values())))
        language.set_selected(list(WIFI_LANGS).index(self.lang)); appearance.add(language)
        theme=Adw.ComboRow(title=self.tr('Design'),model=Gtk.StringList.new([self.tr(x) for x in ('System','Hell','Dunkel')]))
        theme.set_selected(('system','light','dark').index(self.theme)); appearance.add(theme)
        network=Adw.PreferencesGroup(title=self.tr('Netzwerk')); p.add(network)
        ssidrow=Adw.EntryRow(title='SSID')
        try:ssidrow.set_text(ssid())
        except Exception:ssidrow.set_text('WiFiShare')
        ssidrow.set_show_apply_button(True); network.add(ssidrow)
        def apply_ssid(*_):
            try:set_ssid(ssidrow.get_text())
            except Exception as e:self.note(str(e))
        ssidrow.connect('apply',apply_ssid)
        try: adapter_list=adapters(); current_adapter=selected_adapter()
        except Exception: adapter_list=[]; current_adapter=None
        adapter=Adw.ComboRow(title=self.tr('WLAN-Adapter'),model=Gtk.StringList.new([x[0] for x in adapter_list]))
        adapter.set_selected(next((i for i,x in enumerate(adapter_list) if current_adapter and x[0]==current_adapter[0]),Gtk.INVALID_LIST_POSITION))
        try:adapter.set_sensitive(bool(adapter_list) and not wifi_state())
        except Exception:adapter.set_sensitive(False)
        network.add(adapter)
        def adapter_changed(*_):
            i=adapter.get_selected()
            if i>=len(adapter_list):return
            try:
                choose_adapter(adapter_list[i][0])
                band.handler_block(band_sig)
                bands[:]=adapter_list[i][1]
                band.set_model(Gtk.StringList.new([names[x] for x in bands]))
                saved,_=wifi_band_options()
                band.set_selected(bands.index(saved) if saved in bands else Gtk.INVALID_LIST_POSITION)
                band.handler_unblock(band_sig); band.set_sensitive(bool(bands))
            except Exception as e:self.note(str(e))
        adapter.connect('notify::selected',adapter_changed)
        try: current,bands=wifi_band_options()
        except Exception: current,bands='',[]
        names={'bg':'2.4 GHz','a':'5 GHz'}
        band=Adw.ComboRow(title=self.tr('Frequenzband'),subtitle=self.tr('Beim nächsten Hotspot-Start wirksam.'),model=Gtk.StringList.new([names[x] for x in bands]))
        band.set_selected(bands.index(current) if current in bands else Gtk.INVALID_LIST_POSITION)
        band.set_sensitive(bool(bands)); network.add(band)
        if not bands:band.set_subtitle(self.tr('Frequenzband nicht verfügbar.'))
        channel=Adw.ActionRow(title=self.tr('WLAN-Kanal'),subtitle=self.tr('Automatisch')); network.add(channel)
        balanced=Adw.ActionRow(title='Balanced',subtitle=self.tr('Systemstandard für Energiesparen')); network.add(balanced)
        def band_changed(*_):
            i=band.get_selected()
            if i>=len(bands):return
            selected=bands[i]
            band.set_sensitive(False)
            def worker():
                try: wifi_set_band(selected); ok=True
                except Exception: ok=False
                def done():
                    band.set_sensitive(True)
                    if ok:
                        band.set_subtitle(self.tr('Beim nächsten Hotspot-Start wirksam.'))
                        self.note(self.tr('Frequenzband gespeichert.'))
                    else:
                        band.set_subtitle(self.tr('Frequenzband konnte nicht gespeichert werden.'))
                        try: saved,_=wifi_band_options()
                        except Exception:saved=''
                        band.handler_block(band_sig)
                        band.set_selected(bands.index(saved) if saved in bands else Gtk.INVALID_LIST_POSITION)
                        band.handler_unblock(band_sig)
                    return False
                GLib.idle_add(done)
            threading.Thread(target=worker,daemon=True).start()
        band_sig=band.connect('notify::selected',band_changed)
        about=Adw.PreferencesGroup(title=self.tr('Über WiFiShare')); p.add(about)
        r=Adw.ActionRow(title='WiFiShare',subtitle='1.0.0 · GTK 4 / libadwaita'); about.add(r)
        about.add(Adw.ActionRow(title='Linux',subtitle=os_name()))
        linkrows=[]
        for title,label,url in [('GitHub-Profil','sypcerr','https://github.com/sypcerr'),('Repository','sypcerr/wifishare','https://github.com/sypcerr/wifishare')]:
            row=Adw.ActionRow(title=self.tr(title),subtitle=label)
            button=Gtk.LinkButton(uri=url,label=self.tr('Öffnen'),valign=Gtk.Align.CENTER)
            row.add_suffix(button); about.add(row); linkrows.append((row,button,title))
        def language_changed(*_):
            index=language.get_selected()
            if index>=len(WIFI_LANGS):return
            self.lang=list(WIFI_LANGS)[index]; self.save_prefs()
            d.set_title(self.tr('Einstellungen')); p.set_title(self.tr('Einstellungen'))
            appearance.set_title(self.tr('Darstellung')); language.set_title(self.tr('Sprache')); theme.set_title(self.tr('Design'))
            theme.handler_block(theme_sig)
            theme.set_model(Gtk.StringList.new([self.tr(x) for x in ('System','Hell','Dunkel')]))
            theme.set_selected(('system','light','dark').index(self.theme))
            theme.handler_unblock(theme_sig)
            network.set_title(self.tr('Netzwerk')); adapter.set_title(self.tr('WLAN-Adapter')); band.set_title(self.tr('Frequenzband'))
            band.set_subtitle(self.tr('Beim nächsten Hotspot-Start wirksam.' if bands else 'Frequenzband nicht verfügbar.'))
            channel.set_title(self.tr('WLAN-Kanal')); channel.set_subtitle(self.tr('Automatisch'))
            balanced.set_subtitle(self.tr('Systemstandard für Energiesparen'))
            about.set_title(self.tr('Über WiFiShare'))
            for row,button,title in linkrows: row.set_title(self.tr(title)); button.set_label(self.tr('Öffnen'))
            self.settings_button.set_tooltip_text(self.tr('Einstellungen'))
        def theme_changed(*_):
            i=theme.get_selected()
            if i>=3:return
            self.theme=('system','light','dark')[i]; self.apply_theme(); self.save_prefs()
        theme_sig=theme.connect('notify::selected',theme_changed)
        language.connect('notify::selected',language_changed)
        def settings_closed(*_):
            if self.rebuild_wifi(): GLib.timeout_add(200,self.rebuild_wifi)
        d.connect('closed',settings_closed)
        d.present(self.win)
    def build_wifi(self):
        g=self.group(self.tr('Hotspot'),self.tr('NetworkManager · WLAN-Verbindung'))
        self.wrow=self.row(g,'WiFiShare',self.tr('Status wird geprüft'))
        self.switch=Gtk.Switch(valign=Gtk.Align.CENTER)
        self.wrow.add_suffix(self.switch)
        self.signal=self.switch.connect('state-set',self.toggle_wifi)
        g=self.group(self.tr('Sicherheit'),self.tr('Passwortänderungen gelten beim nächsten Hotspot-Start. Kein automatischer Neustart.'))
        self.button(g,self.tr('WLAN-Passwort'),self.tr('Lokal anzeigen oder ändern'),self.tr('Verwalten'),self.password_dialog)
        g=self.group(self.tr('Energieverwaltung'),self.tr('Manueller Suspend-/Idle-Inhibitor. Unabhängig vom Hotspot, bleibt nach Schließen der App aktiv.'))
        self.sleep_row=self.row(g,'NoSleep',self.tr('Status wird geprüft'))
        self.sleep_switch=Gtk.Switch(valign=Gtk.Align.CENTER); self.sleep_row.add_suffix(self.sleep_switch)
        self.sleep_signal=self.sleep_switch.connect('state-set',self.toggle_sleep)
        self.clients=self.group(self.tr('Verbundene Geräte'),self.tr('Status wird geprüft'))
        self.client_rows=[]
        self.aliasfile=BASE/'wifi-devices.json'
        try: self.aliases=json.loads(self.aliasfile.read_text())
        except Exception: self.aliases={}
        self.button(self.group(self.tr('Verbindung')),self.tr('Status aktualisieren'),'',self.tr('Aktualisieren'),self.refresh_wifi)
        self.refresh_wifi()
    def refresh_wifi(self):
        if not self.busy:
            def check():
                iface=active_iface(); a=bool(iface)
                n=subprocess.run(['systemctl','--user','is-active','wifishare-nosleep.service'],capture_output=True,text=True,timeout=5).stdout.strip()=='active'
                if not a: return a,n,[],None
                try:
                    raw=run(['iw','dev',iface,'station','dump'],5)
                    ips={}
                    for line in run(['ip','neigh','show','dev',iface],5).splitlines():
                        parts=line.split()
                        if 'lladdr' in parts: ips.setdefault(parts[parts.index('lladdr')+1].lower(),[]).append(parts[0])
                    devices=[]
                    for m in re.finditer(r'(?m)^Station ([0-9a-f:]+) \(on [^)]+\)\n([\s\S]*?)(?=^Station |\Z)',raw):
                        mac=m[1].lower(); info=m[2]
                        if re.search(r'(?m)^\s*associated:\s*no',info): continue
                        def field(k):
                            match=re.search(r'(?m)^\s*'+re.escape(k)+r':\s*(.+)$',info)
                            return match[1].strip() if match else '–'
                        devices.append((mac,', '.join(ips.get(mac,[])) or self.tr('IP unbekannt'),field('signal'),field('rx bytes'),field('tx bytes'),field('connected time')))
                    return a,n,devices,None
                except Exception: return a,n,[],self.tr('WLAN-Stationsdaten nicht verfügbar')
            def done(v,e):
                if e: self.wrow.set_subtitle(self.tr('Status nicht verfügbar')); return
                a,n,devices,error=v
                try:self.wrow.set_title(ssid())
                except Exception:pass
                for sw,sig,val in [(self.switch,self.signal,a),(self.sleep_switch,self.sleep_signal,n)]:
                    sw.handler_block(sig); sw.set_active(val); sw.set_state(val); sw.handler_unblock(sig)
                self.wrow.set_subtitle(self.tr('Aktiv') if a else self.tr('Deaktiviert'))
                self.sleep_row.set_subtitle(self.tr('Aktiv · verhindert automatischen Ruhezustand') if n else self.tr('Aus · normale Energieverwaltung'))
                self.clients.set_description(error or (self.tr('{n} verbunden · WLAN-Stationsdaten').format(n=len(devices)) if a else self.tr('Hotspot ist aus')))
                expanded={row.get_name() for row in self.client_rows if row.get_expanded()}
                for row in self.client_rows: self.clients.remove(row)
                self.client_rows=[]
                for mac,ip,signal,rx,tx,connected in devices:
                    def mb(s):
                        try: return f'{int(s)/1048576:.1f} MB'
                        except ValueError: return '–'
                    r=Adw.ExpanderRow(title=self.aliases.get(mac,mac),subtitle=ip+' · '+signal)
                    r.add_row(Adw.ActionRow(title=self.tr('MAC-Adresse'),subtitle=mac))
                    r.add_row(Adw.ActionRow(title=self.tr('Traffic seit Verbindung'),subtitle=self.tr('Upload')+' '+mb(rx)+' · '+self.tr('Download')+' '+mb(tx)))
                    r.add_row(Adw.ActionRow(title=self.tr('Verbunden seit'),subtitle=connected))
                    for title,label,cb in [(self.tr('Gerätename'),self.tr('Umbenennen'),lambda m=mac:self.rename_device(m)),(self.tr('WLAN-Verbindung'),self.tr('Trennen'),lambda m=mac:self.disconnect_device(m))]:
                        rr=Adw.ActionRow(title=title); b=Gtk.Button(label=label,valign=Gtk.Align.CENTER)
                        b.connect('clicked',lambda _,f=cb:f()); rr.add_suffix(b); r.add_row(rr)
                    r.set_name(mac); r.set_expanded(mac in expanded)
                    self.clients.add(r); self.client_rows.append(r)
            self.job(check,done)
        return True
    def rename_device(self,mac):
        d=Adw.AlertDialog(heading=self.tr('Gerätename'),body=self.tr('Lokaler Anzeigename, nicht der Hostname des Geräts.'))
        e=Gtk.Entry(text=self.aliases.get(mac,''),placeholder_text=self.tr('z. B. iPhone'))
        d.set_extra_child(e); d.add_response('cancel',self.tr('Abbrechen')); d.add_response('save',self.tr('Speichern')); d.set_close_response('cancel')
        def save(_,response):
            if response!='save': return
            name=e.get_text().strip()[:80]
            if name:self.aliases[mac]=name
            else:self.aliases.pop(mac,None)
            self.aliasfile.write_text(json.dumps(self.aliases,ensure_ascii=False))
            self.refresh_wifi()
        d.connect('response',save); d.present(self.win)
    def disconnect_device(self,mac):
        if not re.fullmatch(r'[0-9a-f]{2}(?::[0-9a-f]{2}){5}',mac): return
        def kick(): disconnect_client(mac)
        self.confirm(self.tr('Gerät trennen?'), self.tr('Das Gerät kann sich mit gültigem Passwort erneut verbinden. Kein dauerhafter Block.'),lambda:self.job(kick,lambda v,e:(self.note(self.tr('Trennbefehl ausgeführt')) if not e else None,self.refresh_wifi())))
    def password_dialog(self):
        d=Adw.AlertDialog(heading=self.tr('WLAN-Passwort'),body=self.tr('Das aktuelle Passwort wird nur lokal angezeigt. Ein neues Passwort gilt nach dem nächsten Hotspot-Start.'))
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=10)
        old=Gtk.PasswordEntry(show_peek_icon=True,placeholder_text=self.tr('Aktuelles Passwort'))
        old.set_editable(False)
        reveal=Gtk.Button(label=self.tr('Aktuelles Passwort laden'))
        new=Gtk.PasswordEntry(show_peek_icon=True,placeholder_text=self.tr('Neues Passwort (8–63 ASCII-Zeichen)'))
        status=Gtk.Label(wrap=True); box.append(old); box.append(reveal); box.append(new); box.append(status)
        d.set_extra_child(box); d.add_response('cancel',self.tr('Schließen')); d.add_response('save',self.tr('Ändern')); d.set_close_response('cancel')
        d.set_response_enabled('save',False)
        def valid(*_):
            p=new.get_text(); d.set_response_enabled('save',8<=len(p)<=63 and all(32<=ord(c)<=126 for c in p))
        new.connect('changed',valid)
        def show(*_):
            try: old.set_text(wifi_password()); status.set_text(self.tr('Augensymbol zum Anzeigen verwenden.'))
            except Exception: status.set_text(self.tr('Passwort konnte nicht gelesen werden.'))
        reveal.connect('clicked',show)
        def save(_,response):
            p=new.get_text(); old.set_text(''); new.set_text('')
            if response=='save':
                self.job(lambda: wifi_set_password(p),lambda v,e:self.note(self.tr('Passwort gespeichert · wirksam beim nächsten Hotspot-Start')) if not e else None)
        d.connect('response',save); d.present(self.win)
    def toggle_sleep(self,sw,state):
        if not self.busy:
            self.job(lambda:toggle_nosleep(state),lambda *_:self.refresh_wifi())
        return True
    def toggle_wifi(self,sw,state):
        if not self.busy:
            self.wrow.set_subtitle(self.tr('Wird aktiviert …' if state else 'Wird deaktiviert …'))
            self.job(lambda:toggle_hotspot(state),lambda *_:self.refresh_wifi())
        return True
    def confirm(self,title,body,cb):
        d=Adw.AlertDialog(heading=title,body=body)
        d.add_response('cancel',self.tr('Abbrechen') if self.wifi else 'Abbrechen'); d.add_response('yes',self.tr('Bestätigen') if self.wifi else 'Bestätigen')
        d.set_default_response('cancel'); d.set_close_response('cancel')
        d.connect('response',lambda _,r:cb() if r=='yes' else None); d.present(self.win)

if __name__=='__main__':
    BASE.mkdir(parents=True,exist_ok=True)
    App().run(sys.argv)
