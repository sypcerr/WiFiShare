"""NetworkManager backend. All profile IDs and device names are discovered at runtime."""
import os, re, json, subprocess, secrets, uuid, shutil
from pathlib import Path
import dbus

BASE=Path(os.environ.get('XDG_CONFIG_HOME',str(Path.home()/'.config')))/'wifishare'
PROFILE=BASE/'profile.json'
NM='org.freedesktop.NetworkManager'
DEFAULT_SSID='WiFiShare'

def config():
    try:
        v=json.loads(PROFILE.read_text())
        return v if isinstance(v,dict) else {}
    except (OSError,ValueError): return {}

def save_config(**values):
    BASE.mkdir(parents=True,exist_ok=True)
    data=config(); data.update(values)
    tmp=PROFILE.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,indent=2)); tmp.chmod(0o600); tmp.replace(PROFILE)

def run(args,timeout=60):
    return subprocess.check_output(args,stderr=subprocess.STDOUT,text=True,timeout=timeout,env=dict(os.environ,LC_ALL='C')).strip()

def nm(*args,timeout=8): return run(['nmcli',*args],timeout)
def settings_manager():
    bus=dbus.SystemBus()
    return bus,dbus.Interface(bus.get_object(NM,'/org/freedesktop/NetworkManager/Settings'),NM+'.Settings')
def connection_at(bus,path):
    return dbus.Interface(bus.get_object(NM,path),NM+'.Settings.Connection')
def profiles():
    bus,mgr=settings_manager()
    result=[]
    for path in mgr.ListConnections(timeout=5):
        c=connection_at(bus,path)
        try:
            s=c.GetSettings(timeout=5)
            if str(s.get('802-11-wireless',{}).get('mode',''))=='ap':
                result.append((c,s))
        except dbus.DBusException: continue
    return result
def profile():
    stored=config().get('uuid')
    for c,s in profiles():
        meta=s['connection']
        if (stored and str(meta['uuid'])==stored) or (not stored and str(meta['id'])=='WiFiShare'):
            return c,s
    return None,None
def profile_id():
    c,s=profile()
    return str(s['connection']['uuid']) if s else None
def active_iface():
    u=profile_id()
    if not u:return None
    for line in nm('-t','-f','UUID,DEVICE','connection','show','--active').splitlines():
        ident,_,iface=line.partition(':')
        if ident==u and iface and iface!='--': return iface
    return None
def wifi_state(): return active_iface() is not None
def adapters():
    result=[]
    for line in nm('-t','-f','DEVICE,TYPE,STATE','device','status').splitlines():
        parts=line.split(':',2)
        if len(parts)!=3:continue
        iface,typ,state=parts
        if typ!='wifi' or state.startswith(('unmanaged','unavailable')):continue
        try:
            if nm('-g','WIFI-PROPERTIES.AP','device','show',iface)!='yes':continue
            bands=[v for v,k in [('bg','2GHZ'),('a','5GHZ')] if nm('-g','WIFI-PROPERTIES.'+k,'device','show',iface)=='yes']
            if bands:result.append((iface,bands,state))
        except subprocess.SubprocessError:continue
    return result
def selected_adapter():
    c,s=profile()
    bound=str(s['connection'].get('interface-name','')) if s else ''
    wanted=active_iface() or config().get('adapter') or bound
    available=adapters()
    for entry in available:
        if entry[0]==wanted:return entry
    return next((e for e in available if e[2]=='disconnected'),None)
def choose_adapter(name):
    if wifi_state():raise RuntimeError('Stop the hotspot before changing adapters.')
    if name not in [e[0] for e in adapters()]:raise RuntimeError('Adapter unavailable.')
    c,s=profile()
    if s:
        nm('connection','modify','uuid',str(s['connection']['uuid']),'connection.interface-name',name)
    save_config(adapter=name)
def wifi_band_options():
    c,s=profile()
    current=str(s['802-11-wireless'].get('band','bg')) if s else config().get('band','bg')
    entry=selected_adapter()
    return current,entry[1] if entry else []
def wifi_set_band(band):
    current,supported=wifi_band_options()
    if band not in supported:raise RuntimeError('Unsupported band.')
    c,s=profile()
    if s: nm('connection','modify','uuid',str(s['connection']['uuid']),'802-11-wireless.channel','0','802-11-wireless.band',band,'802-11-wireless.powersave','0')
    save_config(band=band)
def ssid():
    c,s=profile()
    return bytes(s['802-11-wireless']['ssid']).decode('utf-8','replace') if s else config().get('ssid',DEFAULT_SSID)
def set_ssid(name):
    if not name or len(name.encode('utf-8'))>32 or any(ord(c)<32 for c in name):raise ValueError('SSID must contain 1–32 UTF-8 bytes.')
    c,s=profile()
    if s:nm('connection','modify','uuid',str(s['connection']['uuid']),'802-11-wireless.ssid',name)
    save_config(ssid=name)
def create_profile(password=None):
    entry=selected_adapter()
    if not entry or entry[2]!='disconnected':raise RuntimeError('No idle AP-capable Wi-Fi adapter available.')
    iface,bands,_=entry
    band=config().get('band','bg')
    if band not in bands:band=bands[0]
    ident=str(uuid.uuid4())
    password=password or secrets.token_urlsafe(18)
    U=dbus.UInt32
    # Send the generated password over D-Bus, never via process arguments.
    s={'connection':{'id':'WiFiShare','uuid':ident,'type':'802-11-wireless','interface-name':iface,'autoconnect':dbus.Boolean(False)},
       '802-11-wireless':{'ssid':dbus.ByteArray(ssid().encode()),'mode':'ap','band':band,'channel':U(0),'powersave':U(0)},
       '802-11-wireless-security':{'key-mgmt':'wpa-psk','psk':password,'psk-flags':U(0)},
       'ipv4':{'method':'shared'},'ipv6':{'method':'disabled'}}
    bus,mgr=settings_manager()
    mgr.AddConnection(dbus.Dictionary({k:dbus.Dictionary(v,signature='sv') for k,v in s.items()},signature='sa{sv}'),timeout=15)
    save_config(uuid=ident,adapter=iface,band=band)
    return ident
def wifi_password():
    c,s=profile()
    if not c:raise RuntimeError('Create the hotspot first.')
    try:return str(c.GetSecrets('802-11-wireless-security',timeout=5)['802-11-wireless-security']['psk'])
    except Exception:raise RuntimeError('Cannot read hotspot password.') from None
def wifi_set_password(password):
    if not (8<=len(password)<=63 and all(32<=ord(c)<=126 for c in password)):raise ValueError('Invalid WPA password.')
    c,s=profile()
    if not c:create_profile(password);return
    try:
        sec=s['802-11-wireless-security']
        if str(sec['key-mgmt'])!='wpa-psk':raise ValueError()
        sec['psk']=dbus.String(password);sec['psk-flags']=dbus.UInt32(0)
        c.Update(s,timeout=15)
    except Exception:raise RuntimeError('Could not update hotspot password.') from None
def toggle_hotspot(on):
    if on:
        if wifi_state():return
        entry=selected_adapter()
        if not entry or entry[2]!='disconnected':raise RuntimeError('Select an idle AP-capable adapter first.')
        ident=profile_id() or create_profile()
        nm('--wait','60','connection','up','uuid',ident,'ifname',entry[0],timeout=70)
    else:
        ident=profile_id()
        if ident and wifi_state():nm('--wait','30','connection','down','uuid',ident,timeout=40)
def disconnect_client(mac):
    iface=active_iface()
    if not iface or not re.fullmatch(r'[0-9a-f]{2}(?::[0-9a-f]{2}){5}',mac):raise RuntimeError('No active hotspot or invalid device.')
    iw=shutil.which('iw')
    if not iw:raise RuntimeError('iw is required.')
    try:run([iw,'dev',iface,'station','del',mac],10)
    except subprocess.CalledProcessError:
        if not shutil.which('pkexec'):raise RuntimeError('Polkit authentication is unavailable.')
        run(['pkexec',iw,'dev',iface,'station','del',mac],60)

def os_name():
    try:
        return next(line.split('=',1)[1].strip('"') for line in Path('/etc/os-release').read_text().splitlines() if line.startswith('PRETTY_NAME='))
    except (OSError,StopIteration):return 'Linux'


def ensure_nosleep_service():
    data=Path(os.environ.get('XDG_DATA_HOME',str(Path.home()/'.local/share')))/'wifishare'
    data.mkdir(parents=True,exist_ok=True)
    source=Path(__file__).with_name('nosleep.py')
    helper=data/'nosleep.py'
    if source.resolve()!=helper.resolve():shutil.copy2(source,helper)
    unitdir=Path(os.environ.get('XDG_CONFIG_HOME',str(Path.home()/'.config')))/'systemd/user'
    unitdir.mkdir(parents=True,exist_ok=True)
    unit=unitdir/'wifishare-nosleep.service'
    quoted=str(helper).replace('%','%%').replace('\\','\\\\').replace('"','\\"')
    contents='[Unit]\nDescription=WiFiShare manual NoSleep inhibitor\nPartOf=graphical-session.target\nAfter=graphical-session.target\n[Service]\nType=notify\nExecStart=/usr/bin/python3 "'+quoted+'"\nTimeoutStartSec=15\nTimeoutStopSec=10\n'
    if not unit.exists() or unit.read_text()!=contents:
        unit.write_text(contents)
        run(['systemctl','--user','daemon-reload'],10)
def toggle_nosleep(on):
    if on:ensure_nosleep_service()
    run(['systemctl','--user','start' if on else 'stop','wifishare-nosleep.service'],20)
