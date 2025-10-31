# Version 0.3
# AUTHOR: Jagjamin

import qbittorrentapi
import time
import datetime


connection_default = str.lower(input("Use default connection settings? Y/N\n"))

if connection_default == "y":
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

general_settings = str.lower(input("Use default general settings? Y/N\n"))

if general_settings == "y":
    Wake = 86400
    Seeds = 3
    Popularity = 0
    Share_Ratio = 1.0
    Check_Delay = 900
    Check_Length = 900
    Check_Gap = 30
    Ignore_Length = 172800

else:
    print("Leave blank for default")
    Wake = input("Enter wake frequency:\n")
    Seeds = input("Enter minimum seeds:\n")
    Popularity = input("Enter minimum popularity:\n")
    Share_Ratio = input("Enter minimum share ratio:\n")
    Check_Delay = input("Enter wait time before measuring:\n")
    Check_Length = input("Enter length of average sampling:\n")
    Check_Gap = input("Enter gap between samples for average:\n")
    Ignore_Length = input("Enter length to ignore torrent after disabling:\n")

    if not Wake:
        Wake = 86400
    if not Seeds:
        Seeds = 3
    if not Popularity:
        Popularity = 0
    if not Share_Ratio:
        Share_Ratio = 1.0
    if not Check_Delay:
        Check_Delay = 900
    if not Check_Length:
        Check_Length = 900
    if not Check_Gap:
        Check_Gap = 30
    if not Ignore_Length:
        Ignore_Length = 172800

    Wake=int(Wake)
    Seeds=int(Seeds)
    Popularity=float(Popularity)
    Share_Ratio=float(Share_Ratio)
    Check_Delay=int(Check_Delay)
    Check_Length=int(Check_Length)
    Check_Gap=int(Check_Gap)
    Ignore_Length=int(Ignore_Length)

qbt_client = qbittorrentapi.Client(**conn_info)

Exclude=0
Excluded=[]

while True:
    started=0
    Hash_List=[]

    for torrent in qbt_client.torrents_info(filter="completed"):
        if torrent.num_seeds <= Seeds and torrent.ratio <= Share_Ratio:
            torrent.setForceStart(torrent.hash, value=True)
            Hash_List.append(torrent.hash)
            started+=1

    print(f"Torrents started: {started}")
    print(f"Last updated at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Starting torrent criteria check in {datetime.timedelta(seconds=Check_Delay)}\nCheck will be completed in {datetime.timedelta(seconds=Check_Delay+Check_Length)}")

    time.sleep(Check_Delay)
    Average_Seed = [0] * len(Hash_List)
    Average_Popularity = [0] * len(Hash_List)
    gap=0
    while True:
        for torrent in qbt_client.torrents_info():
            if torrent.hash in Hash_List and torrent.hash not in Excluded:
                a=Hash_List.index(torrent.hash)
                Average_Seed[a] += torrent.num_seeds
                Average_Popularity[a] += (torrent.ratio/(torrent.time_active/2628000))
        gap+=1
        if gap == (Check_Length/Check_Gap)+1:
            break
        else:
            print(f"Check will be completed in {datetime.timedelta(seconds=(Check_Delay+Check_Length)-(gap*Check_Gap))}")
            time.sleep(Check_Gap)
    for i in Average_Seed:
        i=i/gap
    for b in Average_Popularity:
        b=b/gap
    paused=0
    for torrent in qbt_client.torrents_info():
        if torrent.hash in Hash_List:
            c=Hash_List.index(torrent.hash)
            if Average_Seed[c] > Seeds and Average_Popularity[c] > Popularity:
                torrent.pause(infohashes=torrent.hash)
                Excluded.append(torrent.hash)
                paused+=1
    print(f"Torrents paused: {paused}")
    print(f"Checking inactive torrents in {datetime.timedelta(seconds=Wake)}")
    time.sleep(Wake)
    Exclude+=1
    if Exclude >= Ignore_Length/Wake:
        Excluded=[]