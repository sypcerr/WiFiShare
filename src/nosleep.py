#!/usr/bin/python
import dbus, os, signal, socket
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib
DBusGMainLoop(set_as_default=True)
system=dbus.SystemBus()
session=dbus.SessionBus()
logind=dbus.Interface(system.get_object('org.freedesktop.login1','/org/freedesktop/login1'),'org.freedesktop.login1.Manager')
fd=logind.Inhibit('sleep:idle','WiFiShare NoSleep','Manual NoSleep switch','block',timeout=5).take()
kde=None
cookie=None
try:
    kde=dbus.Interface(session.get_object('org.freedesktop.PowerManagement','/org/freedesktop/PowerManagement/Inhibit'),'org.freedesktop.PowerManagement.Inhibit')
    cookie=kde.Inhibit('WiFiShare NoSleep','Manual NoSleep switch',timeout=5)
except dbus.DBusException as e:
    print('KDE inhibitor unavailable:',e,flush=True)
loop=GLib.MainLoop()
GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,signal.SIGTERM,lambda:(loop.quit(),False)[1])
GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,signal.SIGINT,lambda:(loop.quit(),False)[1])
notify=os.environ.get('NOTIFY_SOCKET')
if notify:
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as sock:
        sock.sendto(b'READY=1',('\0'+notify[1:]) if notify.startswith('@') else notify)
try: loop.run()
finally:
    if cookie is not None:
        try:kde.UnInhibit(cookie,timeout=3)
        except dbus.DBusException:pass
    os.close(fd)
