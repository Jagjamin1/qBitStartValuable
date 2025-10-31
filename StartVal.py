# Version 0.2
# AUTHOR: Jagjamin

import qbittorrentapi
import time
import datetime



defaults = str.lower(input("Use default settings? Y/N\n"))

if defaults == "y":
    conn_info = dict(
        host="localhost",
        port=8080,
        username="admin",
        password="adminadmin",

    )

else:
    print("Leave blank for default")
    username = input("Enter username:\n")
    password = input("Enter password:\n")
    host = input("Enter IP Address:\n")
    port = input("Enter port number:\n")

    if not username:
        username = "admin"
    if not password:
        password = "adminadmin"
    if not port:
        port = 8080
    if not host:
        host = "localhost"


    conn_info = dict(
        host=host,
        port=port,
        username=username,
        password=password,
    )
qbt_client = qbittorrentapi.Client(**conn_info)


while True:
    updated=0


    for torrent in qbt_client.torrents_info():
        if torrent.state == "pausedUP" and torrent.num_seeds < 10:
            torrent.setForceStart(torrent.hash, value=True)
            updated+=1
    print(f"Torrents started {updated}")
    print(f"Last updated at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Waiting one hour")
    time.sleep(3600)